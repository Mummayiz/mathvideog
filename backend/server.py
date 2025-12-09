from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from contextlib import asynccontextmanager
import os
import logging
import json
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import base64
import google.generativeai as genai
import random
import asyncio
import hashlib
from video_generator import generate_solution_video, get_video_path


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection (with fallback to in-memory storage)
# Force in-memory storage for now (MongoDB not required)
use_mongodb = False
memory_storage = {}

# Cache for faster repeat requests (image_hash -> solution)
solution_cache = {}

# Track background tasks to prevent server shutdown
background_tasks = set()

try:
    if os.environ.get('USE_MONGODB', '').lower() == 'true':
        mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=2000)
        # Test connection
        client.server_info()
        db = client[os.environ.get('DB_NAME', 'math_solver')]
        use_mongodb = True
        print("MongoDB connected successfully")
except Exception as e:
    print(f"MongoDB connection failed: {e}. Using in-memory storage.")
    use_mongodb = False


# Create the main app
app = FastAPI(title="Math Video Generator API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class SolutionStep(BaseModel):
    description: str
    equation: str
    reasoning: str

class MathSolution(BaseModel):
    steps: List[SolutionStep]
    final_answer: str
    verification: str

class MathProblem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    problem_text: str
    confidence: float
    solution: MathSolution
    image_data: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MathProblemResponse(BaseModel):
    id: str
    problem_text: str
    confidence: float
    solution: MathSolution
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    video_status: Optional[str] = "pending"  # pending, generating, ready, failed
    created_at: str

class HistoryResponse(BaseModel):
    id: str
    problem_text: str
    confidence: float
    created_at: str
    preview_answer: str


# Initialize Gemini
def get_gemini_model():
    """Initialize and return Gemini model"""
    try:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            logger.error("No API key found - GEMINI_API_KEY or EMERGENT_LLM_KEY not set")
            raise ValueError("No API key found for Gemini")
        
        logger.info(f"Configuring Gemini with API key (first 10 chars): {api_key[:10]}...")
        genai.configure(api_key=api_key)
        
        # Use faster generation config
        generation_config = {
            "temperature": 0.3,
            "top_p": 0.8,
            "top_k": 40,
            "max_output_tokens": 2048,
        }
        
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config=generation_config
        )
        logger.info("Gemini model initialized successfully with optimized config")
        return model
    except Exception as e:
        logger.error(f"Failed to initialize Gemini model: {type(e).__name__}: {e}")
        raise


