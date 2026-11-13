import bpy
from mathutils import Vector

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")

studio = bpy.data.objects.get("Arch_Art_Culture_Studio")
dance = bpy.data.objects.get("Arch_Dance_Arena")

for b in [studio, dance]:
    print(f"Building {b.name}: loc={b.location}, dim={b.dimensions}")
    # Raycast down on terrain at building center
    ray_t = terrain.ray_cast(Vector((b.location.x, b.location.y, 100.0)), Vector((0, 0, -1)))
    print(f"  Terrain under building: success={ray_t[0]}, z={ray_t[1].z if ray_t[0] else 'none'}")
    # Raycast down on river
    ray_r = river.ray_cast(Vector((b.location.x, b.location.y, 100.0)), Vector((0, 0, -1)))
    print(f"  River directly under building: success={ray_r[0]}, z={ray_r[1].z if ray_r[0] else 'none'}")

# Check river vertices near studio and dance arena
r_near_studio = [v for v in river.data.vertices if abs(v.co.x - studio.location.x) < 40 and abs(v.co.y - studio.location.y) < 40]
print(f"River verts near studio (within 40m): {len(r_near_studio)}")
if r_near_studio:
    print(f"  Z range: min={min(v.co.z for v in r_near_studio):.2f}, max={max(v.co.z for v in r_near_studio):.2f}")

r_near_dance = [v for v in river.data.vertices if abs(v.co.x - dance.location.x) < 40 and abs(v.co.y - dance.location.y) < 40]
print(f"River verts near dance (within 40m): {len(r_near_dance)}")
if r_near_dance:
    print(f"  Z range: min={min(v.co.z for v in r_near_dance):.2f}, max={max(v.co.z for v in r_near_dance):.2f}")
