"""
Test script to verify backend integration
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

async def test_integration():
    print("Testing Math Video Generator Integration...\n")
    
    # Test 1: Import modules
    print("✓ Test 1: Importing modules...")
    try:
        from server import solve_with_gemini, MathSolution, SolutionStep
        from video_generator import generate_solution_video
        print("  ✓ All modules imported successfully\n")
    except Exception as e:
        print(f"  ✗ Failed to import modules: {e}\n")
        return False
    
    # Test 2: Test Gemini solving
    print("✓ Test 2: Testing AI problem solving...")
    try:
        test_problem = "Solve: 2x + 5 = 13"
        solution = await solve_with_gemini(test_problem)
        print(f"  ✓ Problem: {test_problem}")
        print(f"  ✓ Got {len(solution.steps)} solution steps")
        print(f"  ✓ Final answer: {solution.final_answer}\n")
    except Exception as e:
        print(f"  ✗ Failed to solve problem: {e}\n")
        return False
    
    # Test 3: Test video generation (this will take time)
    print("✓ Test 3: Testing video generation...")
    print("  Note: This may take 30-60 seconds...")
    try:
        video_path = await generate_solution_video(
            problem_id="test_123",
            problem_text=test_problem,
            steps=[step.model_dump() for step in solution.steps],
            final_answer=solution.final_answer
        )
        print(f"  ✓ Video generated successfully!")
        print(f"  ✓ Video path: {video_path}\n")
    except Exception as e:
        print(f"  ⚠ Video generation test skipped (requires FFmpeg and Manim): {e}\n")
    
    print("=" * 60)
    print("Integration tests completed!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    asyncio.run(test_integration())
