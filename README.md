# Novel to Video

Convert any novel or story into a video using Minecraft as the rendering engine.

## Overview

This tool parses novel text, extracts scenes and characters, then uses Minecraft to render the story as a video. Instead of expensive AI video generation, it leverages a game engine's physics, lighting, and camera systems for free.

## Pipeline

```
Novel Text → Parser → Script JSON → Minecraft Controller → Video + Audio + Subtitles
```

1. **Parser**: Extracts characters, scenes, dialogue, and actions from text
2. **Minecraft Controller**: Builds sets, places characters, executes scenes
3. **Video Recorder**: Captures gameplay and compiles to video
4. **TTS Generator**: Creates voice audio for dialogue
5. **Subtitle Generator**: Creates SRT files for captions

## Installation

```bash
# Clone and enter directory
cd novel-to-video

# Install Python dependencies
pip install -r requirements.txt

# For actual Minecraft integration, install RaspberryJuice plugin
# Download from: https://github.com/zhuowei/RaspberryJuice
# Place in your Minecraft server's plugins folder
```

## Usage

### Mock Mode (No Minecraft Required)

Test the pipeline without Minecraft:

```bash
python pipeline.py examples/lost_key.txt --mock
```

### Live Mode (Requires Minecraft)

1. Start Minecraft with RaspberryJuice plugin
2. Enable programmatic control
3. Run:

```bash
python pipeline.py examples/lost_key.txt --live
```

## Project Structure

```
novel-to-video/
├── pipeline.py              # Main entry point
├── src/
│   ├── parser.py            # Novel text parser
│   ├── minecraft_controller.py  # Minecraft API wrapper
│   └── video_recorder.py    # Video/audio/subtitle generation
├── examples/
│   └── lost_key.txt         # Sample short story
├── output/                  # Generated videos
└── requirements.txt
```

## How It Works

### Scene Building

The Minecraft controller builds environments based on scene descriptions:
- **Forest**: Trees, grass, natural lighting
- **House**: Wood structures, interiors
- **Cave**: Stone walls, torches for lighting

### Character Representation

Characters are represented as colored wool blocks in a humanoid shape:
- White, Red, Blue, Green, Yellow options
- 2-block tall for visibility
- Can move, turn, and "speak" (via chat)

### Camera Work

Automatic camera placement for different shot types:
- **Wide**: Establishing shot from above
- **Close**: Character-focused dialogue shots
- **Over-shoulder**: Conversation shots

## Extending

### Better Parser

The current parser uses simple rules. For production use, integrate an LLM:

```python
import openai

def parse_with_llm(text):
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": f"Parse this into scenes: {text}"}]
    )
    return response.choices[0].message.content
```

### Custom Assets

Build custom Minecraft mods or resource packs for:
- Character models with animations
- Custom block types for specific settings
- Particle effects for magic/weather

### Better TTS

Replace the mock TTS with:
- ElevenLabs for high-quality voices
- Coqui TTS (open source)
- Character-specific voice profiles

## Roadmap

- [ ] LLM-based scene extraction
- [ ] Character emotion detection
- [ ] Automatic camera movement paths
- [ ] Weather and time-of-day transitions
- [ ] Character animations (walking, gesturing)
- [ ] Multi-character dialogue scenes
- [ ] Integration with Unreal/Godot as alternative engines

## License

MIT
