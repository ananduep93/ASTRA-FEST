import bpy, mathutils

road = bpy.data.objects.get("Central_Avenue_And_Bridges")
river = bpy.data.objects.get("River_And_Waterfalls")
terrain = bpy.data.objects.get("Concept_Continent_Mesh")

print("=== OBJECTS IN SCENE ===")
print("Road:", road.name if road else "None")
print("River:", river.name if river else "None")
print("Terrain:", terrain.name if terrain else "None")

# Inspect all buildings/programs and their distance to road vertices
dests = [o for o in bpy.data.objects if o.name.startswith("Arch_") or o.name.startswith("Dest_")]
print(f"\nTotal venues/dests to connect: {len(dests)}")

road_verts = [road.matrix_world @ v.co for v in road.data.vertices] if road else []
# Convert to Three.js coords (X, Z, -Y)
road_pts = [(v.x, v.z, -v.y) for v in road_verts]

# Find all disconnected or gap areas in the road
# Check bridges over river
if river:
    river_verts = [river.matrix_world @ v.co for v in river.data.vertices]
    r_pts = [(v.x, v.z, -v.y) for v in river_verts]
    print(f"River vertices: {len(river_verts)}")
    print(f"River X: [{min(p[0] for p in r_pts):.1f}, {max(p[0] for p in r_pts):.1f}], Y: [{min(p[1] for p in r_pts):.1f}, {max(p[1] for p in r_pts):.1f}], Z: [{min(p[2] for p in r_pts):.1f}, {max(p[2] for p in r_pts):.1f}]")

# Let's inspect each architecture building and see if road reaches its doorstep
archs = [o for o in bpy.data.objects if o.name.startswith("Arch_")]
for a in sorted(archs, key=lambda x: x.name):
    loc = a.location
    three_loc = (loc.x, loc.z, -loc.y)
    # Closest road vertex
    if road_pts:
        dists = [mathutils.Vector((three_loc[0] - r[0], three_loc[1] - r[1], three_loc[2] - r[2])).length for r in road_pts]
        min_d = min(dists)
        print(f"{a.name:32} at ({three_loc[0]:6.1f}, {three_loc[1]:5.1f}, {three_loc[2]:6.1f}) -> Road Dist: {min_d:5.1f}")
