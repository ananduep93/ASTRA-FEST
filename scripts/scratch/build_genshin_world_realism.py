import bpy
import bmesh
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree
import math
import random

print(">>> STARTING GENSHIN IMPACT AESTHETIC UPGRADE <<<")

# Set random seed for reproducible beautiful placement
random.seed(42)

scene = bpy.context.scene
depsgraph = bpy.context.evaluated_depsgraph_get()

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
river = bpy.data.objects.get("River_And_Waterfalls")
avenue = bpy.data.objects.get("Central_Avenue_And_Bridges")

if not terrain or not river:
    raise ValueError("Terrain or River object not found!")

# -------------------------------------------------------------
# STEP 1: CARVE REALISTIC RIVERBED INTO TERRAIN (0% BURIED WATER)
# -------------------------------------------------------------
print("--- Step 1: Carving realistic riverbed and sloping banks ---")
bm_r = bmesh.new()
bm_r.from_mesh(river.data)
water_faces = [f for f in bm_r.faces if f.material_index == 0]

# Build BVH of water surface
mesh_water = bpy.data.meshes.new("temp_water_bvh")
bm_w = bmesh.new()
for f in water_faces:
    bm_w.faces.new([bm_w.verts.new(v.co) for v in f.verts])
bm_w.to_mesh(mesh_water)
bm_w.free()

water_obj = bpy.data.objects.new("temp_water_obj", mesh_water)
scene.collection.objects.link(water_obj)
depsgraph = bpy.context.evaluated_depsgraph_get()
water_bvh = BVHTree.FromObject(water_obj, depsgraph)

bm_t = bmesh.new()
bm_t.from_mesh(terrain.data)

carved_verts = 0
for v in bm_t.verts:
    # Only modify top surface of island
    if v.co.z < 10.0:
        continue
    # Keep high mountain peaks untouched
    if v.co.y > 140.0 and v.co.z > 120.0:
        continue

    loc, norm, idx, dist = water_bvh.find_nearest(v.co)
    if loc:
        dx = v.co.x - loc.x
        dy = v.co.y - loc.y
        dist_2d = math.hypot(dx, dy)
        target_water_z = loc.z

        # River channel and bank transition zone up to 26m
        if dist_2d < 26.0:
            if dist_2d < 8.0:
                # Inside river channel: bed depth 1.8m below water
                desired_z = target_water_z - 1.8 * math.cos((dist_2d / 8.0) * (math.pi / 2.0))
            else:
                # Riverbank rising smoothly to 1.4m above water
                t = (dist_2d - 8.0) / 18.0 # 0.0 to 1.0
                bank_top_z = target_water_z + 1.4
                riverbed_edge_z = target_water_z - 0.2
                desired_z = riverbed_edge_z + t * (bank_top_z - riverbed_edge_z)
            
            if desired_z < v.co.z:
                v.co.z = desired_z
                carved_verts += 1

print(f"Carved {carved_verts} terrain vertices along river channel.")

# Ensure building locations have solid dry elevated ground
buildings_safe_elevations = {
    "Arch_Art_Culture_Studio": (-150.0, -250.0, 58.0, 35.0),
    "Arch_Dance_Arena": (150.0, -250.0, 58.0, 35.0),
    "Arch_Main_Entrance_Gateway": (0.0, -520.0, 26.0, 40.0),
    "Arch_Central_Grand_Plaza": (0.0, -60.0, 71.0, 50.0),
}

for b_name, (bx, by, bz_target, radius) in buildings_safe_elevations.items():
    b_obj = bpy.data.objects.get(b_name)
    if b_obj:
        b_obj.location.z = bz_target
        # Raise surrounding terrain so it's a solid, dry stone plaza
        for v in bm_t.verts:
            d = math.hypot(v.co.x - bx, v.co.y - by)
            if d < radius:
                t = d / radius
                target = bz_target * (1.0 - t * 0.1)
                if v.co.z < target:
                    v.co.z = target

# Apply changes to terrain mesh
bm_t.to_mesh(terrain.data)
terrain.data.update()
bm_t.free()

# Remove temp water BVH
scene.collection.objects.unlink(water_obj)
bpy.data.objects.remove(water_obj)
bpy.data.meshes.remove(mesh_water)
bm_r.free()

