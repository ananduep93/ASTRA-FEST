import bpy, mathutils

road = bpy.data.objects.get("Central_Avenue_And_Bridges")
terrain = bpy.data.objects.get("Concept_Continent_Mesh")

print(f"Road object: {road.name}, vertices: {len(road.data.vertices)}, polygons: {len(road.data.polygons)}")

# Let's cluster road vertices into connected pathways or segments by analysing coordinate bounds
verts = [road.matrix_world @ v.co for v in road.data.vertices]
three_verts = [(v.x, v.z, -v.y) for v in verts]

# Range of coordinates
xs = [v[0] for v in three_verts]
ys = [v[1] for v in three_verts]
zs = [v[2] for v in three_verts]
print(f"Road Three.js X range: [{min(xs):.1f}, {max(xs):.1f}]")
print(f"Road Three.js Y range (Ground Elevation): [{min(ys):.1f}, {max(ys):.1f}]")
print(f"Road Three.js Z range: [{min(zs):.1f}, {max(zs):.1f}]")

# Let's inspect edges/lines or connectivity in Central_Avenue_And_Bridges
# Find road centerlines across Z sections
import numpy as np

# Let's inspect polylines or connected components in road mesh
edges = road.data.edges
print(f"Total road edges: {len(edges)}")

# Let's sample road points near each destination to see how each building connects to the road
dests = [o for o in bpy.data.objects if o.name.startswith("Dest_")]
print("\n=== ROAD CONNECTIONS FOR EACH DESTINATION ===")
for d in sorted(dests, key=lambda x: x.name):
    d_pos = mathutils.Vector((d.location.x, d.location.z, -d.location.y))
    # find closest road vertex
    dists = [((mathutils.Vector(rv) - d_pos).length, rv) for rv in three_verts]
    dists.sort(key=lambda x: x[0])
    closest_dist, closest_pt = dists[0]
    print(f"{d.name:30} at ({d_pos.x:6.1f}, {d_pos.y:5.1f}, {d_pos.z:6.1f}) -> Closest Road: ({closest_pt[0]:6.1f}, {closest_pt[1]:5.1f}, {closest_pt[2]:6.1f}) [dist={closest_dist:5.1f}]")
