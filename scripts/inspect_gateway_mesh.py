import bpy

obj = bpy.data.objects.get("Arch_Main_Entrance_Gateway")
if obj:
    print(f"Object: {obj.name}")
    print(f"Location: {obj.location}")
    print(f"Materials: {[m.name for m in obj.data.materials]}")
    mat_counts = {}
    for p in obj.data.polygons:
        mat_idx = p.material_index
        mat_counts[mat_idx] = mat_counts.get(mat_idx, 0) + 1
    for idx, count in mat_counts.items():
        mat_name = obj.data.materials[idx].name if idx < len(obj.data.materials) else "none"
        print(f"  Slot {idx} ({mat_name}): {count} polys")