# -------------------------------------------------------------
# STEP 2: ENSURE CENTRAL AVENUE IS FULLY VISIBLE & ELEVATED
# -------------------------------------------------------------
print("--- Step 2: Elevating Central Avenue above terrain ---")
if avenue:
    bm_a = bmesh.new()
    bm_a.from_mesh(avenue.data)
    # Refresh terrain BVH
    depsgraph = bpy.context.evaluated_depsgraph_get()
    terrain_bvh = BVHTree.FromObject(terrain, depsgraph)
    
    # Lift road vertices slightly so it floats 0.25m above terrain, never buried
    for v in bm_a.verts:
        loc, norm, idx, dist = terrain_bvh.find_nearest(v.co)
        if loc and loc.z > v.co.z - 1.0:
            v.co.z = max(v.co.z, loc.z + 0.3)
            
    bm_a.to_mesh(avenue.data)
    avenue.data.update()
    bm_a.free()

# -------------------------------------------------------------
# STEP 3: CREATE GENSHIN-STYLE ANIME GRASS & WILDFLOWERS
# -------------------------------------------------------------
print("--- Step 3: Generating Genshin-Style 3D Grass Tufts and Wildflowers ---")

# Ensure Materials exist
def get_or_create_mat(name, color_rgba, roughness=0.7, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if not bsdf:
        bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    bsdf.inputs['Base Color'].default_value = color_rgba
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    return mat

mat_anime_grass = get_or_create_mat("M_Stylized_Anime_Grass", (0.35, 0.78, 0.20, 1.0), roughness=0.6)
mat_flower_pink = get_or_create_mat("M_Wildflower_Pink", (0.95, 0.35, 0.65, 1.0), roughness=0.5)
mat_flower_yellow = get_or_create_mat("M_Wildflower_Yellow", (0.98, 0.82, 0.15, 1.0), roughness=0.5)
mat_flower_white = get_or_create_mat("M_Wildflower_White", (0.98, 0.98, 0.98, 1.0), roughness=0.4)
mat_beacon = get_or_create_mat("M_Celestial_Beacon", (0.2, 0.85, 1.0, 1.0), roughness=0.1)
# Make beacon emissive
bsdf_b = mat_beacon.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    if 'Emission Color' in bsdf_b.inputs:
        bsdf_b.inputs['Emission Color'].default_value = (0.2, 0.85, 1.0, 1.0)
        bsdf_b.inputs['Emission Strength'].default_value = 8.0
    elif 'Emission' in bsdf_b.inputs:
        bsdf_b.inputs['Emission'].default_value = (0.2, 0.85, 1.0, 1.0)

# Build Grass Tuft Geometry (Crossed Curved Blades)
def create_grass_tuft_mesh(name, num_blades=5, height=0.85, width=0.18):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for b in range(num_blades):
        angle = (b / num_blades) * math.pi + random.uniform(-0.2, 0.2)
        tilt = random.uniform(0.12, 0.28)
        ca = math.cos(angle)
        sa = math.sin(angle)
        
        # Base verts
        v0 = bm.verts.new(Vector((-sa * width * 0.5, ca * width * 0.5, 0.0)))
        v1 = bm.verts.new(Vector((sa * width * 0.5, -ca * width * 0.5, 0.0)))
        # Mid verts (curved outward)
        mid_h = height * 0.55
        mid_w = width * 0.35
        curve_x = ca * tilt * height
        curve_y = sa * tilt * height
        v2 = bm.verts.new(Vector((-sa * mid_w * 0.5 + curve_x, ca * mid_w * 0.5 + curve_y, mid_h)))
        v3 = bm.verts.new(Vector((sa * mid_w * 0.5 + curve_x, -ca * mid_w * 0.5 + curve_y, mid_h)))
        # Tip vert
        tip_x = ca * tilt * height * 1.8
        tip_y = sa * tilt * height * 1.8
        v4 = bm.verts.new(Vector((tip_x, tip_y, height)))
        
        bm.faces.new([v0, v1, v3, v2])
        bm.faces.new([v2, v3, v4])
        
    bm.to_mesh(mesh)
    bm.free()
    return mesh

# Build Wildflower Cluster Geometry (Petals + Stem)
def create_wildflower_cluster_mesh(name, num_flowers=6):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for f in range(num_flowers):
        ox = random.uniform(-0.4, 0.4)
        oy = random.uniform(-0.4, 0.4)
        stem_h = random.uniform(0.45, 0.75)
        
        # Stem
        v_base = bm.verts.new(Vector((ox, oy, 0.0)))
        v_top = bm.verts.new(Vector((ox + random.uniform(-0.05, 0.05), oy + random.uniform(-0.05, 0.05), stem_h)))
        
        # 5 Flower Petals around top
        petal_r = 0.12
        center_v = bm.verts.new(Vector((ox, oy, stem_h + 0.02)))
        p_verts = []
        for p in range(5):
            p_ang = (p / 5.0) * math.pi * 2.0
            px = ox + math.cos(p_ang) * petal_r
            py = oy + math.sin(p_ang) * petal_r
            pz = stem_h + 0.03 + random.uniform(-0.01, 0.02)
            p_verts.append(bm.verts.new(Vector((px, py, pz))))
            
        for p in range(5):
            p_next = (p + 1) % 5
            bm.faces.new([center_v, p_verts[p], p_verts[p_next]])
            
    bm.to_mesh(mesh)
    bm.free()
    return mesh

proto_grass1 = create_grass_tuft_mesh("Proto_Genshin_Grass1", num_blades=5, height=0.9, width=0.20)
proto_grass2 = create_grass_tuft_mesh("Proto_Genshin_Grass2", num_blades=4, height=0.7, width=0.16)
proto_flowers_pink = create_wildflower_cluster_mesh("Proto_Wildflowers_Pink", num_flowers=7)
proto_flowers_yellow = create_wildflower_cluster_mesh("Proto_Wildflowers_Yellow", num_flowers=5)

# Scatter grass and wildflowers onto terrain
# We want dense grass along the Central Avenue and across the grassy plains
depsgraph = bpy.context.evaluated_depsgraph_get()
terrain_bvh = BVHTree.FromObject(terrain, depsgraph)

bm_grass_batch = bmesh.new()
bm_flower_pink_batch = bmesh.new()
bm_flower_yellow_batch = bmesh.new()

# Load proto meshes into bmesh for instancing
bm_pg1 = bmesh.new()
bm_pg1.from_mesh(proto_grass1)
bm_pg2 = bmesh.new()
bm_pg2.from_mesh(proto_grass2)
bm_pfp = bmesh.new()
bm_pfp.from_mesh(proto_flowers_pink)
bm_pfy = bmesh.new()
bm_pfy.from_mesh(proto_flowers_yellow)

# Grid sampling across the main island plateau (y: -500 to +120, x: -350 to +350)
print("Scattering grass tufts and flowers across plateau...")
grass_count = 0
flower_count = 0

for x_grid in range(-320, 320, 10):
    for y_grid in range(-480, 100, 10):
        # Add jitter
        x = x_grid + random.uniform(-4.5, 4.5)
        y = y_grid + random.uniform(-4.5, 4.5)
        
        # Raycast onto terrain
        ray_origin = Vector((x, y, 200.0))
        success, hit_loc, hit_norm, _ = terrain.ray_cast(ray_origin, Vector((0, 0, -1)))
        
        if success and hit_norm.z > 0.65 and 20.0 < hit_loc.z < 110.0:
            # Check distance to avenue to add high density along path
            # Avenue runs roughly along x=0, from y=-520 to -60
            dist_to_path = abs(x)
            
            # Place grass tufts
            num_tufts = 3 if dist_to_path < 45.0 else 1
            for _ in range(num_tufts):
                tx = hit_loc.x + random.uniform(-3.0, 3.0)
                ty = hit_loc.y + random.uniform(-3.0, 3.0)
                
                # Check terrain height at specific tuft pos
                s_tuft, loc_tuft, norm_tuft, _ = terrain.ray_cast(Vector((tx, ty, 200.0)), Vector((0, 0, -1)))
                if s_tuft and norm_tuft.z > 0.6:
                    scale = random.uniform(0.75, 1.4)
                    rot_z = random.uniform(0, math.pi * 2.0)
                    mat_rot = Matrix.Rotation(rot_z, 4, 'Z')
                    mat_scale = Matrix.Diagonal((scale, scale, scale, 1.0))
                    mat_trans = Matrix.Translation(loc_tuft)
                    transform = mat_trans @ mat_rot @ mat_scale
                    
                    src_bm = bm_pg1 if random.random() > 0.5 else bm_pg2
                    # Copy verts & faces into batch
                    v_map = {}
                    for v in src_bm.verts:
                        v_map[v] = bm_grass_batch.verts.new(transform @ v.co)
                    for f in src_bm.faces:
                        bm_grass_batch.faces.new([v_map[v] for v in f.verts])
                    grass_count += 1
            
            # Place wildflower drifts (especially along path borders!)
            if dist_to_path < 50.0 and random.random() < 0.45:
                fx = hit_loc.x + random.uniform(-4.0, 4.0)
                fy = hit_loc.y + random.uniform(-4.0, 4.0)
                s_fl, loc_fl, norm_fl, _ = terrain.ray_cast(Vector((fx, fy, 200.0)), Vector((0, 0, -1)))
                if s_fl and norm_fl.z > 0.6:
                    scale = random.uniform(0.8, 1.3)
                    rot_z = random.uniform(0, math.pi * 2.0)
                    transform = Matrix.Translation(loc_fl) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((scale, scale, scale, 1.0))
                    
                    is_pink = random.random() > 0.35 # 65% pink flowers matching Genshin screenshot!
                    target_bm = bm_flower_pink_batch if is_pink else bm_flower_yellow_batch
                    src_fl = bm_pfp if is_pink else bm_pfy
                    
                    v_map = {}
                    for v in src_fl.verts:
                        v_map[v] = target_bm.verts.new(transform @ v.co)
                    for f in src_fl.faces:
                        target_bm.faces.new([v_map[v] for v in f.verts])
                    flower_count += 1

print(f"Instanced {grass_count} stylized grass tufts and {flower_count} wildflower clusters!")

# Clean up proto bmeshes
bm_pg1.free()
bm_pg2.free()
bm_pfp.free()
bm_pfy.free()

# Create Batch Objects
col_batched = bpy.data.collections.get("Batched_Mobile_Assets")
if not col_batched:
    col_batched = bpy.data.collections.new("Batched_Mobile_Assets")
    scene.collection.children.link(col_batched)

# Remove old grass/flower batches if any
for old_name in ["Batch_Stylized_Grass_Meadow", "Batch_Wildflowers_Pink", "Batch_Wildflowers_Yellow", "Celestial_Summit_Beacon"]:
    old_o = bpy.data.objects.get(old_name)
    if old_o:
        bpy.data.objects.remove(old_o, do_unlink=True)

# 1. Grass Batch Object
mesh_grass_batch = bpy.data.meshes.new("Batch_Stylized_Grass_Meadow")
bm_grass_batch.to_mesh(mesh_grass_batch)
bm_grass_batch.free()
mesh_grass_batch.materials.append(mat_anime_grass)
obj_grass_batch = bpy.data.objects.new("Batch_Stylized_Grass_Meadow", mesh_grass_batch)
col_batched.objects.link(obj_grass_batch)

# 2. Pink Wildflowers Batch Object
mesh_flower_pink = bpy.data.meshes.new("Batch_Wildflowers_Pink")
bm_flower_pink_batch.to_mesh(mesh_flower_pink)
bm_flower_pink_batch.free()
mesh_flower_pink.materials.append(mat_flower_pink)
obj_flower_pink = bpy.data.objects.new("Batch_Wildflowers_Pink", mesh_flower_pink)
col_batched.objects.link(obj_flower_pink)

# 3. Yellow Wildflowers Batch Object
mesh_flower_yellow = bpy.data.meshes.new("Batch_Wildflowers_Yellow")
bm_flower_yellow_batch.to_mesh(mesh_flower_yellow)
bm_flower_yellow_batch.free()
mesh_flower_yellow.materials.append(mat_flower_yellow)
obj_flower_yellow = bpy.data.objects.new("Batch_Wildflowers_Yellow", mesh_flower_yellow)
col_batched.objects.link(obj_flower_yellow)

# -------------------------------------------------------------
# STEP 4: GENSHIN-STYLE CELESTIAL BEACON OF LIGHT AT SUMMIT
# -------------------------------------------------------------
print("--- Step 4: Creating Genshin-style Celestial Summit Beacon ---")
# Create vertical cylinder beacon reaching into the sky
bm_beacon = bmesh.new()
# Inner core beam
bmesh.ops.create_cone(
    bm_beacon,
    cap_ends=False,
    cap_tris=False,
    segments=16,
    radius1=2.5,
    radius2=1.5,
    depth=350.0,
    matrix=Matrix.Translation(Vector((0.0, 360.0, 395.0)))
)
# Outer glow beam
bmesh.ops.create_cone(
    bm_beacon,
    cap_ends=False,
    cap_tris=False,
    segments=16,
    radius1=6.0,
    radius2=4.0,
    depth=350.0,
    matrix=Matrix.Translation(Vector((0.0, 360.0, 395.0)))
)

mesh_beacon = bpy.data.meshes.new("Celestial_Summit_Beacon")
bm_beacon.to_mesh(mesh_beacon)
bm_beacon.free()
mesh_beacon.materials.append(mat_beacon)
obj_beacon = bpy.data.objects.new("Celestial_Summit_Beacon", mesh_beacon)
col_batched.objects.link(obj_beacon)

# -------------------------------------------------------------
# STEP 5: GENSHIN ANIME COLOR PALETTE & LIGHTING TWEAK
# -------------------------------------------------------------
print("--- Step 5: Updating Shading & Palette to Genshin Vibrant Fantasy ---")
# Update Terrain Material to vibrant anime meadow
mat_grass_plateau = bpy.data.materials.get("M_Grass_Plateau")
if mat_grass_plateau and mat_grass_plateau.node_tree:
    bsdf = mat_grass_plateau.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.32, 0.76, 0.18, 1.0) # Fresh Genshin Meadow Green
        bsdf.inputs['Roughness'].default_value = 0.55

