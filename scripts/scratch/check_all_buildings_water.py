import bpy
from mathutils import Vector

buildings = [o for o in bpy.data.objects if o.name.startswith("Arch_")]
river = bpy.data.objects.get("River_And_Waterfalls")
terrain = bpy.data.objects.get("Concept_Continent_Mesh")

print("Checking all Arch_ objects vs river:")
for b in buildings:
    # Check corners of bounding box in world coordinates
    world_corners = [b.matrix_world @ Vector(c) for c in b.bound_box]
    min_x = min(c.x for c in world_corners)
    max_x = max(c.x for c in world_corners)
    min_y = min(c.y for c in world_corners)
    max_y = max(c.y for c in world_corners)
    min_z = min(c.z for c in world_corners)
    max_z = max(c.z for c in world_corners)

    # Find river vertices within bounding box XY + 10m
    river_near = [v for v in river.data.vertices if min_x - 10 <= v.co.x <= max_x + 10 and min_y - 10 <= v.co.y <= max_y + 10]
    if river_near:
        river_max_z = max(v.co.z for v in river_near)
        river_min_z = min(v.co.z for v in river_near)
        diff = river_max_z - min_z
        print(f"Building {b.name}: base_z={min_z:.2f}, river nearby ({len(river_near)} verts) z_range=[{river_min_z:.2f}, {river_max_z:.2f}], diff(river - base)={diff:.2f}m")
        if diff > -0.5:
            print(f"  >>> WARNING: {b.name} is touching or submerged in water by {diff:.2f}m!")
    else:
        print(f"Building {b.name}: base_z={min_z:.2f}, no river within 10m")
