"""
Minecraft Controller - Interfaces with Minecraft via mcpi API.
Controls character placement, camera, and scene execution.
"""
import time
import math
from typing import Tuple, Optional
try:
    from mcpi.minecraft import Minecraft
    from mcpi import block
    MCPI_AVAILABLE = True
except ImportError:
    MCPI_AVAILABLE = False
    print("Warning: mcpi not installed. Running in mock mode.")

class MockMinecraft:
    """Mock Minecraft for testing without actual game connection."""
    def __init__(self):
        self.player_pos = (0, 64, 0)
        print("[Mock] Minecraft initialized")
    
    def postToChat(self, msg):
        print(f"[Chat] {msg}")
    
    def playerSetPos(self, x, y, z):
        self.player_pos = (x, y, z)
        print(f"[Mock] Player moved to ({x}, {y}, {z})")
    
    def setBlock(self, x, y, z, block_type, data=0):
        print(f"[Mock] Block placed at ({x}, {y}, {z}): {block_type}:{data}")
    
    def setBlocks(self, x1, y1, z1, x2, y2, z2, block_type):
        print(f"[Mock] Blocks placed from ({x1}, {y1}, {z1}) to ({x2}, {y2}, {z2})")
    
    def getHeight(self, x, z):
        return 64
    
    def cameraSetPos(self, x, y, z):
        print(f"[Mock] Camera set to ({x}, {y}, {z})")
    
    def cameraSetNormal(self, entity_id):
        print(f"[Mock] Camera set to normal mode for entity {entity_id}")
    
    def cameraSetFixed(self):
        print(f"[Mock] Camera set to fixed mode")
    
    def cameraSetFollow(self, entity_id):
        print(f"[Mock] Camera following entity {entity_id}")


