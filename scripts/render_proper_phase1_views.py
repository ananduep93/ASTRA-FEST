import bpy
from mathutils import Vector
import math

print(">>> RENDERING PHASE 1 FOREST VIEWS WITH PROPER ELEVATION <<<")

scene = bpy.context.scene
terrain = bpy.data.objects.get("Concept_Continent_Mesh")
cam = bpy.data.objects.get("Render_Camera")
if not cam:
    cam_data = bpy.data.cameras.new("Render_Camera")
    cam = bpy.data.objects.new("Render_Camera", cam_data)
    scene.collection.objects.link(cam)

cam.data.clip_end = 4000.0
cam.data.clip_start = 0.1
scene.camera = cam

# Set background sky
world = scene.world
if world and world.node_tree:
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.65, 0.82, 0.98, 1.0)
        bg.inputs['Strength'].default_value = 1.4

# Helper function to get ground height at (x, y)
def get_ground_z(x, y):
    s, loc, norm, _ = terrain.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
    return loc.z if s else 50.0

def point_cam(cam_obj, eye_xy, eye_height_above_ground, target_xy, target_height_above_ground, lens=32.0):
    eye_z = get_ground_z(eye_xy[0], eye_xy[1]) + eye_height_above_ground
    target_z = get_ground_z(target_xy[0], target_xy[1]) + target_height_above_ground
    
    cam_pos = Vector((eye_xy[0], eye_xy[1], eye_z))
    target_pos = Vector((target_xy[0], target_xy[1], target_z))
    
    cam_obj.location = cam_pos
    direction = target_pos - cam_pos
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()
    cam_obj.data.lens = lens

# 1. VIEW 1: Eye-level Forest Floor Close-up
# Standing at edge of grove looking at pine trunks, mossy boulders, and ferns
point_cam(cam, eye_xy=(-52.0, -280.0), eye_height_above_ground=1.8, target_xy=(-80.0, -265.0), target_height_above_ground=2.2, lens=28.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_floor_closeup.png"
print(f"Rendering View 1: Cam at {cam.location}...")
bpy.ops.render.render(write_still=True)

# 2. VIEW 2: Looking up through Canopy with Golden Sun
point_cam(cam, eye_xy=(-65.0, -290.0), eye_height_above_ground=2.5, target_xy=(-85.0, -270.0), target_height_above_ground=14.0, lens=24.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_canopy_sunbeams.png"
print(f"Rendering View 2: Cam at {cam.location}...")
bpy.ops.render.render(write_still=True)

# 3. VIEW 3: Context from Central Avenue looking into Forest Grove
point_cam(cam, eye_xy=(-5.0, -320.0), eye_height_above_ground=4.5, target_xy=(-70.0, -270.0), target_height_above_ground=6.0, lens=35.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_avenue_context.png"
print(f"Rendering View 3: Cam at {cam.location}...")
bpy.ops.render.render(write_still=True)

print(">>> ALL 3 PROPER PHASE 1 VIEWS RENDERED <<<")