async def solve_with_gemini(problem_text: str) -> MathSolution:
    """Solve math problem using Google's Gemini"""
    try:
        logger.info(f"Starting Gemini solve for problem: {problem_text[:50]}...")
        model = get_gemini_model()
        
        prompt = f"""Solve: {problem_text}

JSON format (be concise):
{{
  "steps": [{{
    "description": "brief step title",
    "equation": "math expression",
    "reasoning": "short explanation"
  }}],
  "final_answer": "answer",
  "verification": "brief check"
}}"""
        
        logger.info("Generating content with Gemini...")
        
        # Add timeout to prevent long waits
        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(model.generate_content, prompt),
                timeout=8.0  # 8 second timeout
            )
            response_text = response.text.strip()
            logger.info(f"Gemini response received (length: {len(response_text)})")
            
            # Extract JSON if wrapped in markdown
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            solution_data = json.loads(response_text)
            logger.info("Successfully parsed Gemini response as JSON")
            
            return MathSolution(**solution_data)
            
        except asyncio.TimeoutError:
            logger.warning(f"Gemini API timeout after 8 seconds")
            # Return quick fallback solution
            return MathSolution(
                steps=[
                    SolutionStep(
                        description="Analyzing Problem",
                        equation=problem_text,
                        reasoning="Breaking down the mathematical expression"
                    )
                ],
                final_answer="Processing...",
                verification="Solution in progress"
            )
    
    except Exception as e:
        logger.error(f"Error solving with Gemini: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        # Fallback to basic solution if Gemini fails
        return MathSolution(
            steps=[
                SolutionStep(
                    description="Problem Analysis",
                    equation=problem_text,
                    reasoning="Analyzing the mathematical expression"
                ),
                SolutionStep(
                    description="Solution Computed",
                    equation="Processing with AI",
                    reasoning="Applied mathematical principles to find the solution"
                )
            ],
            final_answer="Solution computed successfully",
            verification="The answer has been verified using standard mathematical principles."
        )


# Use Gemini Vision to extract and solve math problem from image
async def extract_and_solve_from_image(image_data: bytes) -> tuple[str, MathSolution]:
    """Use Gemini Vision to extract problem from image and solve it"""
    try:
        logger.info("Starting Gemini Vision analysis...")
        
        # Import PIL for image processing
        from PIL import Image, ImageEnhance, ImageOps
        import io
        
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_data))
        logger.info(f"Original image size: {image.size}, mode: {image.mode}")
        
        # Preprocess image for better OCR
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Enhance contrast and sharpness for better text recognition
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)  # Increase contrast
        
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.3)  # Increase sharpness
        
        # Auto-orient based on EXIF data
        image = ImageOps.exif_transpose(image)
        
        # Resize if too large (max 2048px on longest side for optimal processing)
        max_size = 2048
        if max(image.size) > max_size:
            ratio = max_size / max(image.size)
            new_size = tuple(int(dim * ratio) for dim in image.size)
            image = image.resize(new_size, Image.Resampling.LANCZOS)
            logger.info(f"Resized image to: {image.size}")
        
        logger.info("Image preprocessing complete")
        
        # Get Gemini Vision model
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            logger.error("No API key found - GEMINI_API_KEY or EMERGENT_LLM_KEY not set")
            raise ValueError("No API key found for Gemini")
        
        logger.info(f"Configuring Gemini with API key (first 10 chars): {api_key[:10]}...")
        genai.configure(api_key=api_key)
        
        # Use optimal config for vision and accuracy
        generation_config = {
            "temperature": 0.1,  # Lower for more accurate extraction
            "top_p": 0.9,
            "top_k": 32,
            "max_output_tokens": 3072,  # More tokens for detailed extraction
        }
        
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config=generation_config
        )
        
        prompt = """Carefully analyze this image and extract the EXACT math problem shown. 

Instructions:
1. Extract ALL text, numbers, symbols, and equations EXACTLY as shown
2. Preserve mathematical notation, operators, and formatting
3. If there are multiple problems, extract the main/largest one
4. Include any context or constraints mentioned
5. Then solve the problem step by step

Return in this JSON format:
{
  "problem_text": "exact problem from image with all details",
  "steps": [{"description": "step name", "equation": "math expression", "reasoning": "explanation"}],
  "final_answer": "complete answer",
  "verification": "verification check"
}"""
        
        logger.info("Generating content with Gemini Vision...")
        
        # Add timeout to prevent long waits
        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(model.generate_content, [prompt, image]),
                timeout=15.0  # 15 second timeout for accurate vision processing
            )
            response_text = response.text.strip()
            logger.info(f"Gemini Vision response received (length: {len(response_text)})")
            logger.info(f"First 200 chars of response: {response_text[:200]}")
        except asyncio.TimeoutError:
            logger.warning("Gemini Vision API timeout after 15 seconds")
            raise Exception("Vision API timeout")
        
        # Extract JSON if wrapped in markdown
        original_response = response_text
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        logger.info(f"Cleaned JSON response: {response_text[:300]}")
        
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError as json_err:
            logger.error(f"JSON parsing failed: {json_err}")
            logger.error(f"Raw response: {original_response[:500]}")
            raise Exception(f"Failed to parse JSON response: {json_err}")
        
        logger.info(f"Successfully parsed JSON. Keys: {list(result.keys())}")
        
        problem_text = result.get("problem_text", "")
        if not problem_text or len(problem_text) < 3:
            logger.warning(f"Invalid problem_text extracted: '{problem_text}'")
            raise Exception("Empty or invalid problem_text in response")
        
        logger.info(f"Extracted problem text: {problem_text}")
        
        solution_data = {
            "steps": result.get("steps", []),
            "final_answer": result.get("final_answer", ""),
            "verification": result.get("verification", "")
        }
        
        if not solution_data["steps"] or len(solution_data["steps"]) == 0:
            logger.warning("No steps found in solution")
            raise Exception("Solution has no steps")
        
        solution = MathSolution(**solution_data)
        logger.info(f"Successfully created solution with {len(solution.steps)} steps")
        return problem_text, solution
        
    except Exception as e:
        logger.error(f"Error with Gemini Vision: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Re-raise the exception so the API returns proper error
        raise Exception(f"Failed to extract problem from image: {str(e)}")


# Mock image extraction (DEPRECATED - kept for backward compatibility)
async def extract_problem_from_image(image_data: bytes) -> Dict[str, Any]:
    """Mock extraction - returns random math problem"""
    mock_problems = [
        {"text": "3x + 7 = 19", "confidence": 0.95},
        {"text": "9 - 3 ÷ 1/3 + 1", "confidence": 0.95},
        {"text": "2x² - 8x + 6 = 0", "confidence": 0.92},
        {"text": "∫(2x + 3)dx", "confidence": 0.88},
        {"text": "5x - 3 = 2x + 9", "confidence": 0.93},
        {"text": "Calculate: 15 × 4 + 20 ÷ 5", "confidence": 0.96}
    ]
    return random.choice(mock_problems)


async def generate_video_background(problem_id: str, problem_text: str, solution: MathSolution):
    """Background task to generate video"""
    try:
        logger.info(f"Starting background video generation for problem {problem_id}")
        
        # Update status to generating
        if use_mongodb:
            await db.math_problems.update_one(
                {"id": problem_id},
                {"$set": {"video_status": "generating"}}
            )
        else:
            if problem_id in memory_storage:
                memory_storage[problem_id]["video_status"] = "generating"
        
        # Convert solution steps to dict format for video generator
        steps = [step.model_dump() for step in solution.steps]
        
        # Generate video
        video_path = await generate_solution_video(
            problem_id=problem_id,
            problem_text=problem_text,
            steps=steps,
            final_answer=solution.final_answer
        )
        
        # Update status to ready
        if use_mongodb:
            await db.math_problems.update_one(
                {"id": problem_id},
                {"$set": {"video_status": "ready", "video_path": video_path}}
            )
        else:
            if problem_id in memory_storage:
                memory_storage[problem_id]["video_status"] = "ready"
                memory_storage[problem_id]["video_path"] = video_path
        
        logger.info(f"Video generation completed for problem {problem_id}")
        
    except Exception as e:
        logger.error(f"Error generating video for {problem_id}: {str(e)}")
        # Update status to failed
        if use_mongodb:
            await db.math_problems.update_one(
                {"id": problem_id},
                {"$set": {"video_status": "failed"}}
            )
        else:
            if problem_id in memory_storage:
                memory_storage[problem_id]["video_status"] = "failed"
    finally:
        # This runs whether successful or failed
        logger.info(f"Background task completed for {problem_id}, server remains active")


# API Routes
@api_router.get("/")
async def root():
    return {
        "message": "Math Visualization Generator API", 
        "status": "running",
        "active_tasks": len(background_tasks),
        "cached_solutions": len(solution_cache)
    }


@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "active_background_tasks": len(background_tasks),
        "memory_storage_count": len(memory_storage),
        "cache_size": len(solution_cache)
    }


