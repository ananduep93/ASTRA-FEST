import bpy
from mathutils import Vector

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
for pt in [(-55.0, -295.0), (-80.0, -270.0), (-38.0, -325.0), (0.0, -330.0)]:
    s, loc, norm, _ = terrain.ray_cast(Vector((pt[0], pt[1], 200.0)), Vector((0, 0, -1)))
    print(f"Point ({pt[0]}, {pt[1]}): Terrain Z = {loc.z if s else 'No hit'}")

# Also check locations of Scots Pines in col_p1
col_p1 = bpy.data.collections.get("Phase1_Photorealistic_Forest_Test")
if col_p1:
    print(f"Objects in col_p1 ({len(col_p1.objects)}):")
    for o in list(col_p1.objects)[:5]:
        print(f"  {o.name}: loc={o.location}")
