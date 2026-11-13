import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import math
import random

print(">>> BUILDING DENSE GENSHIN IMPACT MEADOW & SMOOTH SHADING <<<")
random.seed(101)

scene = bpy.context.scene
terrain = bpy.data.objects.get("Concept_Continent_Mesh")
avenue = bpy.data.objects.get("Central_Avenue_And_Bridges")
river = bpy.data.objects.get("River_And_Waterfalls")

# 1. SMOOTH SHADING ON ALL TERRAIN & ROADS
print("Applying smooth shading to terrain, avenue, and river...")
for obj in [terrain, avenue, river]:
    if obj and obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
        obj.data.update()

# Also smooth all architecture and foliage batches
for col in bpy.data.collections:
    for obj in col.objects:
        if obj.type == 'MESH':
            for p in obj.data.polygons:
                p.use_smooth = True
            obj.data.update()

# 2. UNIFY TERRAIN MATERIAL TO VIBRANT ANIME MEADOW
mat_anime_grass = bpy.data.materials.get("M_Stylized_Anime_Grass")
if not mat_anime_grass:
    mat_anime_grass = bpy.data.materials.new("M_Stylized_Anime_Grass")
    mat_anime_grass.use_nodes = True

bsdf_g = mat_anime_grass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs['Base Color'].default_value = (0.28, 0.72, 0.16, 1.0) # Vibrant Genshin Meadow
    bsdf_g.inputs['Roughness'].default_value = 0.55

# Apply uniform grass material to entire terrain plateau
mat_grass_plateau = bpy.data.materials.get("M_Grass_Plateau")
if mat_grass_plateau and mat_grass_plateau.node_tree:
    bsdf = mat_grass_plateau.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.28, 0.72, 0.16, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.55

# Avenue Stone Material - Warm Genshin Cobblestone
mat_paving = bpy.data.materials.get("M_Stone_Paving_Sunburst")
if mat_paving and mat_paving.node_tree:
    bsdf = mat_paving.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.82, 0.76, 0.65, 1.0) # Warm sandstone pavers
        bsdf.inputs['Roughness'].default_value = 0.65

# 3. BUILD ULTRA-LUSH GENSHIN GRASS CARPET ALONG AVENUE & MEADOW
print("Generating ultra-lush dense grass carpet and pink wildflower trails...")

# Build 3 distinct grass tuft prototypes for realistic natural variation
def create_lush_tuft(name, num_blades=6, height=0.95, width=0.22, outward_bend=0.32):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for b in range(num_blades):
        angle = (b / num_blades) * math.pi * 2.0 + random.uniform(-0.15, 0.15)
        bend = outward_bend * random.uniform(0.7, 1.3)
        ca = math.cos(angle)
        sa = math.sin(angle)
        
        # Base verts
        w0 = width * 0.5
        v0 = bm.verts.new(Vector((-sa * w0, ca * w0, 0.0)))
        v1 = bm.verts.new(Vector((sa * w0, -ca * w0, 0.0)))
        
        # Mid verts (outward curve)
        w1 = width * 0.32
        h1 = height * 0.5
        cx1 = ca * bend * 0.5
        cy1 = sa * bend * 0.5
        v2 = bm.verts.new(Vector((-sa * w1 + cx1, ca * w1 + cy1, h1)))
        v3 = bm.verts.new(Vector((sa * w1 + cx1, -ca * w1 + cy1, h1)))
        
        # Tip vert
        cx2 = ca * bend
        cy2 = sa * bend
        v4 = bm.verts.new(Vector((cx2, cy2, height * random.uniform(0.85, 1.15))))
        
        f1 = bm.faces.new([v0, v1, v3, v2])
        f2 = bm.faces.new([v2, v3, v4])
        f1.smooth = True
        f2.smooth = True
        
    bm.to_mesh(mesh)
    bm.free()
    return mesh

# Wildflower cluster (bright pink cosmos matching Genshin screenshot)
def create_flower_cluster(name, num_flowers=8):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for f in range(num_flowers):
        ox = random.uniform(-0.5, 0.5)
        oy = random.uniform(-0.5, 0.5)
        stem_h = random.uniform(0.5, 0.85)
        
        # Center of blossom
        cv = bm.verts.new(Vector((ox, oy, stem_h)))
        
        # 6 petals
        p_verts = []
        r = 0.14
        for p in range(6):
            ang = (p / 6.0) * math.pi * 2.0
            px = ox + math.cos(ang) * r
            py = oy + math.sin(ang) * r
            pz = stem_h + random.uniform(-0.02, 0.02)
            p_verts.append(bm.verts.new(Vector((px, py, pz))))
            
        for p in range(6):
            p_next = (p + 1) % 6
            face = bm.faces.new([cv, p_verts[p], p_verts[p_next]])
            face.smooth = True
            
    bm.to_mesh(mesh)
    bm.free()
    return mesh

