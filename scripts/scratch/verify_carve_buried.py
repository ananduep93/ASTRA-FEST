import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import math

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")

bm_r = bmesh.new()
bm_r.from_mesh(river.data)
water_faces = [f for f in bm_r.faces if f.material_index == 0]

mesh_water = bpy.data.meshes.new("bvh_water_temp")
bm_w = bmesh.new()
for f in water_faces:
    bm_w.faces.new([bm_w.verts.new(v.co) for v in f.verts])
bm_w.to_mesh(mesh_water)
bm_w.free()

water_obj = bpy.data.objects.new("bvh_water_temp", mesh_water)
bpy.context.scene.collection.objects.link(water_obj)
depsgraph = bpy.context.evaluated_depsgraph_get()
water_bvh = BVHTree.FromObject(water_obj, depsgraph)

bm_t = bmesh.new()
bm_t.from_mesh(terrain.data)

# Apply carve
for v in bm_t.verts:
    if v.co.z < 10.0 or (v.co.y > 100 and v.co.z > 100):
        continue
    loc, norm, idx, dist = water_bvh.find_nearest(v.co)
    if loc:
        dx = v.co.x - loc.x
        dy = v.co.y - loc.y
        dist_2d = math.hypot(dx, dy)
        target_water_z = loc.z

        if dist_2d < 24.0:
            if dist_2d < 8.0:
                desired_z = target_water_z - 1.8 * math.cos((dist_2d / 8.0) * (math.pi / 2))
            else:
                t = (dist_2d - 8.0) / 16.0
                bank_top_z = target_water_z + 1.2
                riverbed_edge_z = target_water_z - 0.2
                desired_z = riverbed_edge_z + t * (bank_top_z - riverbed_edge_z)
            
            if desired_z < v.co.z:
                v.co.z = desired_z

# Write back to a temp mesh to test raycasting
bm_t.to_mesh(terrain.data)
terrain.data.update()
depsgraph = bpy.context.evaluated_depsgraph_get()

buried_count = 0
total_checked = 0
for f in water_faces[::3]:
    center = f.calc_center_median()
    total_checked += 1
    origin = Vector((center.x, center.y, 250.0))
    direction = Vector((0, 0, -1))
    success, hit_loc, normal, face_idx = terrain.ray_cast(origin, direction)
    if success:
        z_diff = hit_loc.z - center.z
        if z_diff > 0.1:
            buried_count += 1

print(f"After carve test: {buried_count}/{total_checked} water points buried (was 36/40 before)!")

# Cleanup
bpy.context.scene.collection.objects.unlink(water_obj)
bpy.data.objects.remove(water_obj)
bpy.data.meshes.remove(mesh_water)
bm_r.free()
bm_t.free()
