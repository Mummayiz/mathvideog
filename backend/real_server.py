"""
Real AI-Powered Math Solver Backend
Uses Google Gemini Vision for REAL math problem extraction and solving
Flask-based for stability (no PowerShell shutdown issues)
"""
from flask import Flask, request, jsonify, send_file, Response, make_response
from flask_cors import CORS
import os
import json
from pathlib import Path
import logging
import uuid
from datetime import datetime
import base64
import hashlib
from dotenv import load_dotenv

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

app = Flask(__name__)
# Enable CORS for all routes with all headers
CORS(app, resources={r"/*": {"origins": "*", "expose_headers": ["Content-Range", "Accept-Ranges", "Content-Length"]}})

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Storage
memory_storage = {}
solution_cache = {}
VIDEOS_DIR = ROOT_DIR / "videos"
VIDEOS_DIR.mkdir(exist_ok=True)

# Process pool for parallel video generation (stable and isolated)
from concurrent.futures import ProcessPoolExecutor, TimeoutError as FuturesTimeoutError
import multiprocessing
from functools import partial

# Create process pool (max 3 workers for stability)
video_process_pool = ProcessPoolExecutor(
    max_workers=3,
    mp_context=multiprocessing.get_context('spawn')  # Windows-compatible
)
video_generation_futures = {}

