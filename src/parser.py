"""
Novel Parser - Extracts structured data from raw novel text.
Uses LLM-based parsing for scene/character/action extraction.
"""
import re
from dataclasses import dataclass
from typing import List, Optional
import json

@dataclass
class Character:
    name: str
    description: str = ""
    traits: List[str] = None
    
    def __post_init__(self):
        if self.traits is None:
            self.traits = []

@dataclass
class Action:
    type: str  # 'dialogue', 'movement', 'interaction', 'emotion'
    character: Optional[str]
    content: str
    location: Optional[str] = None
    
@dataclass
class Scene:
    id: int
    location: str
    time_of_day: str
    characters_present: List[str]
    actions: List[Action]
    mood: str = "neutral"
    description: str = ""

@dataclass
class Script:
    title: str
    characters: List[Character]
    scenes: List[Scene]

def parse_novel_simple(text: str, title: str = "Untitled") -> Script:
    """
    Simple rule-based parser for MVP.
    In production, this would use an LLM API for better extraction.
    """
    # Extract potential character names (capitalized words that appear multiple times)
    words = re.findall(r'\b[A-Z][a-z]+\b', text)
    from collections import Counter
    name_candidates = [word for word, count in Counter(words).items() 
                      if count >= 2 and word not in {'The', 'He', 'She', 'They', 'It', 'This', 'That'}]
    
    characters = [Character(name=name, description=f"Character from the story") 
                  for name in name_candidates[:5]]  # Limit to top 5
    
    # Split into scenes based on paragraphs (simple approach)
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    scenes = []
    
    for i, para in enumerate(paragraphs[:10]):  # First 10 paragraphs as scenes
        # Detect dialogue
        dialogue_pattern = r'["""]([^"""]+)["""]'
        dialogues = re.findall(dialogue_pattern, para)
        
        actions = []
        for diag in dialogues[:3]:  # Limit dialogue per scene
            # Guess speaker based on context (simplified)
            speaker = characters[0].name if characters else "Narrator"
            actions.append(Action(
                type='dialogue',
                character=speaker,
                content=diag,
                location=f"scene_{i}"
            ))
        
        if not actions:
            actions.append(Action(
                type='narration',
                character=None,
                content=para[:100],
                location=f"scene_{i}"
            ))
        
        scenes.append(Scene(
            id=i,
            location=f"Location {i}",
            time_of_day="day",
            characters_present=[c.name for c in characters[:2]],
            actions=actions,
            mood="neutral",
            description=para[:200]
        ))
    
    return Script(title=title, characters=characters, scenes=scenes)

def script_to_dict(script: Script) -> dict:
    """Convert script to dictionary for JSON serialization."""
    return {
        "title": script.title,
        "characters": [{"name": c.name, "description": c.description, "traits": c.traits} 
                      for c in script.characters],
        "scenes": [{
            "id": s.id,
            "location": s.location,
            "time_of_day": s.time_of_day,
            "characters_present": s.characters_present,
            "mood": s.mood,
            "description": s.description,
            "actions": [{"type": a.type, "character": a.character, 
                        "content": a.content, "location": a.location}
                       for a in s.actions]
        } for s in script.scenes]
    }

if __name__ == "__main__":
    # Test with sample text
    sample = """
    Alice walked into the forest. She looked around nervously.
    "Hello?" she called out. "Is anyone there?"
    
    Suddenly, a rabbit appeared. "You're late!" it said.
    "Late for what?" Alice asked, confused.
    
    The rabbit hopped away without answering. Alice followed it down a hole.
    """
    
    script = parse_novel_simple(sample, "Alice's Adventure")
    print(json.dumps(script_to_dict(script), indent=2))
