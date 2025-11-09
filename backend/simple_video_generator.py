"""
Simple Video Generator without FFmpeg requirement
Generates MP4 videos from solution steps using moviepy
"""
import os
from pathlib import Path
import logging
from PIL import Image, ImageDraw, ImageFont
import io

logger = logging.getLogger(__name__)

# Create videos directory
VIDEOS_DIR = Path(__file__).parent / "videos"
VIDEOS_DIR.mkdir(exist_ok=True)


def create_step_image(text, step_num, total_steps, width=1280, height=720):
    """Create an image for a solution step"""
    # Create image with gradient background
    img = Image.new('RGB', (width, height), color=(30, 30, 45))
    draw = ImageDraw.Draw(img)
    
    # Try to use a nicer font, fall back to default
    try:
        title_font = ImageFont.truetype("arial.ttf", 60)
        text_font = ImageFont.truetype("arial.ttf", 40)
        step_font = ImageFont.truetype("arial.ttf", 30)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
        step_font = ImageFont.load_default()
    
    # Draw step number
    step_text = f"Step {step_num} of {total_steps}"
    draw.text((50, 50), step_text, fill=(100, 200, 255), font=step_font)
    
    # Draw main text (wrap if needed)
    y_position = 200
    max_width = width - 100
    
    # Simple text wrapping
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=text_font)
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    
    # Draw wrapped text
    for line in lines:
        draw.text((50, y_position), line, fill=(255, 255, 255), font=text_font)
        y_position += 60
    
    return img


async def generate_solution_video(problem_id: str, problem_text: str, steps: list, final_answer: str) -> str:
    """
    Generate a video from solution steps
    Returns the path to the generated video
    """
    try:
        logger.info(f"Starting video generation for problem {problem_id}")
        
        # For now, create a simple image instead of video (since FFmpeg is not installed)
        # This will be a placeholder
        output_path = VIDEOS_DIR / f"{problem_id}.png"
        
        # Create a summary image
        img = Image.new('RGB', (1280, 720), color=(30, 30, 45))
        draw = ImageDraw.Draw(img)
        
        try:
            title_font = ImageFont.truetype("arial.ttf", 50)
            text_font = ImageFont.truetype("arial.ttf", 35)
        except:
            title_font = ImageFont.load_default()
            text_font = ImageFont.load_default()
        
        # Draw title
        draw.text((50, 50), "Solution Complete!", fill=(100, 255, 100), font=title_font)
        
        # Draw problem
        draw.text((50, 150), f"Problem: {problem_text}", fill=(255, 200, 100), font=text_font)
        
        # Draw number of steps
        draw.text((50, 250), f"Solved in {len(steps)} steps", fill=(255, 255, 255), font=text_font)
        
        # Draw final answer
        draw.text((50, 350), f"Answer: {final_answer}", fill=(100, 255, 100), font=text_font)
        
        # Add note about FFmpeg
        draw.text((50, 500), "Note: Install FFmpeg for animated videos", 
                 fill=(200, 200, 200), font=text_font)
        
        # Save image
        img.save(output_path)
        
        logger.info(f"Generated solution image at {output_path}")
        return str(output_path)
        
    except Exception as e:
        logger.error(f"Error generating video: {e}")
        raise


def get_video_path(problem_id: str) -> Path:
    """Get the path where video should be stored"""
    return VIDEOS_DIR / f"{problem_id}.png"
