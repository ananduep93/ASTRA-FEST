import bpy

o = bpy.data.objects.get("Central_Avenue_And_Bridges")
if o:
    print(f"Central_Avenue_And_Bridges verts={len(o.data.vertices)} polys={len(o.data.polygons)}")
    # Find bounding box
    xs = [v.co.x for v in o.data.vertices]
    ys = [v.co.y for v in o.data.vertices]
    zs = [v.co.z for v in o.data.vertices]
    print(f"X: {min(xs):.1f} to {max(xs):.1f}")
    print(f"Y: {min(ys):.1f} to {max(ys):.1f}")
    print(f"Z: {min(zs):.1f} to {max(zs):.1f}")
