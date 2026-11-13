import bpy
import bmesh
from mathutils import Vector

river = bpy.data.objects.get("River_And_Waterfalls")
bm = bmesh.new()
bm.from_mesh(river.data)

water_faces = [f for f in bm.faces if f.material_index == 0]
print(f"Water surface faces: {len(water_faces)}")

for i, f in enumerate(water_faces[::10]):
    verts = [v.co for v in f.verts]
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    print(f"Face {i*10}: center=({sum(xs)/len(xs):.1f}, {sum(ys)/len(ys):.1f}, {sum(zs)/len(zs):.1f}), x_span={max(xs)-min(xs):.1f}, y_span={max(ys)-min(ys):.1f}")

bm.free()
