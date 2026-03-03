#!/usr/bin/env python3
"""
Novel to Video Pipeline
Main entry point for converting novels to Minecraft videos.
"""
import sys
import json
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser import parse_novel_simple, script_to_dict
from minecraft_controller import MinecraftController
from video_recorder import VideoRecorder, TTSGenerator, SubtitleGenerator


def load_novel(filepath: str) -> str:
    """Load novel text from file."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Novel file not found: {filepath}")
    return path.read_text(encoding='utf-8')


def save_script(script_dict: dict, output_path: str):
    """Save parsed script to JSON."""
    Path(output_path).write_text(json.dumps(script_dict, indent=2), encoding='utf-8')
    print(f"[Pipeline] Script saved: {output_path}")


def run_pipeline(novel_path: str, output_dir: str = "output", mock: bool = True):
    """Run full novel-to-video pipeline."""
    
    print("=" * 60)
    print("NOVEL TO VIDEO PIPELINE")
    print("=" * 60)
    
    # Step 1: Load and parse novel
    print("\n[1/5] Loading novel...")
    novel_text = load_novel(novel_path)
    title = Path(novel_path).stem
    print(f"      Title: {title}")
    print(f"      Length: {len(novel_text)} characters")
    
    # Step 2: Parse into script
    print("\n[2/5] Parsing novel into script...")
    script = parse_novel_simple(novel_text, title)
    script_dict = script_to_dict(script)
    
    print(f"      Characters found: {len(script.characters)}")
    for char in script.characters:
        print(f"        - {char.name}")
    print(f"      Scenes: {len(script.scenes)}")
    
    # Save script JSON
    script_path = Path(output_dir) / f"{title}_script.json"
    script_path.parent.mkdir(parents=True, exist_ok=True)
    save_script(script_dict, str(script_path))
    
    # Step 3: Initialize Minecraft controller
    print("\n[3/5] Initializing Minecraft controller...")
    mc = MinecraftController(mock=mock)
    mc.set_scene_origin(0, 64, 0)
    print(f"      Mode: {'MOCK' if mock else 'LIVE'}")
    
    # Step 4: Initialize video recorder
    print("\n[4/5] Initializing video recorder...")
    recorder = VideoRecorder(output_dir=output_dir)
    tts = TTSGenerator(output_dir=output_dir)
    subs = SubtitleGenerator(output_dir=output_dir)
    
    # Step 5: Execute scenes
    print("\n[5/5] Rendering scenes...")
    print("-" * 60)
    
    for scene in script.scenes:
        scene_data = {
            'id': scene.id,
            'location': scene.location,
            'time_of_day': scene.time_of_day,
            'characters_present': scene.characters_present,
            'mood': scene.mood,
            'description': scene.description,
            'actions': [{'type': a.type, 'character': a.character, 
                        'content': a.content, 'location': a.location} 
                       for a in scene.actions]
        }
        
        # Start recording
        scene_name = f"{title}_scene_{scene.id:02d}"
        recorder.start_recording(scene_name)
        
        # Execute scene in Minecraft
        mc.execute_scene(scene_data)
        
        # Capture frames
        for _ in range(90):  # ~3 seconds per scene
            recorder.capture_frame()
        
        # Stop recording
        recorder.stop_recording()
        video_path = recorder.compile_video()
        
        # Generate subtitles
        subs.generate_srt(scene_data['actions'], scene_name)
        
        # Generate TTS for dialogue
        for i, action in enumerate(scene.actions):
            if action.type == 'dialogue':
                tts.generate(action.content, action.character or "Narrator", 
                           f"{scene_name}_line_{i:02d}")
        
        print(f"      Scene {scene.id + 1} complete: {video_path}")
    
    print("-" * 60)
    print(f"\n✓ Pipeline complete!")
    print(f"  Output directory: {Path(output_dir).absolute()}")
    print(f"  Files generated:")
    print(f"    - Script JSON: {script_path}")
    print(f"    - Scene videos: {len(script.scenes)}")
    print(f"    - Subtitle files: {len(script.scenes)}")
    print(f"\nTo view results, check the output directory.")
    print(f"\nNext steps:")
    print(f"  1. Review the script JSON")
    print(f"  2. Combine scene videos with: ffmpeg -f concat -i scenes.txt -c copy final.mp4")
    print(f"  3. Add audio: ffmpeg -i final.mp4 -i audio.mp3 -c:v copy -c:a aac output.mp4")


def main():
    parser = argparse.ArgumentParser(description='Convert novels to Minecraft videos')
    parser.add_argument('novel', help='Path to novel text file')
    parser.add_argument('-o', '--output', default='output', help='Output directory')
    parser.add_argument('--mock', action='store_true', default=True, 
                       help='Run in mock mode (no Minecraft required)')
    parser.add_argument('--live', action='store_true', 
                       help='Connect to real Minecraft (requires mcpi)')
    
    args = parser.parse_args()
    
    # --live overrides --mock
    mock_mode = not args.live if args.live else args.mock
    
    try:
        run_pipeline(args.novel, args.output, mock=mock_mode)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
