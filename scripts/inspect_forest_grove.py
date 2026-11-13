import bpy
import bmesh
from mathutils import Vector

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
print("Terrain dimensions:", terrain.dimensions if terrain else "None")

# Check batched foliage objects
batches = [o for o in bpy.data.objects if o.name.startswith("Batch_")]
print("Foliage Batches:")
for b in batches:
    print(f"  {b.name}: {len(b.data.vertices)} verts, {len(b.data.polygons)} polys")

# Check cameras
cameras = [o for o in bpy.data.objects if o.type == 'CAMERA']
for c in cameras:
    print(f"Camera {c.name}: loc={c.location}, rot={c.rotation_euler}")

# Check landmarks near forest
archs = [o for o in bpy.data.objects if o.name.startswith("Arch_")]
for a in archs:
    print(f"Arch {a.name}: loc={a.location}")
