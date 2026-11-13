import bpy
import bmesh
from mathutils import Vector

# Inspect vertices of old foliage batches within test grove: X: -140 to -35, Y: -340 to -220
batches = ["Batch_Foliage_Alpine_Pine", "Batch_Foliage_Cloud_Oak", "Batch_Foliage_Golden_Birch", "Batch_Foliage_Sakura_Blossom"]
for b_name in batches:
    obj = bpy.data.objects.get(b_name)
    if obj:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        verts_in_zone = [v for v in bm.verts if -140 <= v.co.x <= -35 and -340 <= v.co.y <= -220]
        print(f"Old batch {b_name}: {len(verts_in_zone)} verts inside Phase 1 test zone")
        bm.free()
