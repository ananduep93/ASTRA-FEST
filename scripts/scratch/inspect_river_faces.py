import bpy
import bmesh

river = bpy.data.objects.get("River_And_Waterfalls")
bm = bmesh.new()
bm.from_mesh(river.data)

print(f"River stats: {len(bm.verts)} verts, {len(bm.edges)} edges, {len(bm.faces)} faces")

for i, f in enumerate(bm.faces):
    centers = f.calc_center_median()
    print(f"Face {i}: center=({centers.x:.1f}, {centers.y:.1f}, {centers.z:.1f}), normal=({f.normal.x:.2f}, {f.normal.y:.2f}, {f.normal.z:.2f}), mat_idx={f.material_index}")

bm.free()
