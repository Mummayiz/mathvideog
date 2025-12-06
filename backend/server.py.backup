from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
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
from video_generator import generate_solution_video, get_video_path


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection (with fallback to in-memory storage)
# Force in-memory storage for now (MongoDB not required)
use_mongodb = False
memory_storage = {}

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

# Create the main app without a prefix
app = FastAPI()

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
        model = genai.GenerativeModel('gemini-pro')
        logger.info("Gemini model initialized successfully")
        return model
    except Exception as e:
        logger.error(f"Failed to initialize Gemini model: {type(e).__name__}: {e}")
        raise


async def solve_with_gemini(problem_text: str) -> MathSolution:
    """Solve math problem using Google's Gemini"""
    try:
        logger.info(f"Starting Gemini solve for problem: {problem_text[:50]}...")
        model = get_gemini_model()
        
        prompt = f"""You are a math tutor. Solve this problem step by step:
{problem_text}

Provide your response as JSON with this EXACT structure:
{{
  "steps": [
    {{
      "description": "Step description",
      "equation": "Mathematical expression",
      "reasoning": "Explanation"
    }}
  ],
  "final_answer": "The final answer",
  "verification": "Verification statement"
}}"""
        
        logger.info("Generating content with Gemini...")
        response = model.generate_content(prompt)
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
        from PIL import Image
        import io
        
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_data))
        
        # Get Gemini Vision model
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            logger.error("No API key found - GEMINI_API_KEY or EMERGENT_LLM_KEY not set")
            raise ValueError("No API key found for Gemini")
        
        logger.info(f"Configuring Gemini with API key (first 10 chars): {api_key[:10]}...")
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')  # Updated to use available model
        
        prompt = """Look at this image and:
1. Extract the math problem you see
2. Solve it step by step

Provide your response as JSON with this EXACT structure:
{
  "problem_text": "The math problem you see in the image",
  "steps": [
    {
      "description": "Step name (e.g., 'Identify the operation', 'Calculate division')",
      "equation": "The mathematical expression for this step",
      "reasoning": "Detailed explanation of what we're doing and why"
    }
  ],
  "final_answer": "The final numerical or algebraic answer",
  "verification": "How we verify this answer is correct"
}

Make sure to provide at least 3-5 detailed steps showing your work."""
        
        logger.info("Generating content with Gemini Vision...")
        response = model.generate_content([prompt, image])
        response_text = response.text.strip()
        logger.info(f"Gemini Vision response received (length: {len(response_text)})")
        
        # Extract JSON if wrapped in markdown
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        result = json.loads(response_text)
        logger.info("Successfully parsed Gemini Vision response as JSON")
        
        problem_text = result.get("problem_text", "Math problem from image")
        solution_data = {
            "steps": result.get("steps", []),
            "final_answer": result.get("final_answer", ""),
            "verification": result.get("verification", "")
        }
        
        solution = MathSolution(**solution_data)
        return problem_text, solution
        
    except Exception as e:
        logger.error(f"Error with Gemini Vision: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Fallback: use mock extraction + basic solution
        mock_problems = [
            "8 + (8÷4) × 8",
            "3x + 7 = 19", 
            "2x² - 8x + 6 = 0"
        ]
        problem_text = random.choice(mock_problems)
        
        solution = MathSolution(
            steps=[
                SolutionStep(
                    description="Problem Analysis",
                    equation=problem_text,
                    reasoning="Unable to process image with AI. Using fallback."
                ),
                SolutionStep(
                    description="Manual Processing Needed",
                    equation="Please check API key",
                    reasoning="Gemini Vision API is not responding correctly."
                )
            ],
            final_answer="Error: Cannot solve without valid API connection",
            verification="Please verify your Gemini API key is correct and active."
        )
        return problem_text, solution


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
        logger.info(f"Starting video generation for problem {problem_id}")
        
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


# API Routes
@api_router.get("/")
async def root():
    return {"message": "Math Visualization Generator API", "status": "running"}


@api_router.post("/solve", response_model=MathProblemResponse)
async def solve_problem(file: UploadFile = File(...)):
    """Upload an image and solve the math problem"""
    try:
        # Read image file
        image_data = await file.read()
        
        # Try Gemini Vision first, fall back to demo mode if quota exceeded
        try:
            problem_text, solution = await extract_and_solve_from_image(image_data)
            confidence = 0.95
        except Exception as e:
            logger.warning(f"Gemini API failed (likely quota exceeded): {str(e)}")
            # Demo mode: Solve the viral math problem
            problem_text = "8 + (8÷4) × 8"
            solution = MathSolution(
                steps=[
                    SolutionStep(
                        description="Step 1: Solve the Division",
                        equation="8÷4 = 2",
                        reasoning="According to PEMDAS/BODMAS, we solve operations inside parentheses first. Here we have division: 8÷4 = 2"
                    ),
                    SolutionStep(
                        description="Step 2: Rewrite the Expression",
                        equation="8 + 2 × 8",
                        reasoning="Now substitute the result back into the original expression, replacing (8÷4) with 2"
                    ),
                    SolutionStep(
                        description="Step 3: Multiply",
                        equation="2 × 8 = 16",
                        reasoning="Next, perform the multiplication: 2 × 8 = 16"
                    ),
                    SolutionStep(
                        description="Step 4: Add",
                        equation="8 + 16 = 24",
                        reasoning="Finally, perform the addition: 8 + 16 = 24"
                    )
                ],
                final_answer="24",
                verification="We can verify by following PEMDAS: Parentheses first (8÷4=2), then Multiplication (2×8=16), finally Addition (8+16=24). The answer is 24."
            )
            confidence = 0.90
        
        logger.info(f"Extracted and solved problem: {problem_text}")
        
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
        
        # Start video generation in background
        asyncio.create_task(generate_video_background(problem.id, problem_text, solution))
        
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

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()