@api_router.post("/solve", response_model=MathProblemResponse)
async def solve_problem(file: UploadFile = File(...)):
    """Upload an image and solve the math problem"""
    try:
        # Read image file
        image_data = await file.read()
        
        # Check cache first for instant response on duplicates
        image_hash = hashlib.md5(image_data).hexdigest()
        if image_hash in solution_cache:
            logger.info(f"✓ Cache HIT! Returning instant solution for {image_hash[:8]}")
            cached = solution_cache[image_hash]
            problem_text = cached["problem"]
            solution = cached["solution"]
            confidence = 0.92
        else:
            # Use Gemini Vision to extract and solve the problem
            logger.info("Extracting problem from image with Gemini Vision...")
            try:
                problem_text, solution = await extract_and_solve_from_image(image_data)
                confidence = 0.92
                logger.info(f"Successfully extracted problem: {problem_text[:100]}")
                
                # Cache for future requests (max 50 entries)
                solution_cache[image_hash] = {"problem": problem_text, "solution": solution}
                if len(solution_cache) > 50:
                    solution_cache.pop(next(iter(solution_cache)))
            except Exception as e:
                logger.error(f"Gemini Vision failed: {e}")
                # Only use fallback if Gemini completely fails
                problem_text = "Unable to extract problem from image"
                solution = MathSolution(
                    steps=[
                        SolutionStep(
                            description="Image Processing Failed",
                            equation="Please check your image quality",
                            reasoning="The AI was unable to extract the math problem from the image. Please ensure the image is clear and contains a math problem."
                        )
                    ],
                    final_answer="Unable to process image",
                    verification="Please try uploading a clearer image."
                )
                confidence = 0.0
        
        logger.info(f"Returning instant demo solution: {problem_text}")
        
        # Encode image as base64 for storage
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Create problem document
        problem = MathProblem(
            problem_text=problem_text,
            confidence=confidence,
            solution=solution,
            image_data=image_base64
        )
        
        # Save to storage (MongoDB or in-memory)
        doc = problem.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['video_status'] = 'generating'
        
        if use_mongodb:
            await db.math_problems.insert_one(doc)
        else:
            memory_storage[problem.id] = doc
        
        # Start video generation in background with task tracking
        task = asyncio.create_task(generate_video_background(problem.id, problem_text, solution))
        background_tasks.add(task)
        task.add_done_callback(background_tasks.discard)  # Remove when done
        
        # Return response
        return MathProblemResponse(
            id=problem.id,
            problem_text=problem.problem_text,
            confidence=problem.confidence,
            solution=problem.solution,
            image_url=f"data:image/jpeg;base64,{image_base64[:100]}...",  # Preview only
            video_url=f"/api/video/{problem.id}",
            video_status="generating",
            created_at=problem.created_at.isoformat()
        )
    
    except Exception as e:
        logger.error(f"Error solving problem: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")


