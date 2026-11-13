import bpy

for o in bpy.data.collections.get("Batched_Mobile_Assets").objects:
    print(f"Batch {o.name}: {len(o.data.vertices)} verts, {len(o.data.polygons)} polys, materials={[m.name for m in o.data.materials if m]}")