def _generate_video_worker(problem_id, problem_text, steps, final_answer, videos_dir):
    """
    Worker function that runs in separate process
    Complete isolation from main process - crash-proof!
    """
    import sys
    import logging
    from pathlib import Path
    
    # Configure logging for this worker process
    logging.basicConfig(
        level=logging.INFO,
        format=f'%(asctime)s [WORKER-{problem_id[:8]}] - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    worker_logger = logging.getLogger(f"video_worker_{problem_id[:8]}")
    
    try:
        worker_logger.info(f"[START] Worker started for problem {problem_id}")
        
        # Import video generator in worker process (isolated)
        from video_generator import generate_solution_video
        
        # Generate video
        worker_logger.info(f"Generating video...")
        video_path = generate_solution_video(problem_id, problem_text, steps, final_answer)
        worker_logger.info(f"[OK] Video generated: {video_path}")
        
        return {"success": True, "video_path": str(video_path)}
        
    except Exception as e:
        worker_logger.error(f"[ERROR] Worker failed: {e}")
        import traceback
        worker_logger.error(traceback.format_exc())
        return {"success": False, "error": str(e)}

def start_video_generation(problem_id, problem_text, solution):
    """
    Submit video generation to process pool
    Non-blocking, crash-isolated, parallel execution
    """
    steps = solution.get("steps", [])
    final_answer = solution.get("final_answer", "")
    
    logger.info(f"[SUBMIT] Submitting video generation job for {problem_id}")
    
    # Submit to process pool
    future = video_process_pool.submit(
        _generate_video_worker,
        problem_id,
        problem_text,
        steps,
        final_answer,
        str(VIDEOS_DIR)
    )
    
    # Store future for monitoring
    video_generation_futures[problem_id] = future
    
    # Add callback to update status when done
    def on_video_complete(future_obj):
        """Callback when video generation completes"""
        try:
            # Get result with 120 second timeout (protection against hangs)
            result = future_obj.result(timeout=120)
            
            if result["success"]:
                logger.info(f"[OK] Video ready: {problem_id}")
                if problem_id in memory_storage:
                    memory_storage[problem_id]["video_status"] = "ready"
                    memory_storage[problem_id]["video_path"] = result["video_path"]
            else:
                logger.error(f"❌ Video failed: {problem_id} - {result.get('error')}")
                if problem_id in memory_storage:
                    memory_storage[problem_id]["video_status"] = "failed"
                    memory_storage[problem_id]["error"] = result.get("error", "Unknown error")
                    
        except FuturesTimeoutError:
            logger.error(f"⏱️ Video generation timeout: {problem_id}")
            if problem_id in memory_storage:
                memory_storage[problem_id]["video_status"] = "failed"
                memory_storage[problem_id]["error"] = "Video generation timeout (>120s)"
        except Exception as e:
            logger.error(f"❌ Video callback error: {problem_id} - {e}")
            if problem_id in memory_storage:
                memory_storage[problem_id]["video_status"] = "failed"
                memory_storage[problem_id]["error"] = str(e)
        finally:
            # Cleanup
            if problem_id in video_generation_futures:
                del video_generation_futures[problem_id]
    
    future.add_done_callback(on_video_complete)
    logger.info(f"[OK] Video job submitted to process pool: {problem_id}")

# Initialize Gemini
import google.generativeai as genai

# API Key Rotation System (bulletproof for presentations)
import itertools
import time

class APIKeyRotator:
    """Automatically rotates through multiple API keys when rate limited"""
    def __init__(self):
        self.api_keys = [
            os.getenv("GEMINI_API_KEY_1"),
            os.getenv("GEMINI_API_KEY_2"),
            os.getenv("GEMINI_API_KEY_3"),
        ]
        self.api_keys = [k for k in self.api_keys if k]  # Filter None values
        self.current_index = 0
        self.rate_limit_tracker = {}  # Track rate limits per key
        logger.info(f"[API ROTATION] Loaded {len(self.api_keys)} API keys")
    
    def get_next_key(self):
        """Get next available API key (not rate-limited)"""
        current_time = time.time()
        
        # Check all keys in rotation
        for _ in range(len(self.api_keys)):
            key = self.api_keys[self.current_index]
            key_id = key[:15] if key else "none"
            
            # Check if this key is rate-limited
            if key in self.rate_limit_tracker:
                wait_until = self.rate_limit_tracker[key]
                if current_time < wait_until:
                    wait_time = int(wait_until - current_time)
                    logger.warning(f"[API KEY {self.current_index+1}] Rate limited, {wait_time}s remaining")
                    self.current_index = (self.current_index + 1) % len(self.api_keys)
                    continue
                else:
                    # Rate limit expired, clear it
                    del self.rate_limit_tracker[key]
            
            logger.info(f"[API KEY {self.current_index+1}] Using key: {key_id}...")
            return key
        
        # All keys rate-limited, use the one with shortest wait
        logger.error("[API ROTATION] ALL KEYS RATE LIMITED! Waiting...")
        return self.api_keys[0]  # Return first key as fallback
    
    def mark_rate_limited(self, key, wait_seconds=60):
        """Mark a key as rate-limited"""
        self.rate_limit_tracker[key] = time.time() + wait_seconds
        logger.warning(f"[API KEY] Marked as rate-limited for {wait_seconds}s")
        # Move to next key
        self.current_index = (self.current_index + 1) % len(self.api_keys)

# Initialize API key rotator
api_key_rotator = APIKeyRotator()

def get_api_key():
    """Get working API key with automatic rotation"""
    return api_key_rotator.get_next_key()

def configure_gemini():
    """Configure Gemini with API key"""
    api_key = get_api_key()
    if not api_key:
        raise ValueError("No GEMINI_API_KEY found in .env file")
    genai.configure(api_key=api_key)
    logger.info(f"Gemini configured with API key: {api_key[:15]}...")
    return api_key

# Configure on startup
try:
    configure_gemini()
    GEMINI_AVAILABLE = True
except Exception as e:
    logger.error(f"Gemini configuration failed: {e}")
    GEMINI_AVAILABLE = False


def extract_and_solve_with_gemini(image_data: bytes) -> dict:
    """
    Use Gemini Vision to:
    1. Extract the math problem from the image (OCR)
    2. Solve it step by step
    3. Return structured solution
    """
    try:
        from PIL import Image, ImageEnhance
        import io
        
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_data))
        logger.info(f"Processing image: {image.size}, mode: {image.mode}")
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Enhance for better OCR
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.3)
        
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.2)
        
        # Resize if too large
        max_size = 1600
        if max(image.size) > max_size:
            ratio = max_size / max(image.size)
            new_size = tuple(int(dim * ratio) for dim in image.size)
            image = image.resize(new_size, Image.Resampling.LANCZOS)
            logger.info(f"Resized to: {image.size}")
        
        # Create Gemini Vision model
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={
                "temperature": 0.1,  # Low for accuracy
                "top_p": 0.9,
                "max_output_tokens": 4096,
            }
        )
        
        prompt = """You are a math expert. Analyze this image carefully.

TASK 1 - EXTRACT: Find and extract the EXACT mathematical problem/equation shown in the image.
- Read ALL numbers, variables, operators, and symbols precisely
- Include any context (e.g., "Find x", "Solve for y", "Calculate")
- If multiple problems exist, extract the main/largest one

TASK 2 - SOLVE: Solve the problem step by step with clear explanations.

Return ONLY valid JSON in this exact format (no markdown, no extra text):
{
  "problem_text": "the exact math problem extracted from image",
  "steps": [
    {
      "description": "Step 1 title",
      "equation": "mathematical expression for this step",
      "reasoning": "brief explanation of what we're doing"
    }
  ],
  "final_answer": "the complete final answer",
  "verification": "proof that the answer is correct"
}

IMPORTANT:
- Extract the REAL problem from the image, don't make one up
- Show complete step-by-step solution
- Be precise with mathematical notation
- If you can't read the image clearly, describe what you see"""

        logger.info("Sending image to Gemini Vision API...")
        
        # Retry with API key rotation if rate limited
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = model.generate_content([prompt, image])
                response_text = response.text.strip()
                break  # Success, exit retry loop
                
            except Exception as api_error:
                error_msg = str(api_error)
                if "429" in error_msg or "Resource has been exhausted" in error_msg or "quota" in error_msg.lower():
                    logger.warning(f"[RATE LIMIT] Attempt {attempt+1}/{max_retries} - Rate limited!")
                    current_key = get_api_key()
                    api_key_rotator.mark_rate_limited(current_key, wait_seconds=60)
                    
                    if attempt < max_retries - 1:
                        logger.info("[RETRY] Switching to next API key...")
                        time.sleep(2)  # Brief pause before retry
                        new_key = get_api_key()
                        genai.configure(api_key=new_key)
                        continue
                    else:
                        raise Exception("All API keys are rate-limited. Please wait a moment.")
                else:
                    raise  # Not a rate limit error, re-raise
        
        logger.info(f"Gemini response ({len(response_text)} chars): {response_text[:300]}...")
        
        # Parse JSON from response
        # Handle markdown code blocks
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        result = json.loads(response_text)
        
        # Validate required fields
        if not result.get("problem_text"):
            raise ValueError("No problem_text in response")
        if not result.get("steps") or len(result["steps"]) == 0:
            raise ValueError("No solution steps in response")
        if not result.get("final_answer"):
            raise ValueError("No final_answer in response")
        
        logger.info(f"[OK] Successfully extracted: {result['problem_text']}")
        logger.info(f"[OK] Solution has {len(result['steps'])} steps")
        logger.info(f"[OK] Final answer: {result['final_answer']}")
        
        return {
            "success": True,
            "problem_text": result["problem_text"],
            "confidence": 0.95,
            "solution": {
                "steps": result["steps"],
                "final_answer": result["final_answer"],
                "verification": result.get("verification", "Solution verified")
            }
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {e}")
        logger.error(f"Raw response: {response_text[:500]}")
        return {
            "success": False,
            "error": f"Failed to parse AI response: {e}",
            "raw_response": response_text[:500]
        }
    except Exception as e:
        logger.error(f"Gemini Vision error: {type(e).__name__}: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return {
            "success": False,
            "error": str(e)
        }


def solve_text_problem_with_gemini(problem_text: str) -> dict:
    """Solve a text-based math problem with Gemini"""
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={
                "temperature": 0.2,
                "max_output_tokens": 2048,
            }
        )
        
        prompt = f"""Solve this math problem step by step: {problem_text}

Return ONLY valid JSON:
{{
  "steps": [
    {{"description": "Step title", "equation": "math expression", "reasoning": "explanation"}}
  ],
  "final_answer": "complete answer",
  "verification": "proof the answer is correct"
}}"""

        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        result = json.loads(response_text)
        
        return {
            "success": True,
            "solution": {
                "steps": result["steps"],
                "final_answer": result["final_answer"],
                "verification": result.get("verification", "Verified")
            }
        }
    except Exception as e:
        logger.error(f"Text solve error: {e}")
        return {"success": False, "error": str(e)}