mat_pbr_grass = bpy.data.materials.get("M_PBR_Grass")
if mat_pbr_grass and mat_pbr_grass.node_tree:
    bsdf = mat_pbr_grass.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.34, 0.78, 0.19, 1.0)

# Water Material - Genshin anime turquoise
mat_water = bpy.data.materials.get("M_Water_Turquoise")
if mat_water and mat_water.node_tree:
    bsdf = mat_water.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.05, 0.75, 0.88, 0.8) # Sparkling clear turquoise
        bsdf.inputs['Roughness'].default_value = 0.08
        if 'Transmission Weight' in bsdf.inputs:
            bsdf.inputs['Transmission Weight'].default_value = 0.75
        elif 'Transmission' in bsdf.inputs:
            bsdf.inputs['Transmission'].default_value = 0.75

# Update Oak / Birch / Pine / Sakura Canopies to Anime Fluffy look
mat_oak = bpy.data.materials.get("M_Oak_Canopy")
if mat_oak and mat_oak.node_tree:
    bsdf = mat_oak.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.28, 0.74, 0.18, 1.0) # Sunlit anime green

mat_birch = bpy.data.materials.get("M_Golden_Autumn")
if mat_birch and mat_birch.node_tree:
    bsdf = mat_birch.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.96, 0.78, 0.12, 1.0) # Golden anime ginkgo

mat_sakura = bpy.data.materials.get("M_Sakura_Pink")
if mat_sakura and mat_sakura.node_tree:
    bsdf = mat_sakura.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.96, 0.58, 0.78, 1.0) # Anime cherry blossom

# Warm Genshin Sunlight in Blender
sun = bpy.data.objects.get("Sun_Golden_Hour")
if sun and sun.data:
    sun.data.energy = 5.5
    sun.data.color = (1.0, 0.94, 0.82) # Warm golden sun

sky_fill = bpy.data.objects.get("Sky_Fill")
if sky_fill and sky_fill.data:
    sky_fill.data.energy = 2.2
    sky_fill.data.color = (0.75, 0.88, 1.0) # Vibrant anime blue sky fill

# Save master file
bpy.ops.wm.save_mainfile(filepath="public/models/astra_floating_world.blend")
bpy.ops.wm.save_as_mainfile(filepath="public/models/astra_concept_master.blend")
print(">>> UPGRADE COMPLETE & SAVED TO BLEND FILES <<<")
