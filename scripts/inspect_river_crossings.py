import bpy, mathutils

river = bpy.data.objects.get("River_And_Waterfalls")
terrain = bpy.data.objects.get("Concept_Continent_Mesh")
road = bpy.data.objects.get("Central_Avenue_And_Bridges")

# Blender coordinates:
# River: in Blender (X, Y, Z). Three.js coords are (X, Z, -Y)
# Let's inspect where the river crosses the 3 main axes:
# 1. South Causeway to Grand Plaza: along X=0, between Y=-250 and Y=-60 in Blender (Z=60 to Z=250 in Three.js)
# 2. South-West branch to Art Studio: along Y=-250 in Blender (Z=250 in Three.js), X from 0 to -150
# 3. South-East branch to Dance Arena: along Y=-250 in Blender (Z=250 in Three.js), X from 0 to 150

print("=== CHECKING RIVER CROSSINGS ===")
# 1. Central Crossing
river_verts_three = [(v.co.x, v.co.z, -v.co.y) for v in river.data.vertices]

# Find river vertices near X=0
near_center = [v for v in river_verts_three if abs(v[0]) < 40 and 60 <= v[2] <= 180]
print(f"Center river basin (Z 60 to 180): {len(near_center)} verts")
if near_center:
    print(f"  Water Y height: min={min(v[1] for v in near_center):.1f}, max={max(v[1] for v in near_center):.1f}")
    print(f"  Z span: min={min(v[2] for v in near_center):.1f}, max={max(v[2] for v in near_center):.1f}")

# 2. West River Branch (around Z=250, X < 0)
west_river = [v for v in river_verts_three if v[0] < -20 and 200 <= v[2] <= 300]
print(f"\nWest river branch: {len(west_river)} verts")
if west_river:
    print(f"  Water Y height: min={min(v[1] for v in west_river):.1f}, max={max(v[1] for v in west_river):.1f}")
    print(f"  X span: min={min(v[0] for v in west_river):.1f}, max={max(v[0] for v in west_river):.1f}")

# 3. East River Branch (around Z=250, X > 0)
east_river = [v for v in river_verts_three if v[0] > 20 and 200 <= v[2] <= 300]
print(f"\nEast river branch: {len(east_river)} verts")
if east_river:
    print(f"  Water Y height: min={min(v[1] for v in east_river):.1f}, max={max(v[1] for v in east_river):.1f}")
    print(f"  X span: min={min(v[0] for v in east_river):.1f}, max={max(v[0] for v in east_river):.1f}")
