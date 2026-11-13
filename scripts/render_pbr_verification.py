import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_floating_world.blend")

scene = bpy.context.scene
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

cam_col = bpy.data.collections.get("Camera_Markers")
if not cam_col:
    cam_col = bpy.data.collections.new("Camera_Markers")
    scene.collection.children.link(cam_col)

def render_view(name, pos, target, out_path, lens=38.0):
    existing = bpy.data.objects.get(name)
    if existing:
        bpy.data.objects.remove(existing, do_unlink=True)
    cdata = bpy.data.cameras.new(name)
    cdata.lens = lens
    cdata.clip_end = 4000.0
    cobj = bpy.data.objects.new(name, cdata)
    cam_col.objects.link(cobj)
    cobj.location = pos
    direction = target - pos
    cobj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cobj
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {out_path}")

# 1. PBR World Overview
render_view(
    "Cam_PBR_Overview",
    Vector((0.0, -1180.0, 720.0)),
    Vector((0.0, 40.0, 110.0)),
    r"c:\Users\admin\Documents\ASTRA FEST\public\models\pbr_world_overview.png",
    lens=24.0
)

# 2. PBR Avenue & Gateway Flythrough
render_view(
    "Cam_PBR_Avenue",
    Vector((0.0, -420.0, 75.0)),
    Vector((0.0, -60.0, 75.0)),
    r"c:\Users\admin\Documents\ASTRA FEST\public\models\pbr_avenue_gateway.png",
    lens=34.0
)

print("PBR Verification renders completed.")
