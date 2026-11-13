import bpy
from mathutils import Vector, Euler
import math

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100

# Color management
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Punchy'
except Exception:
    pass

cam = bpy.data.objects.get("Render_Camera")
if not cam:
    cam_data = bpy.data.cameras.new("Render_Camera")
    cam = bpy.data.objects.new("Render_Camera", cam_data)
    scene.collection.objects.link(cam)

cam.data.clip_end = 4000.0
scene.camera = cam

# Set beautiful sky world background
world = scene.world
if not world:
    world = bpy.data.worlds.new("Genshin_World")
    scene.world = world
world.use_nodes = True
nodes = world.node_tree.nodes
bg = nodes.get("Background")
if bg:
    bg.inputs['Color'].default_value = (0.52, 0.78, 0.98, 1.0) # Radiant anime sky blue
    bg.inputs['Strength'].default_value = 1.3

def point_camera_at(cam_obj, target_pos):
    direction = target_pos - cam_obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()

# VIEW 1: Genshin First-Person / Ground-Level Meadow View (matching uploaded screenshot!)
# Positioned at entrance of meadow (x=-15, y=-440, z=33), looking north along path with grass and pink flowers
cam.location = Vector((-15.0, -440.0, 33.5))
point_camera_at(cam, Vector((0.0, -100.0, 75.0)))
cam.data.lens = 28.0 # Wide angle like Genshin 3rd-person camera
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/genshin_style_meadow_path.png"
print("Rendering View 1: Genshin Meadow & Flowers...")
bpy.ops.render.render(write_still=True)

# VIEW 2: Riverbed & Waterfront Verification (showing carved channel and safe elevated buildings)
cam.location = Vector((-110.0, -290.0, 68.0))
point_camera_at(cam, Vector((-150.0, -220.0, 56.0)))
cam.data.lens = 35.0
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/genshin_style_river_waterfront.png"
print("Rendering View 2: Riverbed & Waterfront...")
bpy.ops.render.render(write_still=True)

# VIEW 3: Master World Overview
cam.location = Vector((0.0, -980.0, 480.0))
point_camera_at(cam, Vector((0.0, 50.0, 80.0)))
cam.data.lens = 42.0
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/genshin_style_world_overview.png"
print("Rendering View 3: World Overview...")
bpy.ops.render.render(write_still=True)

print(">>> ALL 3 GENSHIN VIEWS RENDERED SUCCESSFULLY <<<")
