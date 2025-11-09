"""
Video Generator using Manim
Generates step-by-step math solution videos with voice-over
"""
from manim import *
import os
from pathlib import Path
import logging
from gtts import gTTS
import tempfile

logger = logging.getLogger(__name__)

# Create videos directory
VIDEOS_DIR = Path(__file__).parent / "videos"
VIDEOS_DIR.mkdir(exist_ok=True)


class MathSolutionScene(Scene):
    """Manim scene for rendering math solutions"""
    
    def __init__(self, problem_text, steps, final_answer, **kwargs):
        self.problem_text = problem_text
        self.steps = steps
        self.final_answer = final_answer
        super().__init__(**kwargs)
    
    def construct(self):
        # Title
        title = Text("Math Solution", font_size=48)
        title.set_color(BLUE)
        self.play(FadeIn(title), run_time=1.5)
        self.wait(1.5)
        self.play(FadeOut(title))
        self.wait(0.5)
        
        # Display the problem
        problem_label = Text("Problem:", font_size=36)
        problem_label.set_color(YELLOW)
        problem_label.to_edge(UP)
        self.play(FadeIn(problem_label), run_time=1)
        self.wait(0.5)
        
        # Problem text - clean and simple
        problem_str = str(self.problem_text)[:100].replace('\n', ' ').replace('\r', '')
        problem_lines = []
        # Split into 40-char chunks
        for i in range(0, len(problem_str), 40):
            chunk = problem_str[i:i+40]
            problem_lines.append(chunk)
        
        # Create text objects for each line
        problem_texts = VGroup()
        for line in problem_lines[:3]:  # Max 3 lines
            txt = Text(line, font_size=24)
            problem_texts.add(txt)
        problem_texts.arrange(DOWN, buff=0.3)
        problem_texts.next_to(problem_label, DOWN, buff=0.5)
        
        self.play(FadeIn(problem_texts), run_time=1.5)
        self.wait(2)
        self.play(FadeOut(problem_label), FadeOut(problem_texts))
        self.wait(0.5)
        
        # Display each step
        step_count = min(len(self.steps), 5)  # Max 5 steps
        for idx in range(step_count):
            step = self.steps[idx]
            
            # Step title
            desc = str(step.get('description', 'Step'))[:40]
            step_title = Text(f"Step {idx+1}: {desc}", font_size=26)
            step_title.set_color(GREEN)
            step_title.to_edge(UP)
            self.play(FadeIn(step_title), run_time=1)
            self.wait(0.5)
            
            # Equation
            eq_text = str(step.get('equation', ''))[:60].replace('\n', ' ').replace('\r', '')
            equation = Text(eq_text, font_size=28)
            equation.set_color(YELLOW)
            equation.move_to(ORIGIN + UP*0.5)
            self.play(Write(equation), run_time=1.5)
            self.wait(1)
            
            # Reasoning
            reasoning_str = str(step.get('reasoning', ''))[:80].replace('\n', ' ').replace('\r', '')
            reasoning = Text(reasoning_str, font_size=20)
            reasoning.set_color(GRAY)
            reasoning.next_to(equation, DOWN, buff=0.7)
            self.play(FadeIn(reasoning), run_time=1)
            self.wait(2)
            
            self.play(FadeOut(step_title), FadeOut(equation), FadeOut(reasoning))
            self.wait(0.3)
        
        # Final answer
        final_title = Text("Answer", font_size=40)
        final_title.set_color(BLUE)
        final_title.to_edge(UP)
        self.play(FadeIn(final_title), run_time=1)
        self.wait(0.5)
        
        answer_str = str(self.final_answer)[:50].replace('\n', ' ').replace('\r', '')
        answer = Text(answer_str, font_size=36)
        answer.set_color(YELLOW)
        answer.move_to(ORIGIN)
        
        box = SurroundingRectangle(answer, color=YELLOW, buff=0.4)
        
        self.play(Write(answer), run_time=1.5)
        self.wait(0.5)
        self.play(Create(box), run_time=1)
        self.wait(2)
        
        self.play(FadeOut(final_title), FadeOut(answer), FadeOut(box))
        self.wait(0.5)
        
        # End message
        end_msg = Text("Complete!", font_size=44)
        end_msg.set_color(GREEN)
        self.play(FadeIn(end_msg), run_time=1)
        self.wait(2)
        self.play(FadeOut(end_msg))
        self.wait(0.5)


