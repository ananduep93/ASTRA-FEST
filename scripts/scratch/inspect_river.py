import bpy
import mathutils

river_objs = [o for o in bpy.data.objects if 'river' in o.name.lower() or 'water' in o.name.lower()]
print("River/Water objects found:", [o.name for o in river_objs])

for obj in river_objs:
    print(f"Object: {obj.name}, Location: {obj.location}, Dimensions: {obj.dimensions}")
    if obj.type == 'MESH':
        world_z = [(obj.matrix_world @ mathutils.Vector(corner))[2] for corner in obj.bound_box]
        print(f"  World Z range: min={min(world_z):.2f}, max={max(world_z):.2f}")
        print(f"  Materials: {[m.name for m in obj.data.materials if m]}")

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
if terrain:
    print("Terrain found. Location:", terrain.location, "Dimensions:", terrain.dimensions)
    t_world_z = [(terrain.matrix_world @ mathutils.Vector(corner))[2] for corner in terrain.bound_box]
    print(f"Terrain World Z bound: min={min(t_world_z):.2f}, max={max(t_world_z):.2f}")

# Check vertex count and overlaps
if river_objs and terrain:
    r_obj = river_objs[0]
    r_verts = [r_obj.matrix_world @ v.co for v in r_obj.data.vertices]
    print(f"River verts count: {len(r_verts)}")
    # sample some river verts
    for i in range(0, min(10, len(r_verts))):
        print(f"  River vert {i}: x={r_verts[i].x:.2f}, y={r_verts[i].y:.2f}, z={r_verts[i].z:.2f}")

EOF
