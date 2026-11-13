import bpy
import bmesh

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
bm = bmesh.new()
bm.from_mesh(terrain.data)

print(f"Terrain: {len(bm.verts)} verts")
xs = [v.co.x for v in bm.verts]
ys = [v.co.y for v in bm.verts]
zs = [v.co.z for v in bm.verts]
print(f"X: {min(xs):.1f} to {max(xs):.1f}")
print(f"Y: {min(ys):.1f} to {max(ys):.1f}")
print(f"Z: {min(zs):.1f} to {max(zs):.1f}")

# Check top surface vertices (Z > 0)
top_verts = [v for v in bm.verts if v.co.z > 0]
print(f"Top surface verts (z > 0): {len(top_verts)}")

bm.free()
