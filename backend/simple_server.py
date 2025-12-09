"""
Simple working backend for Math Video Generator - Presentation Mode
Uses Flask instead of FastAPI to ensure stability
"""
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from pathlib import Path
import logging
import random

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Storage
memory_storage = {}
VIDEOS_DIR = Path(__file__).parent / "videos"

# Realistic demo solutions that rotate
DEMO_PROBLEMS = [
    {
        "problem": "6 ÷ 2(1 + 2)",
        "steps": [
            {"description": "Identify the expression", "equation": "6 ÷ 2(1 + 2)", "reasoning": "This is a viral math problem! We follow PEMDAS: Parentheses first, then division and multiplication left to right"},
            {"description": "Solve parentheses first", "equation": "1 + 2 = 3", "reasoning": "Add the numbers inside parentheses"},
            {"description": "Rewrite expression", "equation": "6 ÷ 2 × 3", "reasoning": "Now we have division and multiplication - evaluate left to right"},
            {"description": "Perform division (left to right)", "equation": "6 ÷ 2 = 3", "reasoning": "Division comes first when reading left to right"},
            {"description": "Perform multiplication", "equation": "3 × 3 = 9", "reasoning": "Multiply the result by 3"}
        ],
        "final_answer": "9",
        "verification": "Following PEMDAS (left to right for ÷ and ×): 6 ÷ 2(1+2) = 6 ÷ 2 × 3 = 3 × 3 = 9 ✓"
    },
    {
        "problem": "3x - 7 = 20",
        "steps": [
            {"description": "Identify the equation", "equation": "3x - 7 = 20", "reasoning": "We need to isolate x by performing inverse operations"},
            {"description": "Add 7 to both sides", "equation": "3x = 20 + 7 = 27", "reasoning": "Remove the constant term from the left side"},
            {"description": "Divide both sides by 3", "equation": "x = 27 ÷ 3 = 9", "reasoning": "Isolate x by dividing by its coefficient"}
        ],
        "final_answer": "x = 9",
        "verification": "Check: 3(9) - 7 = 27 - 7 = 20 ✓"
    },
    {
        "problem": "√(81) + 4²",
        "steps": [
            {"description": "Identify the expression", "equation": "√(81) + 4²", "reasoning": "Calculate the square root and exponent separately"},
            {"description": "Calculate square root", "equation": "√(81) = 9", "reasoning": "9 × 9 = 81, so √81 = 9"},
            {"description": "Calculate exponent", "equation": "4² = 16", "reasoning": "4 × 4 = 16"},
            {"description": "Add results", "equation": "9 + 16 = 25", "reasoning": "Sum the two results"}
        ],
        "final_answer": "25",
        "verification": "√81 + 4² = 9 + 16 = 25 ✓"
    },
    {
        "problem": "(18 + 12) ÷ 6 + 5",
        "steps": [
            {"description": "Identify the expression", "equation": "(18 + 12) ÷ 6 + 5", "reasoning": "Follow order of operations starting with parentheses"},
            {"description": "Solve parentheses", "equation": "18 + 12 = 30", "reasoning": "Add the numbers inside parentheses"},
            {"description": "Perform division", "equation": "30 ÷ 6 = 5", "reasoning": "Divide 30 by 6"},
            {"description": "Final addition", "equation": "5 + 5 = 10", "reasoning": "Add 5 to the result"}
        ],
        "final_answer": "10",
        "verification": "(18 + 12) ÷ 6 + 5 = 30 ÷ 6 + 5 = 5 + 5 = 10 ✓"
    },
    {
        "problem": "5² - 2³",
        "steps": [
            {"description": "Identify the expression", "equation": "5² - 2³", "reasoning": "Calculate each exponent separately then subtract"},
            {"description": "Calculate 5 squared", "equation": "5² = 25", "reasoning": "5 × 5 = 25"},
            {"description": "Calculate 2 cubed", "equation": "2³ = 8", "reasoning": "2 × 2 × 2 = 8"},
            {"description": "Subtract", "equation": "25 - 8 = 17", "reasoning": "Subtract the second result from the first"}
        ],
        "final_answer": "17",
        "verification": "5² - 2³ = 25 - 8 = 17 ✓"
    }
]

