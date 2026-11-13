import bpy

cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
print("Cameras in scene:", [c.name for c in cams])

for c in cams:
    print(f"Cam {c.name}: loc={c.location}, rot={c.rotation_euler}")

# Check materials
print("Materials in file:")
for m in bpy.data.materials:
    print(f"  {m.name}: use_nodes={m.use_nodes}")