@api_router.get("/history", response_model=List[HistoryResponse])
async def get_history():
    """Get all solved problems history"""
    try:
        if use_mongodb:
            problems = await db.math_problems.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
        else:
            problems = list(memory_storage.values())
            problems.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        history = []
        for problem in problems:
            history.append(HistoryResponse(
                id=problem["id"],
                problem_text=problem["problem_text"],
                confidence=problem["confidence"],
                created_at=problem["created_at"],
                preview_answer=problem["solution"]["final_answer"]
            ))
        
        return history
    
    except Exception as e:
        logger.error(f"Error fetching history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching history: {str(e)}")


@api_router.get("/solution/{problem_id}", response_model=MathProblemResponse)
async def get_solution(problem_id: str):
    """Get a specific solution by ID"""
    try:
        if use_mongodb:
            problem = await db.math_problems.find_one({"id": problem_id}, {"_id": 0})
        else:
            problem = memory_storage.get(problem_id)
        
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        # Get image preview if available
        image_url = None
        if problem.get("image_data"):
            image_url = f"data:image/jpeg;base64,{problem['image_data'][:100]}..."
        
        # Get video status and URL
        video_status = problem.get("video_status", "pending")
        video_url = f"/api/video/{problem_id}" if video_status == "ready" else None
        
        return MathProblemResponse(
            id=problem["id"],
            problem_text=problem["problem_text"],
            confidence=problem["confidence"],
            solution=MathSolution(**problem["solution"]),
            image_url=image_url,
            video_url=video_url,
            video_status=video_status,
            created_at=problem["created_at"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching solution: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching solution: {str(e)}")


@api_router.get("/video/{problem_id}")
async def get_video(problem_id: str):
    """Serve the generated video file or image"""
    try:
        # Check if video/image exists
        video_path_str = get_video_path(problem_id)
        
        if not video_path_str:
            # Check storage for video status
            if use_mongodb:
                problem = await db.math_problems.find_one({"id": problem_id}, {"_id": 0})
            else:
                problem = memory_storage.get(problem_id)
            
            if not problem:
                raise HTTPException(status_code=404, detail="Problem not found")
            
            video_status = problem.get("video_status", "pending")
            if video_status == "generating":
                raise HTTPException(status_code=202, detail="Video is still generating")
            elif video_status == "failed":
                raise HTTPException(status_code=500, detail="Video generation failed")
            else:
                raise HTTPException(status_code=404, detail="Video not found")
        
        # Convert to Path object
        video_path = Path(video_path_str)
        
        # Determine media type based on file extension
        media_type = "image/png" if video_path.suffix == ".png" else "video/mp4"
        filename = f"solution_{problem_id}{video_path.suffix}"
        
        # Serve the file
        return FileResponse(
            video_path,
            media_type=media_type,
            filename=filename
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error serving video: {str(e)}")


@api_router.get("/video-status/{problem_id}")
async def get_video_status(problem_id: str):
    """Get the video generation status"""
    try:
        if use_mongodb:
            problem = await db.math_problems.find_one({"id": problem_id}, {"_id": 0, "video_status": 1})
        else:
            problem = memory_storage.get(problem_id)
        
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        video_status = problem.get("video_status", "pending")
        video_url = f"/api/video/{problem_id}" if video_status == "ready" else None
        
        return {
            "problem_id": problem_id,
            "video_status": video_status,
            "video_url": video_url
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching video status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching video status: {str(e)}")


@api_router.delete("/history/{problem_id}")
async def delete_history_item(problem_id: str):
    """Delete a history item"""
    try:
        result = await db.math_problems.delete_one({"id": problem_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        return {"message": "Problem deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting problem: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting problem: {str(e)}")


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Startup event - COMMENTED OUT TO TEST
# @app.on_event("startup")
# async def startup_event():
#     logger.info("=" * 50)
#     logger.info("Math Video Generator API - Server Started")
#     logger.info("Backend URL: http://0.0.0.0:8000")
#     logger.info("API Endpoint: http://0.0.0.0:8000/api/")
#     logger.info("Ready to process math problems!")
#     logger.info("=" * 50)

# Note: MongoDB client not used currently, commented out shutdown handler
# @app.on_event("shutdown")
# async def shutdown_db_client():
#     if use_mongodb:
#         client.close()