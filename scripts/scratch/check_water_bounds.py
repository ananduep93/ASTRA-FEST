import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")

# Get river centerline / polygon outline
bm_river = bmesh.new()
bm_river.from_mesh(river.data)

river_faces_water = [f for f in bm_river.faces if f.material_index == 0] # water surface faces
river_faces_fall = [f for f in bm_river.faces if f.material_index == 1] # waterfalls

print(f"Total river faces: {len(bm_river.faces)} (water surface: {len(river_faces_water)}, waterfall: {len(river_faces_fall)})")

# Check bounding box of water surface
water_verts = set()
for f in river_faces_water:
    for v in f.verts:
        water_verts.add(v)

wv_coords = [river.matrix_world @ v.co for v in water_verts]
print(f"Water surface verts: {len(wv_coords)}")
print(f"X range: {min(v.x for v in wv_coords):.1f} to {max(v.x for v in wv_coords):.1f}")
print(f"Y range: {min(v.y for v in wv_coords):.1f} to {max(v.y for v in wv_coords):.1f}")
print(f"Z range: {min(v.z for v in wv_coords):.1f} to {max(v.z for v in wv_coords):.1f}")

bm_river.free()
