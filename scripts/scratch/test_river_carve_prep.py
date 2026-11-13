import bpy
import bmesh
from mathutils import Vector
import math

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")

print("Checking terrain bounds:")
t_bm = bmesh.new()
t_bm.from_mesh(terrain.data)
print(f"Terrain verts: {len(t_bm.verts)}, faces: {len(t_bm.faces)}")

# Check river path points
r_bm = bmesh.new()
r_bm.from_mesh(river.data)
r_water_faces = [f for f in r_bm.faces if f.material_index == 0]

centers = [f.calc_center_median() for f in r_water_faces]
print(f"Water face centers count: {len(centers)}")

# Let's inspect river centerline by sampling
print("Sample water centers:")
for c in centers[::10]:
    print(f"  ({c.x:.1f}, {c.y:.1f}, {c.z:.1f})")

t_bm.free()
r_bm.free()
