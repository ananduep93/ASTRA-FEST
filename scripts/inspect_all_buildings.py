import bpy

print("=== ALL ARCH & BUILDING OBJECTS IN BLENDER ===")
for o in bpy.data.objects:
    if o.name.startswith("Arch_") or "bridge" in o.name.lower() or "gate" in o.name.lower():
        verts = len(o.data.vertices) if hasattr(o, "data") and hasattr(o.data, "vertices") else 0
        polys = len(o.data.polygons) if hasattr(o, "data") and hasattr(o.data, "polygons") else 0
        mats = [m.name for m in o.data.materials if m] if hasattr(o, "data") and hasattr(o.data, "materials") else []
        print(f"{o.name} | loc=({o.location.x:.1f}, {o.location.y:.1f}, {o.location.z:.1f}) | verts={verts} | polys={polys} | mats={mats}")
