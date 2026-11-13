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

# Build 2D/3D water BVH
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

modified_count = 0
for v in bm_t.verts:
    # Only modify top surface verts
    if v.co.z < 10.0:
        continue
    
    # Don't modify summit mountain (y > 150)
    if v.co.y > 100 and v.co.z > 100:
        continue

    # Find nearest point on water surface in 3D
    loc, norm, idx, dist = water_bvh.find_nearest(v.co)
    if loc:
        # 2D horizontal distance to nearest point on water
        dx = v.co.x - loc.x
        dy = v.co.y - loc.y
        dist_2d = math.hypot(dx, dy)
        
        target_water_z = loc.z

        # If inside river or within riverbank transition zone (up to 12m from water edge)
        if dist_2d < 16.0:
            # Inside the river channel: bed should be 1.6m below water surface
            # Bank transition (between 4m and 16m): rise up to 1.5m above water surface
            if dist_2d < 4.0:
                # Riverbed
                desired_z = target_water_z - 1.6 * math.cos((dist_2d / 4.0) * (math.pi / 4))
            else:
                # Riverbank rising up
                t = (dist_2d - 4.0) / 12.0 # 0 to 1
                bank_top_z = target_water_z + 1.5
                riverbed_edge_z = target_water_z - 0.2
                desired_z = riverbed_edge_z + t * (bank_top_z - riverbed_edge_z)
            
            # Blend smoothly with current terrain
            if desired_z < v.co.z:
                v.co.z = desired_z
                modified_count += 1

print(f"Test carve: modified {modified_count} terrain vertices along the river!")

# Clean up temp
bpy.context.scene.collection.objects.unlink(water_obj)
bpy.data.objects.remove(water_obj)
bpy.data.meshes.remove(mesh_water)
bm_r.free()
bm_t.free()
