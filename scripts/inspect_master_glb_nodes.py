import bpy

# Load astra_concept_master.blend
bpy.ops.wm.open_mainfile(filepath="public/models/astra_concept_master.blend")

# Print all camera markers
cam_markers = [o for o in bpy.data.objects if o.name.startswith("cam_")]
print("=== CAMERA MARKERS ===")
for c in cam_markers:
    print(f"{c.name}: loc={c.location}")

# Print all dest markers
dest_markers = [o for o in bpy.data.objects if o.name.startswith("Dest_")]
print("\n=== DESTINATION MARKERS ===")
for d in dest_markers:
    print(f"{d.name}: loc={d.location}")

# Print arch landmarks
archs = [o for o in bpy.data.objects if o.name.startswith("Arch_")]
print("\n=== ARCH LANDMARKS ===")
for a in archs:
    print(f"{a.name}: loc={a.location}")