class MinecraftController:
    """Controls Minecraft for video production."""
    
    # Block types for different scenes
    BLOCKS = {
        'grass': 2,
        'dirt': 3,
        'stone': 1,
        'wood': 17,
        'leaves': 18,
        'water': 8,
        'lava': 10,
        'sand': 12,
        'glass': 20,
        'wool_white': 35,
        'wool_red': 35,  # With data 14
        'wool_blue': 35,  # With data 11
        'torch': 50,
        'air': 0,
    }
    
    def __init__(self, mock=False):
        if mock or not MCPI_AVAILABLE:
            self.mc = MockMinecraft()
            self.mock = True
        else:
            self.mc = Minecraft.create()
            self.mock = False
        
        self.character_positions = {}
        self.scene_origin = (0, 64, 0)
        
    def set_scene_origin(self, x: int, y: int, z: int):
        """Set the base position for scene building."""
        self.scene_origin = (x, y, z)
        
    def clear_scene(self, size: int = 50):
        """Clear area for new scene."""
        x, y, z = self.scene_origin
        self.mc.setBlocks(x - size//2, y, z - size//2, 
                         x + size//2, y + 20, z + size//2, 0)
        if not self.mock:
            time.sleep(0.5)
    
    def build_ground(self, size: int = 30, ground_type: str = 'grass'):
        """Build ground/platform for scene."""
        x, y, z = self.scene_origin
        block_id = self.BLOCKS.get(ground_type, 2)
        self.mc.setBlocks(x - size//2, y - 1, z - size//2,
                         x + size//2, y - 1, z + size//2, block_id)
        if not self.mock:
            time.sleep(0.3)
    
    def build_simple_set(self, set_type: str = 'forest'):
        """Build a simple set piece based on scene type."""
        x, y, z = self.scene_origin
        
        if set_type == 'forest':
            # Build some trees
            for i in range(5):
                tx = x + (i - 2) * 8
                tz = z + 10
                # Trunk
                self.mc.setBlocks(tx, y, tz, tx, y + 4, tz, self.BLOCKS['wood'])
                # Leaves
                self.mc.setBlocks(tx - 2, y + 4, tz - 2, 
                                 tx + 2, y + 6, tz + 2, self.BLOCKS['leaves'])
        
        elif set_type == 'house':
            # Simple house
            self.mc.setBlocks(x - 5, y, z - 5, x + 5, y + 5, z + 5, self.BLOCKS['wood'])
            # Hollow inside
            self.mc.setBlocks(x - 4, y, z - 4, x + 4, y + 4, z + 4, self.BLOCKS['air'])
            # Door
            self.mc.setBlocks(x, y, z - 5, x, y + 2, z - 5, self.BLOCKS['air'])
        
        elif set_type == 'cave':
            # Cave entrance
            self.mc.setBlocks(x - 8, y, z - 8, x + 8, y + 6, z + 8, self.BLOCKS['stone'])
            # Hollow
            self.mc.setBlocks(x - 6, y, z - 6, x + 6, y + 5, z + 6, self.BLOCKS['air'])
            # Add torches
            self.mc.setBlock(x - 5, y + 2, z - 5, self.BLOCKS['torch'])
            self.mc.setBlock(x + 5, y + 2, z - 5, self.BLOCKS['torch'])
        
        if not self.mock:
            time.sleep(0.5)
    
    def place_character(self, name: str, x_offset: int = 0, z_offset: int = 0, 
                       color: str = 'white'):
        """Place a character marker in the world."""
        x, y, z = self.scene_origin
        pos = (x + x_offset, y, z + z_offset)
        self.character_positions[name] = pos
        
        # Use colored wool as character marker
        colors = {'white': 0, 'red': 14, 'blue': 11, 'green': 13, 'yellow': 4}
        color_data = colors.get(color, 0)
        
        # Build a simple humanoid shape
        if self.mock:
            self.mc.setBlock(pos[0], pos[1], pos[2], self.BLOCKS['wool_white'], color_data)
            self.mc.setBlock(pos[0], pos[1] + 1, pos[2], self.BLOCKS['wool_white'], color_data)
        else:
            # Real mcpi uses block objects with data
            from mcpi import block
            wool = block.Block(self.BLOCKS['wool_white'], color_data)
            self.mc.setBlock(pos[0], pos[1], pos[2], wool)
            self.mc.setBlock(pos[0], pos[1] + 1, pos[2], wool)
        
        self.mc.postToChat(f"{name} enters the scene")
        if not self.mock:
            time.sleep(0.3)
    
    def move_character(self, name: str, x_offset: int, z_offset: int):
        """Move character to new position."""
        if name not in self.character_positions:
            return
        
        old_pos = self.character_positions[name]
        x, y, z = self.scene_origin
        new_pos = (x + x_offset, y, z + z_offset)
        
        # Clear old position
        self.mc.setBlock(old_pos[0], old_pos[1], old_pos[2], self.BLOCKS['air'])
        self.mc.setBlock(old_pos[0], old_pos[1] + 1, old_pos[2], self.BLOCKS['air'])
        
        # Place at new position
        self.character_positions[name] = new_pos
        self.mc.setBlock(new_pos[0], new_pos[1], new_pos[2], self.BLOCKS['wool_white'])
        self.mc.setBlock(new_pos[0], new_pos[1] + 1, new_pos[2], self.BLOCKS['wool_white'])
        
        if not self.mock:
            time.sleep(0.3)
    
    def character_dialogue(self, name: str, text: str):
        """Display character dialogue."""
        # In real implementation, this would trigger TTS and subtitles
        self.mc.postToChat(f"{name}: \"{text}\"")
        if not self.mock:
            time.sleep(1.5)
    
    def set_camera(self, camera_type: str = 'wide', target: Optional[str] = None):
        """Set camera angle for scene."""
        x, y, z = self.scene_origin
        
        if camera_type == 'wide':
            # Wide shot from above and back
            cam_pos = (x, y + 15, z - 20)
            if not self.mock:
                self.mc.cameraSetFixed()
        elif camera_type == 'close':
            # Close-up at character eye level
            if target and target in self.character_positions:
                char_pos = self.character_positions[target]
                cam_pos = (char_pos[0] + 3, char_pos[1] + 2, char_pos[2] + 3)
            else:
                cam_pos = (x + 5, y + 2, z + 5)
        elif camera_type == 'over_shoulder':
            # Over-shoulder shot
            cam_pos = (x - 5, y + 3, z)
        else:
            cam_pos = (x, y + 10, z - 15)
        
        self.mc.playerSetPos(*cam_pos)
        if not self.mock:
            time.sleep(0.5)
    
    def fade_transition(self, duration: float = 2.0):
        """Simulate a fade transition (in mock mode just waits)."""
        self.mc.postToChat("*scene transition*")
        time.sleep(duration)
    
    def execute_scene(self, scene_data: dict):
        """Execute a full scene from script data."""
        self.mc.postToChat(f"=== Scene {scene_data['id'] + 1}: {scene_data['location']} ===")
        
        # Clear and build set
        self.clear_scene()
        set_type = 'forest' if 'forest' in scene_data['location'].lower() else 'house'
        self.build_ground(30, 'grass')
        self.build_simple_set(set_type)
        
        # Place characters
        colors = ['white', 'red', 'blue', 'green', 'yellow']
        for i, char_name in enumerate(scene_data['characters_present']):
            self.place_character(char_name, x_offset=(i - 1) * 5, color=colors[i % len(colors)])
        
        # Wide establishing shot
        self.set_camera('wide')
        time.sleep(1)
        
        # Execute actions
        for action in scene_data['actions']:
            if action['type'] == 'dialogue':
                self.set_camera('close', action['character'])
                self.character_dialogue(action['character'], action['content'])
            elif action['type'] == 'movement':
                if action['character']:
                    self.move_character(action['character'], 3, 0)
            else:
                self.mc.postToChat(f"[{action['type']}] {action['content']}")
                time.sleep(1)

if __name__ == "__main__":
    # Test
    mc = MinecraftController(mock=True)
    mc.set_scene_origin(0, 64, 0)
    mc.build_ground()
    mc.build_simple_set('forest')
    mc.place_character("Alice", 0, 0, 'red')
    mc.character_dialogue("Alice", "Hello, World!")
    mc.set_camera('close', 'Alice')