p_grass_a = create_lush_tuft("P_Grass_A", 6, 0.95, 0.22, 0.35)
p_grass_b = create_lush_tuft("P_Grass_B", 5, 0.80, 0.18, 0.28)
p_grass_c = create_lush_tuft("P_Grass_C", 7, 1.10, 0.25, 0.40)
p_flowers_pink = create_flower_cluster("P_Flowers_Pink", 8)
p_flowers_yellow = create_flower_cluster("P_Flowers_Yellow", 6)

# Load into bmesh
bm_ga = bmesh.new()
bm_ga.from_mesh(p_grass_a)
bm_gb = bmesh.new()
bm_gb.from_mesh(p_grass_b)
bm_gc = bmesh.new()
bm_gc.from_mesh(p_grass_c)
bm_fp = bmesh.new()
bm_fp.from_mesh(p_flowers_pink)
bm_fy = bmesh.new()
bm_fy.from_mesh(p_flowers_yellow)

bm_grass_out = bmesh.new()
bm_flower_pink_out = bmesh.new()
bm_flower_yellow_out = bmesh.new()

depsgraph = bpy.context.evaluated_depsgraph_get()
terrain_bvh = BVHTree.FromObject(terrain, depsgraph)

total_grass = 0
total_pink = 0
total_yellow = 0

# DENSE SAMPLING ALONG AVENUE CORRIDOR (x: -120 to +120, y: -540 to 0)
# High density every 2.0 meters along avenue
print("Sampling dense grass along Central Avenue corridor...")
for y in range(-540, 20, 3):
    # Cross section along x
    for x in range(-90, 90, 3):
        # Add jitter
        rx = x + random.uniform(-1.2, 1.2)
        ry = y + random.uniform(-1.2, 1.2)
        
        # Don't place on center of paved road (road is width approx 10m around x=0)
        dist_from_road_center = abs(rx)
        if dist_from_road_center < 5.0 and -510 < ry < -70:
            continue
            
        # Raycast on terrain
        s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((rx, ry, 200.0)), Vector((0, 0, -1)))
        if s and hit_norm.z > 0.65 and 20.0 < hit_loc.z < 100.0:
            # Place 2-3 overlapping tufts per spot for thick lush carpet
            for _ in range(random.randint(1, 3)):
                ox = hit_loc.x + random.uniform(-0.8, 0.8)
                oy = hit_loc.y + random.uniform(-0.8, 0.8)
                s_sub, loc_sub, norm_sub, _ = terrain.ray_cast(Vector((ox, oy, 200.0)), Vector((0, 0, -1)))
                if s_sub:
                    scale = random.uniform(0.85, 1.5)
                    rot_z = random.uniform(0, math.pi * 2.0)
                    mat_trans = Matrix.Translation(loc_sub)
                    mat_rot = Matrix.Rotation(rot_z, 4, 'Z')
                    mat_scale = Matrix.Diagonal((scale, scale, scale, 1.0))
                    tf = mat_trans @ mat_rot @ mat_scale
                    
                    choice = random.random()
                    src_bm = bm_ga if choice < 0.4 else (bm_gb if choice < 0.75 else bm_gc)
                    v_map = {}
                    for v in src_bm.verts:
                        v_map[v] = bm_grass_out.verts.new(tf @ v.co)
                    for f in src_bm.faces:
                        bm_grass_out.faces.new([v_map[v] for v in f.verts])
                    total_grass += 1
            
            # Place dense pink wildflower drifts along the road edges (5m to 25m from road center)
            if 6.0 <= dist_from_road_center <= 28.0 and random.random() < 0.38:
                for _ in range(random.randint(1, 2)):
                    fx = hit_loc.x + random.uniform(-1.5, 1.5)
                    fy = hit_loc.y + random.uniform(-1.5, 1.5)
                    s_fl, loc_fl, _, _ = terrain.ray_cast(Vector((fx, fy, 200.0)), Vector((0, 0, -1)))
                    if s_fl:
                        scale = random.uniform(0.9, 1.4)
                        rot_z = random.uniform(0, math.pi * 2.0)
                        tf = Matrix.Translation(loc_fl) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((scale, scale, scale, 1.0))
                        
                        is_pink = random.random() < 0.75 # 75% pink flowers matching Genshin screenshot!
                        dest_bm = bm_flower_pink_out if is_pink else bm_flower_yellow_out
                        src_fl = bm_fp if is_pink else bm_fy
                        
                        v_map = {}
                        for v in src_fl.verts:
                            v_map[v] = dest_bm.verts.new(tf @ v.co)
                        for f in src_fl.faces:
                            dest_bm.faces.new([v_map[v] for v in f.verts])
                        if is_pink:
                            total_pink += 1
                        else:
                            total_yellow += 1