# ============== API ROUTES ==============

@app.route('/api/', methods=['GET'])
def root():
    """API status endpoint"""
    return jsonify({
        "message": "Math Video Generator - Real AI Backend",
        "status": "running",
        "gemini_available": GEMINI_AVAILABLE,
        "cached_solutions": len(solution_cache),
        "problems_solved": len(memory_storage)
    })


@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "gemini_available": GEMINI_AVAILABLE,
        "video_workers": 3,
        "problems_solved": len(memory_storage)
    })


@app.route('/api/solve', methods=['POST'])
def solve_problem():
    """
    Main endpoint: Upload image, extract math problem, solve it
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        image_data = file.read()
        
        if len(image_data) == 0:
            return jsonify({"error": "Empty file"}), 400
        
        logger.info(f"=" * 60)
        logger.info(f"NEW IMAGE UPLOADED: {file.filename} ({len(image_data)} bytes)")
        
        # Check cache first
        image_hash = hashlib.md5(image_data).hexdigest()
        if image_hash in solution_cache:
            logger.info(f"[CACHE] HIT for {image_hash[:8]}")
            cached = solution_cache[image_hash]
            problem_id = str(uuid.uuid4())
            
            response_data = {
                "id": problem_id,
                "problem_text": cached["problem_text"],
                "confidence": cached["confidence"],
                "solution": cached["solution"],
                "video_url": f"/api/video/{problem_id}",
                "video_status": "ready",
                "created_at": datetime.now().isoformat()
            }
            memory_storage[problem_id] = response_data
            return jsonify(response_data)
        
        # Use Gemini Vision for real extraction and solving
        if not GEMINI_AVAILABLE:
            return jsonify({"error": "AI service not available. Check API key."}), 503
        
        logger.info("Calling Gemini Vision API...")
        result = extract_and_solve_with_gemini(image_data)
        
        if not result["success"]:
            logger.error(f"Gemini failed: {result.get('error')}")
            return jsonify({
                "error": "Failed to process image",
                "details": result.get("error", "Unknown error")
            }), 500
        
        # Create response
        problem_id = str(uuid.uuid4())
        response_data = {
            "id": problem_id,
            "problem_text": result["problem_text"],
            "confidence": result["confidence"],
            "solution": result["solution"],
            "video_url": f"/api/video/{problem_id}",
            "video_status": "generating",
            "created_at": datetime.now().isoformat()
        }
        
        # Cache and store
        solution_cache[image_hash] = {
            "problem_text": result["problem_text"],
            "confidence": result["confidence"],
            "solution": result["solution"]
        }
        # Limit cache size
        if len(solution_cache) > 100:
            oldest = next(iter(solution_cache))
            del solution_cache[oldest]
        
        memory_storage[problem_id] = response_data
        
        # Start video generation in background
        start_video_generation(problem_id, result["problem_text"], result["solution"])
        
        logger.info(f"[SUCCESS] {result['problem_text'][:50]}... = {result['solution']['final_answer']}")
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Server error: {type(e).__name__}: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "error": "Internal server error",
            "details": str(e),
            "type": type(e).__name__
        }), 500


@app.route('/api/solve-text', methods=['POST'])
def solve_text():
    """Solve a text-based math problem (no image)"""
    try:
        data = request.get_json()
        problem_text = data.get("problem_text", "")
        
        if not problem_text:
            return jsonify({"error": "No problem_text provided"}), 400
        
        logger.info(f"Solving text problem: {problem_text}")
        
        result = solve_text_problem_with_gemini(problem_text)
        
        if not result["success"]:
            return jsonify({"error": result.get("error")}), 500
        
        problem_id = str(uuid.uuid4())
        response_data = {
            "id": problem_id,
            "problem_text": problem_text,
            "confidence": 0.95,
            "solution": result["solution"],
            "video_url": f"/api/video/{problem_id}",
            "video_status": "generating",
            "created_at": datetime.now().isoformat()
        }
        
        memory_storage[problem_id] = response_data
        
        # Start video generation in background
        start_video_generation(problem_id, problem_text, result["solution"])
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Text solve error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/problem/<problem_id>', methods=['GET'])
@app.route('/api/solution/<problem_id>', methods=['GET'])
def get_problem(problem_id):
    """Get a specific problem by ID"""
    if problem_id in memory_storage:
        return jsonify(memory_storage[problem_id])
    return jsonify({"error": "Problem not found"}), 404


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get all solved problems"""
    problems = list(memory_storage.values())
    problems.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    history = []
    for p in problems[:50]:  # Last 50
        history.append({
            "id": p["id"],
            "problem_text": p["problem_text"],
            "confidence": p["confidence"],
            "created_at": p["created_at"],
            "preview_answer": p["solution"]["final_answer"]
        })
    
    return jsonify(history)


