import bpy
import bmesh
from mathutils import Vector

river = bpy.data.objects.get("River_And_Waterfalls")
bm = bmesh.new()
bm.from_mesh(river.data)

water_faces = [f for f in bm.faces if f.material_index == 0]
centers = [f.calc_center_median() for f in water_faces]

print(f"Total water surface faces: {len(water_faces)}")
# Sort by Y descending (North to South)
centers_sorted = sorted(centers, key=lambda c: c.y, reverse=True)
print("Top 5 northmost water face centers:")
for c in centers_sorted[:5]:
    print(f"  ({c.x:.1f}, {c.y:.1f}, {c.z:.1f})")

print("Bottom 5 southmost water face centers (before falls):")
for c in centers_sorted[-10:]:
    print(f"  ({c.x:.1f}, {c.y:.1f}, {c.z:.1f})")

# Let's inspect the river path branches
west_branch = [c for c in centers if c.x < -40 and c.y < -130]
east_branch = [c for c in centers if c.x > 40 and c.y < -130]
lake_loop = [c for c in centers if c.y >= -130]

print(f"Lake loop points: {len(lake_loop)}")
print(f"West branch points: {len(west_branch)}")
print(f"East branch points: {len(east_branch)}")

bm.free()