def generate_narration_script(problem_text: str, steps: list, final_answer: str) -> str:
    """Generate narration script matching video duration"""
    script_parts = []
    
    # Introduction with pause
    script_parts.append("Welcome. Let's solve this math problem step by step.")
    
    # Problem statement
    problem_text_clean = str(problem_text)[:80].replace('\n', ' ').replace('\r', '')
    script_parts.append(f"The problem is: {problem_text_clean}. Now let's work through the solution.")
    
    # Steps with details
    for idx, step in enumerate(steps[:5], 1):
        desc = step.get('description', '')[:50]
        equation = step.get('equation', '')[:60]
        reasoning = step.get('reasoning', '')[:70]
        
        if desc:
            script_parts.append(f"In step {idx}, we will {desc}.")
        if equation:
            script_parts.append(f"This gives us: {equation}.")
        if reasoning:
            script_parts.append(f"{reasoning}.")
    
    # Final answer with conclusion
    answer_text = str(final_answer)[:50].replace('\n', ' ').replace('\r', '')
    script_parts.append(f"After working through all the steps, we find that the final answer is: {answer_text}.")
    script_parts.append("This completes our solution. Thank you for watching.")
    
    # Join with natural pauses
    return " ".join(script_parts)


def generate_voice_over(script: str, output_path: str):
    """Generate voice-over audio from script using gTTS"""
    try:
        logger.info(f"Generating voice-over: {len(script)} characters")
        tts = gTTS(text=script, lang='en', slow=False)
        tts.save(output_path)
        logger.info(f"Voice-over saved to: {output_path}")
        return True
    except Exception as e:
        logger.error(f"Error generating voice-over: {e}")
        return False
    
    def sanitize_latex(self, text):
        """Sanitize text for LaTeX rendering"""
        # Replace common problematic characters
        text = str(text)
        # Remove or replace characters that might cause issues
        replacements = {
            '÷': '\\div',
            '×': '\\times',
            '≠': '\\neq',
            '≤': '\\leq',
            '≥': '\\geq',
            '∫': '\\int',
            '∑': '\\sum',
            '√': '\\sqrt',
            '∞': '\\infty',
            'π': '\\pi',
            '²': '^2',
            '³': '^3',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text


async def generate_solution_video(problem_id: str, problem_text: str, steps: list, final_answer: str) -> str:
    """
    Generate a video for the math solution using Manim
    
    Args:
        problem_id: Unique identifier for the problem
        problem_text: The math problem text
        steps: List of solution steps (each with description, equation, reasoning)
        final_answer: The final answer
    
    Returns:
        Path to the generated video file
    """
    try:
        logger.info(f"Generating video for problem {problem_id}")
        
        # Create a custom scene class with the solution data
        class CustomScene(MathSolutionScene):
            def __init__(self, **kwargs):
                super().__init__(problem_text, steps, final_answer, **kwargs)
        
        # Output file path
        output_file = VIDEOS_DIR / f"{problem_id}.mp4"
        
        # Configure Manim to render the scene
        # Use temporary output name to avoid conflicts
        temp_scene_name = f"MathSolution_{problem_id}"
        
        from manim import config as manim_config
        manim_config.quality = "medium_quality"
        manim_config.frame_rate = 30
        manim_config.pixel_height = 720
        manim_config.pixel_width = 1280
        manim_config.preview = False
        manim_config.verbosity = "INFO"
        
        logger.info(f"Starting Manim render...")
        # Render the scene
        scene = CustomScene()
        scene.render()
        logger.info(f"Manim render completed")
        
        # Find the generated video file in media/videos
        # Manim puts videos in media/videos/720p30/CustomScene.mp4
        media_dir = Path(__file__).parent / "media" / "videos" / "720p30"
        expected_video = media_dir / "CustomScene.mp4"
        
        video_without_audio = None
        if expected_video.exists():
            video_without_audio = expected_video
        else:
            # Fallback: search for any recent mp4 in media dir
            media_root = Path(__file__).parent / "media" / "videos"
            if media_root.exists():
                # Find all mp4 files (excluding partial)
                video_files = [f for f in media_root.rglob("*.mp4") if "partial" not in str(f)]
                if video_files:
                    # Get the most recent one
                    video_without_audio = max(video_files, key=lambda f: f.stat().st_mtime)
        
        if not video_without_audio:
            raise Exception("Video file not found after rendering")
        
        # Generate voice-over
        logger.info("Generating voice-over...")
        narration_script = generate_narration_script(problem_text, steps, final_answer)
        audio_path = VIDEOS_DIR / f"{problem_id}_audio.mp3"
        
        voice_success = generate_voice_over(narration_script, str(audio_path))
        
        if voice_success and audio_path.exists():
            # Get video duration
            import subprocess
            probe_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_without_audio)
            ]
            
            try:
                probe_result = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=10)
                video_duration = float(probe_result.stdout.strip())
                logger.info(f"Video duration: {video_duration} seconds")
            except Exception as e:
                logger.warning(f"Could not get video duration: {e}")
                video_duration = 48.0  # Default fallback
            
            # Get audio duration
            probe_audio_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(audio_path)
            ]
            
            try:
                probe_audio_result = subprocess.run(probe_audio_cmd, capture_output=True, text=True, timeout=10)
                audio_duration = float(probe_audio_result.stdout.strip())
                logger.info(f"Audio duration: {audio_duration} seconds")
            except Exception as e:
                logger.warning(f"Could not get audio duration: {e}")
                audio_duration = video_duration
            
            # Calculate speed adjustment needed
            speed_factor = audio_duration / video_duration if video_duration > 0 else 1.0
            
            # Clamp speed factor to FFmpeg atempo limits (0.5 to 2.0)
            if speed_factor > 2.0:
                speed_factor = 2.0
                logger.warning(f"Speed factor clamped to 2.0 (audio much longer than video)")
            elif speed_factor < 0.5:
                speed_factor = 0.5
                logger.warning(f"Speed factor clamped to 0.5 (audio much shorter than video)")
            
            logger.info(f"Audio speed adjustment factor: {speed_factor}")
            
            # Combine video and audio using FFmpeg with audio speed adjustment
            logger.info("Combining video with voice-over...")
            temp_output = VIDEOS_DIR / f"{problem_id}_temp.mp4"
            
            # Adjust audio speed to match video duration
            if speed_factor > 1.05 or speed_factor < 0.95:
                # Significant difference, adjust audio speed
                ffmpeg_cmd = [
                    'ffmpeg', '-y',
                    '-i', str(video_without_audio),
                    '-i', str(audio_path),
                    '-filter_complex', f'[1:a]atempo={speed_factor}[a]',
                    '-map', '0:v:0',
                    '-map', '[a]',
                    '-c:v', 'copy',
                    '-c:a', 'aac',
                    '-shortest',
                    str(temp_output)
                ]
            else:
                # Minor difference, no adjustment needed
                ffmpeg_cmd = [
                    'ffmpeg', '-y',
                    '-i', str(video_without_audio),
                    '-i', str(audio_path),
                    '-c:v', 'copy',
                    '-c:a', 'aac',
                    '-map', '0:v:0',
                    '-map', '1:a:0',
                    '-shortest',
                    str(temp_output)
                ]
            
            try:
                result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True, timeout=60)
                if result.returncode == 0 and temp_output.exists():
                    import shutil
                    shutil.move(str(temp_output), str(output_file))
                    logger.info(f"Video with voice-over created: {output_file}")
                    # Clean up
                    audio_path.unlink(missing_ok=True)
                else:
                    logger.warning(f"FFmpeg failed, using video without audio. Error: {result.stderr}")
                    import shutil
                    shutil.copy2(video_without_audio, output_file)
            except Exception as e:
                logger.error(f"Error combining audio: {e}")
                import shutil
                shutil.copy2(video_without_audio, output_file)
        else:
            # No audio, just copy video
            logger.info("Skipping voice-over, using video only")
            import shutil
            shutil.copy2(video_without_audio, output_file)
        
        # Check file size
        file_size = output_file.stat().st_size
        logger.info(f"Final video file size: {file_size} bytes")
        return str(output_file)
        
    except Exception as e:
        logger.error(f"Error generating video: {str(e)}")
        raise


def get_video_path(problem_id: str) -> str:
    """Get the path to a generated video"""
    video_path = VIDEOS_DIR / f"{problem_id}.mp4"
    if video_path.exists():
        return str(video_path)
    return None


def cleanup_old_videos(max_age_days: int = 7):
    """Clean up videos older than specified days"""
    import time
    current_time = time.time()
    max_age_seconds = max_age_days * 24 * 60 * 60
    
    for video_file in VIDEOS_DIR.glob("*.mp4"):
        if current_time - os.path.getctime(video_file) > max_age_seconds:
            try:
                os.remove(video_file)
                logger.info(f"Cleaned up old video: {video_file}")
            except Exception as e:
                logger.error(f"Error cleaning up video {video_file}: {e}")