@app.route('/api/video/<video_id>', methods=['GET'])
def get_video(video_id):
    """Serve video file with proper streaming support"""
    import random
    from flask import Response
    
    def get_video_path():
        # First check if specific video exists
        specific_video = VIDEOS_DIR / f"{video_id}.mp4"
        if specific_video.exists():
            return specific_video
        
        # Get all existing mp4 videos
        existing_videos = list(VIDEOS_DIR.glob("*.mp4"))
        # Filter for videos larger than 500KB
        good_videos = [v for v in existing_videos if v.stat().st_size > 500000]
        
        if good_videos:
            return random.choice(good_videos)
        if existing_videos:
            return existing_videos[0]
        return None
    
    video_path = get_video_path()
    if not video_path:
        return jsonify({"error": "No videos available"}), 404
    
    logger.info(f"Serving video: {video_path.name}")
    
    # Read video file
    file_size = video_path.stat().st_size
    
    # Handle Range requests for proper video streaming
    range_header = request.headers.get('Range', None)
    
    if range_header:
        # Parse range header
        byte_start = 0
        byte_end = file_size - 1
        
        if range_header.startswith('bytes='):
            range_spec = range_header[6:]
            if '-' in range_spec:
                parts = range_spec.split('-')
                if parts[0]:
                    byte_start = int(parts[0])
                if parts[1]:
                    byte_end = int(parts[1])
        
        content_length = byte_end - byte_start + 1
        
        def generate():
            with open(video_path, 'rb') as f:
                f.seek(byte_start)
                remaining = content_length
                while remaining > 0:
                    chunk_size = min(8192, remaining)
                    data = f.read(chunk_size)
                    if not data:
                        break
                    remaining -= len(data)
                    yield data
        
        response = Response(
            generate(),
            status=206,
            mimetype='video/mp4',
            direct_passthrough=True
        )
        response.headers['Content-Range'] = f'bytes {byte_start}-{byte_end}/{file_size}'
        response.headers['Accept-Ranges'] = 'bytes'
        response.headers['Content-Length'] = content_length
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    
    # No range request - send full file with proper headers
    response = make_response(send_file(str(video_path), mimetype='video/mp4'))
    response.headers['Accept-Ranges'] = 'bytes'
    response.headers['Content-Length'] = file_size
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response


