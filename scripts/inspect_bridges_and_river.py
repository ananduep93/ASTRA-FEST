import bpy, mathutils

road = bpy.data.objects.get("Central_Avenue_And_Bridges")
river = bpy.data.objects.get("River_And_Waterfalls")

# Find polygons in road that cross river X/Z ranges
# River is between Z = -15 and Z = 497, X in [-300, 300]
print("=== ROAD VERTICES OVER RIVER ===")
r_verts = [river.matrix_world @ v.co for v in river.data.vertices]

# River branches:
# River in this model flows from Grand Plaza / Central Mountains southwards and branches East and West!
# Let's inspect where river faces are
for p in river.data.polygons:
    pts = [(river.data.vertices[v].co.x, river.data.vertices[v].co.z, -river.data.vertices[v].co.y) for v in p.vertices]
    avg_x = sum(pt[0] for pt in pts) / len(pts)
    avg_y = sum(pt[1] for pt in pts) / len(pts)
    avg_z = sum(pt[2] for pt in pts) / len(pts)
    print(f"River face center: ({avg_x:6.1f}, {avg_y:5.1f}, {avg_z:6.1f})")

print("\n=== CHECKING EXISTING BRIDGES ===")
# Bridge meshes: check if any meshes have 'bridge' in their name or if road has bridge geometry
bridges = [o for o in bpy.data.objects if "bridge" in o.name.lower()]
for b in bridges:
    print(f"Bridge object: {b.name}, type={b.type}, verts={len(b.data.vertices) if b.type == 'MESH' else 0}")
