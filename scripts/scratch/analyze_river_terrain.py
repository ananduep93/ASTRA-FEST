import bpy
import mathutils

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")

print("Terrain verts:", len(terrain.data.vertices))
print("River verts:", len(river.data.vertices))

# Let's inspect where river vertices lie in XY, and compare to terrain vertices near those XY
# We can use a BVH tree or nearest point on terrain mesh to see distance
from mathutils.bvhtree import BVHTree

terrain_bvh = BVHTree.FromObject(terrain, bpy.context.evaluated_depsgraph_get())

below_count = 0
above_count = 0
equal_count = 0

sample_step = 20
diffs = []
for i in range(0, len(river.data.vertices), sample_step):
    rv_world = river.matrix_world @ river.data.vertices[i].co
    loc, norm, idx, dist = terrain_bvh.find_nearest(rv_world)
    if loc:
        z_diff = rv_world.z - loc.z
        diffs.append(z_diff)
        if z_diff < -0.1:
            below_count += 1
        elif z_diff > 0.1:
            above_count += 1
        else:
            equal_count += 1

print(f"Sampled {len(diffs)} points on river:")
print(f"  River points BELOW terrain (buried in soil): {below_count} ({below_count/len(diffs)*100:.1f}%)")
print(f"  River points ABOVE terrain: {above_count} ({above_count/len(diffs)*100:.1f}%)")
print(f"  River points within 0.1m: {equal_count}")
if diffs:
    print(f"  Min diff: {min(diffs):.2f}m, Max diff: {max(diffs):.2f}m, Avg diff: {sum(diffs)/len(diffs):.2f}m")

# Check building locations vs river
buildings = [o for o in bpy.data.objects if o.name.startswith("Arch_")]
river_bvh = BVHTree.FromObject(river, bpy.context.evaluated_depsgraph_get())
for b in buildings:
    b_loc = b.location
    loc, norm, idx, dist = river_bvh.find_nearest(b_loc)
    print(f"Building {b.name} at {b_loc}: nearest river pt dist={dist:.2f}m, river_z={loc.z if loc else 'none'}, diff={b_loc.z - loc.z if loc else 'none'}")