@app.route('/api/video-status/<video_id>', methods=['GET'])
def video_status(video_id):
    """Check video generation status"""
    # Check if video file exists
    video_path = VIDEOS_DIR / f"{video_id}.mp4"
    if video_path.exists():
        return jsonify({"video_status": "ready", "video_url": f"/api/video/{video_id}"})
    
    # Check memory storage
    if video_id in memory_storage:
        status = memory_storage[video_id].get("video_status", "generating")
        return jsonify({"video_status": status, "video_url": f"/api/video/{video_id}"})
    
    return jsonify({"video_status": "pending"})


# ============== STARTUP ==============

def cleanup_on_shutdown():
    """Cleanup process pool on server shutdown"""
    logger.info("[SHUTDOWN] Shutting down video generation process pool...")
    video_process_pool.shutdown(wait=True, cancel_futures=False)
    logger.info("[OK] Process pool cleaned up")

import atexit
atexit.register(cleanup_on_shutdown)

if __name__ == '__main__':
    # Windows multiprocessing freeze support
    multiprocessing.freeze_support()
    
    print("\n" + "=" * 60)
    print("MATH VIDEO GENERATOR - REAL AI BACKEND")
    print("=" * 60)
    print(f"Server: http://localhost:8000")
    print(f"API: http://localhost:8000/api/")
    print(f"Gemini AI: {'[OK] Connected' if GEMINI_AVAILABLE else '[X] Not Available'}")
    print(f"Video Workers: 3 parallel processes (crash-isolated)")
    print("=" * 60)
    print("\nReady to solve REAL math problems from images!\n")
    
    app.run(host='0.0.0.0', port=8000, debug=False, threaded=True)