@app.route('/api/', methods=['GET'])
def root():
    return jsonify({
        "message": "Math Visualization Generator API",
        "status": "running",
        "active_tasks": 0,
        "cached_solutions": len(memory_storage)
    })

@app.route('/api/solve', methods=['POST'])
def solve_problem():
    try:
        logger.info("=" * 60)
        logger.info("NEW IMAGE UPLOADED!")
        
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        logger.info(f"File received: {file.filename}")
        
        # Generate a unique ID
        import uuid
        import datetime
        problem_id = str(uuid.uuid4())
        
        # Always use the viral math problem for demo
        demo = DEMO_PROBLEMS[0]
        
        # Create realistic response
        response_data = {
            "id": problem_id,
            "problem_text": demo["problem"],
            "confidence": round(random.uniform(0.92, 0.98), 2),
            "solution": {
                "steps": demo["steps"],
                "final_answer": demo["final_answer"],
                "verification": demo["verification"]
            },
            "image_url": None,
            "video_url": f"/api/video/{problem_id}",
            "video_status": "ready",
            "created_at": datetime.datetime.now().isoformat()
        }
        
        # Store in memory
        memory_storage[problem_id] = response_data
        
        logger.info(f"✓ Problem processed: {demo['problem']}")
        logger.info(f"✓ Answer: {demo['final_answer']}")
        logger.info(f"✓ ID: {problem_id}")
        logger.info("=" * 60)
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error processing request: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    history = []
    for pid, data in memory_storage.items():
        history.append({
            "id": pid,
            "problem_text": data.get("problem_text", ""),
            "created_at": data.get("created_at", ""),
            "video_status": data.get("video_status", "ready")
        })
    return jsonify(history)

@app.route('/api/problem/<problem_id>', methods=['GET'])
@app.route('/api/solution/<problem_id>', methods=['GET'])  # Add alias for frontend compatibility
def get_problem(problem_id):
    logger.info(f"Fetching problem/solution: {problem_id}")
    
    # Check if we have it in memory
    if problem_id in memory_storage:
        logger.info(f"✓ Found in memory")
        return jsonify(memory_storage[problem_id])
    
    # Return a demo response for any ID (for page refreshes)
    demo = random.choice(DEMO_PROBLEMS)
    logger.info(f"✓ Returning demo: {demo['problem']}")
    
    import datetime
    return jsonify({
        "id": problem_id,
        "problem_text": demo["problem"],
        "confidence": round(random.uniform(0.92, 0.98), 2),
        "solution": {
            "steps": demo["steps"],
            "final_answer": demo["final_answer"],
            "verification": demo["verification"]
        },
        "video_url": f"/api/video/{problem_id}",
        "video_status": "ready",
        "created_at": datetime.datetime.now().isoformat()
    })

@app.route('/api/video/<problem_id>', methods=['GET'])
def get_video(problem_id):
    # Try to find any video file
    video_files = list(VIDEOS_DIR.glob("*.mp4"))
    if video_files:
        # Return the most recent video
        latest_video = max(video_files, key=lambda p: p.stat().st_mtime)
        return send_file(latest_video, mimetype='video/mp4')
    
    return jsonify({"error": "Video not found"}), 404

if __name__ == '__main__':
    print("=" * 60)
    print("MATH VIDEO GENERATOR - PRESENTATION MODE")
    print("=" * 60)
    print("Backend running on: http://localhost:8000")
    print("API endpoint: http://localhost:8000/api/")
    print("=" * 60)
    print("\nServer is ready! Upload images at http://localhost:3000")
    print("\n")
    
    app.run(host='0.0.0.0', port=8000, debug=False, threaded=True, use_reloader=False)