# WIDER MEADOW SAMPLING (x: -300 to +300, y: -450 to 80)
print("Sampling wide meadow hills...")
for y in range(-450, 80, 8):
    for x in range(-300, 300, 8):
        if abs(x) < 85 and y < -60:
            continue # already densely sampled
        rx = x + random.uniform(-3.5, 3.5)
        ry = y + random.uniform(-3.5, 3.5)
        s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((rx, ry, 200.0)), Vector((0, 0, -1)))
        if s and hit_norm.z > 0.65 and 20.0 < hit_loc.z < 110.0:
            scale = random.uniform(0.85, 1.6)
            rot_z = random.uniform(0, math.pi * 2.0)
            tf = Matrix.Translation(hit_loc) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((scale, scale, scale, 1.0))
            src_bm = bm_ga if random.random() < 0.5 else bm_gb
            v_map = {}
            for v in src_bm.verts:
                v_map[v] = bm_grass_out.verts.new(tf @ v.co)
            for f in src_bm.faces:
                bm_grass_out.faces.new([v_map[v] for v in f.verts])
            total_grass += 1

print(f"Generated {total_grass} dense grass tufts, {total_pink} pink flower clusters, {total_yellow} yellow flower clusters!")

# Replace the Batched Objects
col_batched = bpy.data.collections.get("Batched_Mobile_Assets")

for name in ["Batch_Stylized_Grass_Meadow", "Batch_Wildflowers_Pink", "Batch_Wildflowers_Yellow"]:
    old_o = bpy.data.objects.get(name)
    if old_o:
        bpy.data.objects.remove(old_o, do_unlink=True)

# 1. Grass Batch
m_grass = bpy.data.meshes.new("Batch_Stylized_Grass_Meadow")
bm_grass_out.to_mesh(m_grass)
bm_grass_out.free()
for p in m_grass.polygons:
    p.use_smooth = True
m_grass.materials.append(mat_anime_grass)
o_grass = bpy.data.objects.new("Batch_Stylized_Grass_Meadow", m_grass)
col_batched.objects.link(o_grass)

# 2. Pink Flowers Batch
mat_pink = bpy.data.materials.get("M_Wildflower_Pink")
m_pink = bpy.data.meshes.new("Batch_Wildflowers_Pink")
bm_flower_pink_out.to_mesh(m_pink)
bm_flower_pink_out.free()
for p in m_pink.polygons:
    p.use_smooth = True
m_pink.materials.append(mat_pink)
o_pink = bpy.data.objects.new("Batch_Wildflowers_Pink", m_pink)
col_batched.objects.link(o_pink)

# 3. Yellow Flowers Batch
mat_yellow = bpy.data.materials.get("M_Wildflower_Yellow")
m_yellow = bpy.data.meshes.new("Batch_Wildflowers_Yellow")
bm_flower_yellow_out.to_mesh(m_yellow)
bm_flower_yellow_out.free()
for p in m_yellow.polygons:
    p.use_smooth = True
m_yellow.materials.append(mat_yellow)
o_yellow = bpy.data.objects.new("Batch_Wildflowers_Yellow", m_yellow)
col_batched.objects.link(o_yellow)

# Clean up proto bmeshes
bm_ga.free()
bm_gb.free()
bm_gc.free()
bm_fp.free()
bm_fy.free()

# 4. LIGHTING: RADIANT GOLDEN SUNLIGHT & CYAN SKY
sun = bpy.data.objects.get("Sun_Golden_Hour")
if sun and sun.data:
    sun.data.energy = 8.5
    sun.data.color = (1.0, 0.93, 0.78) # Radiant golden hour sun
    sun.location = Vector((-350.0, -450.0, 550.0))
    sun.rotation_euler = (math.radians(48.0), math.radians(15.0), math.radians(35.0))

sky = bpy.data.objects.get("Sky_Fill")
if sky and sky.data:
    sky.data.energy = 3.5
    sky.data.color = (0.65, 0.85, 1.0) # Vivid anime blue sky fill

# Save
bpy.ops.wm.save_mainfile(filepath="public/models/astra_floating_world.blend")
bpy.ops.wm.save_as_mainfile(filepath="public/models/astra_concept_master.blend")
print(">>> DENSE GENSHIN MEADOW & SMOOTH SHADING SAVED! <<<")
