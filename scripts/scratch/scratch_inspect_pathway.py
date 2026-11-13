import bpy

print("--- ROADS, BRIDGES & PATHWAYS IN SCENE ---")
for obj in bpy.data.objects:
    if any(k in obj.name.lower() for k in ["road", "path", "avenue", "bridge", "walk"]):
        print(f"Object: {obj.name:30s} | Type: {obj.type} | Verts: {len(obj.data.vertices) if obj.data else 0} | Loc: {obj.location[:]}")

road_obj = bpy.data.objects.get("Central_Avenue_And_Bridges")
if road_obj:
    print(f"\nCentral_Avenue_And_Bridges details:")
    print(f"  Location: {road_obj.location[:]}")
    print(f"  Dimensions: {road_obj.dimensions[:]}")
    # Bounding box
    bbox = [road_obj.matrix_world @ bpy.mathutils.Vector(corner) for corner in road_obj.bound_box]
    min_x = min(v.x for v in bbox)
    max_x = max(v.x for v in bbox)
    min_y = min(v.y for v in bbox)
    max_y = max(v.y for v in bbox)
    min_z = min(v.z for v in bbox)
    max_z = max(v.z for v in bbox)
    print(f"  World Bounds X: [{min_x:.1f}, {max_x:.1f}], Y: [{min_y:.1f}, {max_y:.1f}], Z: [{min_z:.1f}, {max_z:.1f}]")
