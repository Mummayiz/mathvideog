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
    
    def __init__(self, problem_text, steps, final_answer, audio_duration=None, **kwargs):
        self.problem_text = problem_text
        self.steps = steps
        self.final_answer = final_answer
        self.audio_duration = audio_duration or 30.0
        
        # Match video duration to be slightly shorter (95%) to ensure it doesn't drag
        video_duration = self.audio_duration * 0.95
        step_count = min(len(steps), 5)
        # Distribute time: 15% intro, 65% steps, 20% conclusion
        self.intro_time = video_duration * 0.15
        self.step_time = (video_duration * 0.65) / max(step_count, 1)
        self.conclusion_time = video_duration * 0.20
        
        logger.info(f"Audio: {self.audio_duration:.1f}s, Video: {video_duration:.1f}s")
        logger.info(f"Timing: intro={self.intro_time:.1f}s, step={self.step_time:.1f}s/step, conclusion={self.conclusion_time:.1f}s")
        super().__init__(**kwargs)
    
    def construct(self):
        # Title - dynamic timing
        title_time = self.intro_time * 0.4
        problem_time = self.intro_time * 0.6
        
        title = Text("Math Solution", font_size=48)
        title.set_color(BLUE)
        self.play(FadeIn(title), run_time=title_time * 0.3)
        self.wait(title_time * 0.6)
        self.play(FadeOut(title), run_time=title_time * 0.15)
        
        # Display the problem
        problem_label = Text("Problem:", font_size=36)
        problem_label.set_color(YELLOW)
        problem_label.to_edge(UP)
        self.play(FadeIn(problem_label), run_time=problem_time * 0.2)
        self.wait(problem_time * 0.08)
        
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
        
        self.play(FadeIn(problem_texts), run_time=problem_time * 0.3)
        self.wait(problem_time * 0.5)
        self.play(FadeOut(problem_label), FadeOut(problem_texts), run_time=problem_time * 0.2)
        
        # Display each step
        step_count = min(len(self.steps), 5)  # Max 5 steps
        for idx in range(step_count):
            step = self.steps[idx]
            
            # Step title
            desc = str(step.get('description', 'Step'))[:40]
            step_title = Text(f"Step {idx+1}: {desc}", font_size=26)
            step_title.set_color(GREEN)
            step_title.to_edge(UP)
            self.play(FadeIn(step_title), run_time=self.step_time * 0.12)
            self.wait(self.step_time * 0.18)
            
            # Equation
            eq_text = str(step.get('equation', ''))[:60].replace('\n', ' ').replace('\r', '')
            equation = Text(eq_text, font_size=28)
            equation.set_color(YELLOW)
            equation.move_to(ORIGIN + UP*0.5)
            self.play(Write(equation), run_time=self.step_time * 0.25)
            self.wait(self.step_time * 0.15)
            
            # Reasoning
            reasoning_str = str(step.get('reasoning', ''))[:80].replace('\n', ' ').replace('\r', '')
            reasoning = Text(reasoning_str, font_size=20)
            reasoning.set_color(GRAY)
            reasoning.next_to(equation, DOWN, buff=0.7)
            self.play(FadeIn(reasoning), run_time=self.step_time * 0.15)
            self.wait(self.step_time * 0.2)
            
            self.play(FadeOut(step_title), FadeOut(equation), FadeOut(reasoning), run_time=self.step_time * 0.1)
        
        # Final answer
        answer_time = self.conclusion_time * 0.6
        end_time = self.conclusion_time * 0.4
        
        final_title = Text("Answer", font_size=40)
        final_title.set_color(BLUE)
        final_title.to_edge(UP)
        self.play(FadeIn(final_title), run_time=answer_time * 0.2)
        self.wait(answer_time * 0.1)
        
        answer_str = str(self.final_answer)[:50].replace('\n', ' ').replace('\r', '')
        answer = Text(answer_str, font_size=36)
        answer.set_color(YELLOW)
        answer.move_to(ORIGIN)
        
        box = SurroundingRectangle(answer, color=YELLOW, buff=0.4)
        
        self.play(Write(answer), run_time=answer_time * 0.3)
        self.wait(answer_time * 0.3)
        self.play(Create(box), run_time=answer_time * 0.2)
        self.wait(answer_time * 0.1)
        
        self.play(FadeOut(final_title), FadeOut(answer), FadeOut(box), run_time=end_time * 0.25)
        
        # End message
        end_msg = Text("Complete!", font_size=44)
        end_msg.set_color(GREEN)
        self.play(FadeIn(end_msg), run_time=end_time * 0.3)
        self.wait(end_time * 0.5)
        self.play(FadeOut(end_msg), run_time=end_time * 0.25)


