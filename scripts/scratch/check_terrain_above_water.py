import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")

bm_r = bmesh.new()
bm_r.from_mesh(river.data)
r_water_faces = [f for f in bm_r.faces if f.material_index == 0]

# Check raycast on terrain
buried_count = 0
total_checked = 0
for f in r_water_faces[::3]:
    center = f.calc_center_median()
    total_checked += 1
    # Raycast down from above terrain
    origin = Vector((center.x, center.y, 250.0))
    direction = Vector((0, 0, -1))
    success, hit_loc, normal, face_idx = terrain.ray_cast(origin, direction)
    if success:
        z_diff = hit_loc.z - center.z
        if z_diff > 0.3:
            buried_count += 1
            print(f"Face at ({center.x:.1f}, {center.y:.1f}): Water Z={center.z:.1f}, Terrain Z={hit_loc.z:.1f} -> BURIED by {z_diff:.2f}m")
        elif z_diff < -1.0:
            print(f"Face at ({center.x:.1f}, {center.y:.1f}): Water Z={center.z:.1f}, Terrain Z={hit_loc.z:.1f} -> Water is {abs(z_diff):.2f}m ABOVE terrain!")

print(f"\nSummary: {buried_count}/{total_checked} sampled water points are BURIED under terrain soil!")

bm_r.free()
