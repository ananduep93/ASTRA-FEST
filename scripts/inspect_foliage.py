import bpy
import math

print("=== CHECK FOLIAGE OBJECTS ===")
for o in bpy.data.objects:
    if "foliage" in o.name.lower() or "tree" in o.name.lower() or "rock" in o.name.lower():
        verts = len(o.data.vertices) if hasattr(o, "data") and hasattr(o.data, "vertices") else 0
        print(f"OBJ: {o.name} | type: {o.type} | verts: {verts}")