def generate_narration_script(problem_text: str, steps: list, final_answer: str) -> str:
    """Generate narration script matching video duration"""
    script_parts = []
    
    # Concise introduction
    script_parts.append("Let's solve this problem.")
    
    # Problem statement
    problem_text_clean = str(problem_text)[:60].replace('\n', ' ').replace('\r', '')
    script_parts.append(f"The problem is {problem_text_clean}.")
    
    # Steps - concise format
    for idx, step in enumerate(steps[:5], 1):
        desc = step.get('description', '')[:40]
        equation = step.get('equation', '')[:50]
        reasoning = step.get('reasoning', '')[:60]
        
        if desc:
            script_parts.append(f"Step {idx}: {desc}.")
        if equation:
            script_parts.append(f"{equation}.")
        if reasoning:
            script_parts.append(f"{reasoning}.")
    
    # Final answer - concise
    answer_text = str(final_answer)[:40].replace('\n', ' ').replace('\r', '')
    script_parts.append(f"The final answer is {answer_text}.")
    script_parts.append("Complete.")
    
    # Join with single space for faster narration
    return " ".join(script_parts)


def estimate_audio_duration(script: str) -> float:
    """Estimate audio duration based on script length
    Average speaking rate: ~150 words per minute (normal speed TTS)
    """
    words = len(script.split())
    words_per_second = 150 / 60  # ~2.5 words per second
    duration = words / words_per_second
    # Add small buffer for pauses
    duration += 1.0
    logger.info(f"Estimated audio duration: {duration:.1f}s for {words} words")
    return duration


def generate_voice_over(script: str, output_path: str):
    """Generate voice-over audio from script using gTTS"""
    try:
        logger.info(f"Generating voice-over: {len(script)} characters")
        # Use normal speed for better sync with video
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
        
        # Generate narration script first
        narration_script = generate_narration_script(problem_text, steps, final_answer)
        logger.info(f"Narration script: {len(narration_script)} characters")
        
        # Generate audio FIRST to get actual duration
        audio_path = VIDEOS_DIR / f"{problem_id}_audio.mp3"
        logger.info("Generating voice-over first to determine duration...")
        voice_success = generate_voice_over(narration_script, str(audio_path))
        
        actual_audio_duration = None
        if voice_success and audio_path.exists():
            # Get ACTUAL audio duration
            import subprocess
            probe_audio_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(audio_path)
            ]
            
            try:
                probe_audio_result = subprocess.run(probe_audio_cmd, capture_output=True, text=True, timeout=10)
                actual_audio_duration = float(probe_audio_result.stdout.strip())
                logger.info(f"Actual audio duration: {actual_audio_duration:.2f} seconds")
            except Exception as e:
                logger.warning(f"Could not get audio duration: {e}")
                actual_audio_duration = estimate_audio_duration(narration_script)
        else:
            logger.warning("Audio generation failed, using estimated duration")
            actual_audio_duration = estimate_audio_duration(narration_script)
        
        logger.info(f"Creating video to match audio duration of {actual_audio_duration:.2f}s")
        
        # Create a custom scene class with the solution data and ACTUAL audio duration
        class CustomScene(MathSolutionScene):
            def __init__(self, **kwargs):
                super().__init__(problem_text, steps, final_answer, audio_duration=actual_audio_duration, **kwargs)
        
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
        
        # Audio already generated earlier, just verify it exists
        logger.info(f"Using pre-generated audio: {audio_path}")
        
        if audio_path.exists():
            # Get video duration to verify sync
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
                logger.info(f"Generated video duration: {video_duration:.2f}s, Audio duration: {actual_audio_duration:.2f}s")
                logger.info(f"Duration difference: {abs(video_duration - actual_audio_duration):.2f}s")
            except Exception as e:
                logger.warning(f"Could not verify video duration: {e}")
            
            # Combine video and audio using FFmpeg
            logger.info("Combining video with voice-over...")
            temp_output = VIDEOS_DIR / f"{problem_id}_temp.mp4"
            
            # Simple merge - audio will play at natural slow pace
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
