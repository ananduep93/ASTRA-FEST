import bpy, mathutils

print("=== 1. ALL ARCH & DEST OBJECTS IN BLENDER ===")
arch_objs = [o for o in bpy.data.objects if o.name.startswith("Arch_") or o.name.startswith("Dest_")]
for o in sorted(arch_objs, key=lambda x: x.name):
    loc = o.location
    three_pos = (loc.x, loc.z, -loc.y)
    bbox = [o.matrix_world @ v.co for v in o.data.vertices] if o.type == 'MESH' and o.data.vertices else [loc]
    min_z = min(v.z for v in bbox)
    max_z = max(v.z for v in bbox)
    print(f"{o.name:32} | Three.js Pos: ({three_pos[0]:6.1f}, {three_pos[1]:6.1f}, {three_pos[2]:6.1f}) | Height(Y): [{min_z:5.1f}, {max_z:5.1f}]")

print("\n=== 2. ROAD & PATHWAY OBJECTS ===")
road_objs = [o for o in bpy.data.objects if any(k in o.name.lower() for k in ["road", "avenue", "path", "bridge", "causeway", "walk", "trail"])]
for o in road_objs:
    v_count = len(o.data.vertices) if o.type == "MESH" else 0
    print(f"{o.name:32} | type={o.type} | verts={v_count}")

print("\n=== 3. TERRAIN OBJECTS ===")
terrain_objs = [o for o in bpy.data.objects if any(k in o.name.lower() for k in ["terrain", "continent", "island", "ground", "mountain", "hill"])]
for o in terrain_objs:
    v_count = len(o.data.vertices) if o.type == "MESH" else 0
    print(f"{o.name:32} | type={o.type} | verts={v_count}")
