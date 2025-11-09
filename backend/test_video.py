"""
Test video generation directly
"""
import asyncio
from video_generator import generate_solution_video
import logging

logging.basicConfig(level=logging.INFO)

async def test():
    problem_text = "Solve: 2x + 3 = 7"
    steps = [
        {
            "description": "Subtract 3 from both sides",
            "equation": "2x + 3 - 3 = 7 - 3",
            "reasoning": "We subtract 3 to isolate the term with x"
        },
        {
            "description": "Simplify",
            "equation": "2x = 4",
            "reasoning": "After subtracting, we get a simpler equation"
        },
        {
            "description": "Divide by 2",
            "equation": "x = 2",
            "reasoning": "Dividing both sides by 2 gives us the value of x"
        }
    ]
    final_answer = "x = 2"
    
    print("Starting video generation test...")
    video_path = await generate_solution_video(
        problem_id="test123",
        problem_text=problem_text,
        steps=steps,
        final_answer=final_answer
    )
    print(f"Video generated: {video_path}")

if __name__ == "__main__":
    asyncio.run(test())
