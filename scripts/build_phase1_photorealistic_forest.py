import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
import math
import random

print(">>> STARTING PHASE 1: PHOTOREALISTIC FOREST QUALITY UPGRADE <<<")
random.seed(2026)

# Work in the scene
scene = bpy.context.scene
terrain = bpy.data.objects.get("Concept_Continent_Mesh")
avenue = bpy.data.objects.get("Central_Avenue_And_Bridges")

# 1. SETUP HIGH-FIDELITY PBR MATERIALS FOR FOREST
def get_or_create_node_mat(name):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    return mat

# A. Photorealistic Pine Bark Material (Furrowed, organic, mossy accents)
mat_bark = get_or_create_node_mat("M_UE5_Pine_Bark")
nodes_bark = mat_bark.node_tree.nodes
nodes_bark.clear()
out_bark = nodes_bark.new('ShaderNodeOutputMaterial')
bsdf_bark = nodes_bark.new('ShaderNodeBsdfPrincipled')
bsdf_bark.inputs['Base Color'].default_value = (0.16, 0.11, 0.08, 1.0) # Deep organic bark brown
bsdf_bark.inputs['Roughness'].default_value = 0.85
# Procedural bark noise texture
tex_noise = nodes_bark.new('ShaderNodeTexNoise')
tex_noise.inputs['Scale'].default_value = 25.0
tex_noise.inputs['Detail'].default_value = 6.0
tex_noise.inputs['Roughness'].default_value = 0.7
# Color ramp for bark variations
cramp_bark = nodes_bark.new('ShaderNodeValToRGB')
cramp_bark.color_ramp.elements[0].position = 0.3
cramp_bark.color_ramp.elements[0].color = (0.12, 0.08, 0.05, 1.0) # Dark crevices
cramp_bark.color_ramp.elements[1].position = 0.75
cramp_bark.color_ramp.elements[1].color = (0.22, 0.16, 0.12, 1.0) # Highlight bark ridge
mat_bark.node_tree.links.new(tex_noise.outputs['Fac'], cramp_bark.inputs['Fac'])
mat_bark.node_tree.links.new(cramp_bark.outputs['Color'], bsdf_bark.inputs['Base Color'])
# Bump map
bump_bark = nodes_bark.new('ShaderNodeBump')
bump_bark.inputs['Strength'].default_value = 0.45
mat_bark.node_tree.links.new(tex_noise.outputs['Fac'], bump_bark.inputs['Height'])
mat_bark.node_tree.links.new(bump_bark.outputs['Normal'], bsdf_bark.inputs['Normal'])
mat_bark.node_tree.links.new(bsdf_bark.outputs['BSDF'], out_bark.inputs['Surface'])

# B. Photorealistic Pine Foliage (Translucent, sunlit, multi-layered needle shader)
mat_foliage = get_or_create_node_mat("M_UE5_Pine_Needles")
nodes_fol = mat_foliage.node_tree.nodes
nodes_fol.clear()
out_fol = nodes_fol.new('ShaderNodeOutputMaterial')
bsdf_fol = nodes_fol.new('ShaderNodeBsdfPrincipled')
# Deep emerald conifer base with subsurface translucency
bsdf_fol.inputs['Base Color'].default_value = (0.07, 0.22, 0.08, 1.0)
bsdf_fol.inputs['Roughness'].default_value = 0.45
if 'Subsurface Weight' in bsdf_fol.inputs:
    bsdf_fol.inputs['Subsurface Weight'].default_value = 0.35
    bsdf_fol.inputs['Subsurface Radius'].default_value = (0.35, 0.55, 0.15)
elif 'Subsurface' in bsdf_fol.inputs:
    bsdf_fol.inputs['Subsurface'].default_value = 0.35
# Add slight noise for needle tip highlights
tex_n_fol = nodes_fol.new('ShaderNodeTexNoise')
tex_n_fol.inputs['Scale'].default_value = 40.0
cramp_fol = nodes_fol.new('ShaderNodeValToRGB')
cramp_fol.color_ramp.elements[0].color = (0.05, 0.16, 0.06, 1.0) # Deep shadow needles
cramp_fol.color_ramp.elements[1].color = (0.18, 0.38, 0.10, 1.0) # Sunlit golden-green tips
mat_foliage.node_tree.links.new(tex_n_fol.outputs['Fac'], cramp_fol.inputs['Fac'])
mat_foliage.node_tree.links.new(cramp_fol.outputs['Color'], bsdf_fol.inputs['Base Color'])
mat_foliage.node_tree.links.new(bsdf_fol.outputs['BSDF'], out_fol.inputs['Surface'])

# C. Photorealistic Forest Fern / Understory Leaf Material
mat_fern = get_or_create_node_mat("M_UE5_Forest_Fern")
nodes_fern = mat_fern.node_tree.nodes
nodes_fern.clear()
out_fern = nodes_fern.new('ShaderNodeOutputMaterial')
bsdf_fern = nodes_fern.new('ShaderNodeBsdfPrincipled')
bsdf_fern.inputs['Base Color'].default_value = (0.12, 0.32, 0.06, 1.0)
bsdf_fern.inputs['Roughness'].default_value = 0.35
if 'Subsurface Weight' in bsdf_fern.inputs:
    bsdf_fern.inputs['Subsurface Weight'].default_value = 0.4
elif 'Subsurface' in bsdf_fern.inputs:
    bsdf_fern.inputs['Subsurface'].default_value = 0.4
mat_fern.node_tree.links.new(bsdf_fern.outputs['BSDF'], out_fern.inputs['Surface'])

# D. Photorealistic Forest Floor Soil & Pine Needle Humus Material
mat_forest_floor = get_or_create_node_mat("M_UE5_Forest_Floor_Loam")
nodes_ff = mat_forest_floor.node_tree.nodes
nodes_ff.clear()
out_ff = nodes_ff.new('ShaderNodeOutputMaterial')
bsdf_ff = nodes_ff.new('ShaderNodeBsdfPrincipled')
bsdf_ff.inputs['Base Color'].default_value = (0.14, 0.10, 0.07, 1.0) # Rich damp humus soil
bsdf_ff.inputs['Roughness'].default_value = 0.90
mat_forest_floor.node_tree.links.new(bsdf_ff.outputs['BSDF'], out_ff.inputs['Surface'])

# E. Mossy Forest Boulder Material
mat_moss_rock = get_or_create_node_mat("M_UE5_Mossy_Rock")
nodes_mr = mat_moss_rock.node_tree.nodes
nodes_mr.clear()
out_mr = nodes_mr.new('ShaderNodeOutputMaterial')
bsdf_mr = nodes_mr.new('ShaderNodeBsdfPrincipled')
bsdf_mr.inputs['Base Color'].default_value = (0.24, 0.23, 0.20, 1.0)
bsdf_mr.inputs['Roughness'].default_value = 0.75
mat_moss_rock.node_tree.links.new(bsdf_mr.outputs['BSDF'], out_mr.inputs['Surface'])

# 2. CREATE REALISTIC BOTANICAL 3D ASSETS
print("Building realistic botanical assets: Scots Pine, Forest Oak, Woodland Ferns, Moss Boulders...")

# Prototype 1: Photorealistic Scots Pine / Conifer (Tapered curved trunk + tiered branch clusters)
def build_photoreal_pine(name, height=18.0, trunk_r=0.45, tiers=7):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    
    # A. Trunk: Segmented cylinder with taper, slight organic sweep, and root flairs
    num_sides = 10
    num_height_segs = 12
    trunk_rings = []
    
    for h_idx in range(num_height_segs + 1):
        t = h_idx / num_height_segs
        curr_z = t * height
        # Organic gentle lean
        curr_x = math.sin(t * math.pi * 0.8) * 0.5
        curr_y = math.cos(t * math.pi * 0.5) * 0.3
        
        # Radius tapers from trunk_r (with base flare) to 0.05 at tip
        flare = 1.6 if t < 0.08 else 1.0
        curr_r = max(0.06, trunk_r * (1.0 - t * 0.88) * flare)
        
        ring = []
        for s in range(num_sides):
            ang = (s / num_sides) * math.pi * 2.0
            vx = curr_x + math.cos(ang) * curr_r
            vy = curr_y + math.sin(ang) * curr_r
            ring.append(bm.verts.new(Vector((vx, vy, curr_z))))
        trunk_rings.append(ring)
        
    for h_idx in range(num_height_segs):
        r1 = trunk_rings[h_idx]
        r2 = trunk_rings[h_idx + 1]
        for s in range(num_sides):
            s_next = (s + 1) % num_sides
            f = bm.faces.new([r1[s], r1[s_next], r2[s_next], r2[s]])
            f.smooth = True
            
    # Cap tip
    tip_v = bm.verts.new(Vector((curr_x, curr_y, height + 0.3)))
    for s in range(num_sides):
        s_next = (s + 1) % num_sides
        f = bm.faces.new([trunk_rings[-1][s], trunk_rings[-1][s_next], tip_v])
        f.smooth = True
        
    # Assign trunk material index 0
    for f in bm.faces:
        f.material_index = 0
        
    # B. Tiered Needle Canopy Branches
    needle_faces = []
    for tier in range(tiers):
        tier_t = (tier + 1) / (tiers + 1) # from 0.25 to 0.95
        tier_z = height * (0.28 + tier_t * 0.68)
        tier_spread = (1.0 - tier_t * 0.65) * 3.8 # wider at bottom, narrower at top
        num_branches = 5 + int((1.0 - tier_t) * 3)
        
        for b in range(num_branches):
            b_ang = (b / num_branches) * math.pi * 2.0 + (tier * 0.6) + random.uniform(-0.15, 0.15)
            # Branch reach
            bx = math.cos(b_ang) * tier_spread
            by = math.sin(b_ang) * tier_spread
            bz = tier_z - 0.35 * tier_spread # drooping natural pine angle
            
            # Needle cluster geometry (layered curved conifer fan)
            cluster_center = Vector((bx, by, bz))
            
            # Create a 3D conifer needle fan (3 intersecting curved plates for full volumetric silhouette)
            for fan_ang_offset in [-0.35, 0.0, 0.35]:
                fan_ang = b_ang + fan_ang_offset
                fan_dir = Vector((math.cos(fan_ang), math.sin(fan_ang), -0.2)).normalized()
                fan_side = Vector((-math.sin(fan_ang), math.cos(fan_ang), 0.0)).normalized()
                
                fan_w = tier_spread * 0.32
                fan_l = tier_spread * 0.55
                
                v_root = bm.verts.new(cluster_center * 0.45 + Vector((0, 0, 0.1)))
                v_mid_l = bm.verts.new(cluster_center * 0.75 - fan_side * fan_w * 0.6)
                v_mid_r = bm.verts.new(cluster_center * 0.75 + fan_side * fan_w * 0.6)
                v_tip_l = bm.verts.new(cluster_center - fan_side * fan_w * 0.3)
                v_tip_r = bm.verts.new(cluster_center + fan_side * fan_w * 0.3)
                v_apex = bm.verts.new(cluster_center + fan_dir * fan_l * 0.4)
                
                f1 = bm.faces.new([v_root, v_mid_r, v_mid_l])
                f2 = bm.faces.new([v_mid_l, v_mid_r, v_tip_r, v_tip_l])
                f3 = bm.faces.new([v_tip_l, v_tip_r, v_apex])
                
                f1.smooth = True
                f2.smooth = True
                f3.smooth = True
                f1.material_index = 1
                f2.material_index = 1
                f3.material_index = 1

    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_bark)
    mesh.materials.append(mat_foliage)
    return mesh

# Prototype 2: Broadleaf Forest Oak (Spreading branching canopy)
def build_photoreal_oak(name, height=14.0, trunk_r=0.55):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    
    # Base trunk
    num_sides = 8
    rings = []
    for h in [0.0, 1.5, 3.5, 5.5]:
        t = h / 5.5
        r = trunk_r * (1.5 if h == 0.0 else (1.0 - t * 0.3))
        ring = []
        for s in range(num_sides):
            ang = (s / num_sides) * math.pi * 2.0
            ring.append(bm.verts.new(Vector((math.cos(ang) * r, math.sin(ang) * r, h))))
        rings.append(ring)
        
    for i in range(len(rings) - 1):
        for s in range(num_sides):
            s_next = (s + 1) % num_sides
            f = bm.faces.new([rings[i][s], rings[i][s_next], rings[i+1][s_next], rings[i+1][s]])
            f.smooth = True
            f.material_index = 0
            
    # Spreading limbs & rounded foliage masses
    branch_positions = [
        Vector((-2.5, -1.8, 8.5)),
        Vector((2.8, -1.2, 9.0)),
        Vector((-1.5, 2.6, 9.5)),
        Vector((2.0, 2.2, 10.0)),
        Vector((0.0, 0.0, 12.5)),
    ]
    
    for bp in branch_positions:
        # Create an icosphere volume for dense leaf clumps
        sub_bm = bmesh.new()
        bmesh.ops.create_icosphere(sub_bm, subdivisions=2, radius=2.6, matrix=Matrix.Translation(bp))
        for f in sub_bm.faces:
            f.smooth = True
            # Copy to main bm
            new_verts = [bm.verts.new(v.co) for v in f.verts]
            nf = bm.faces.new(new_verts)
            nf.smooth = True
            nf.material_index = 1
        sub_bm.free()
        
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_bark)
    mesh.materials.append(mat_foliage)
    return mesh

# Prototype 3: Realistic Forest Fern (Curved fronds radiating outward)
def build_photoreal_fern(name, num_fronds=7, radius=1.1, height=0.75):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for fr in range(num_fronds):
        ang = (fr / num_fronds) * math.pi * 2.0 + random.uniform(-0.15, 0.15)
        # Arching frond spine
        ca = math.cos(ang)
        sa = math.sin(ang)
        
        v_base = bm.verts.new(Vector((0, 0, 0.05)))
        # 4 segments along frond length
        prev_l = v_base
        prev_r = v_base
        for seg in range(1, 5):
            t = seg / 4.0
            r = t * radius
            z = math.sin(t * math.pi * 0.7) * height
            w = math.sin(t * math.pi) * 0.28 # widest in middle
            
            cx = ca * r
            cy = sa * r
            perp_x = -sa * w * 0.5
            perp_y = ca * w * 0.5
            
            vl = bm.verts.new(Vector((cx + perp_x, cy + perp_y, z)))
            vr = bm.verts.new(Vector((cx - perp_x, cy - perp_y, z)))
            
            if seg == 1:
                f = bm.faces.new([v_base, vr, vl])
            else:
                f = bm.faces.new([prev_l, prev_r, vr, vl])
            f.smooth = True
            f.material_index = 0
            prev_l = vl
            prev_r = vr
            
        tip_v = bm.verts.new(Vector((ca * (radius * 1.1), sa * (radius * 1.1), z * 0.7)))
        f_tip = bm.faces.new([prev_l, prev_r, tip_v])
        f_tip.smooth = True
        f_tip.material_index = 0
        
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_fern)
    return mesh

# Prototype 4: Mossy Forest Boulder
def build_mossy_boulder(name, size=1.8):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=size)
    # Deform vertices organically
    for v in bm.verts:
        disp = (math.sin(v.co.x * 2.0) * math.cos(v.co.y * 2.0) + math.sin(v.co.z * 3.0)) * 0.2
        v.co += v.co.normalized() * disp
        # Flatten bottom
        if v.co.z < 0.0:
            v.co.z *= 0.4
    for f in bm.faces:
        f.smooth = True
        f.material_index = 0
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_moss_rock)
    return mesh

# Instantiate prototypes
proto_pine_tall = build_photoreal_pine("Proto_UE5_Pine_Tall", height=22.0, trunk_r=0.55, tiers=8)
proto_pine_med = build_photoreal_pine("Proto_UE5_Pine_Med", height=15.0, trunk_r=0.40, tiers=6)
proto_oak = build_photoreal_oak("Proto_UE5_Oak", height=13.5, trunk_r=0.50)
proto_fern = build_photoreal_fern("Proto_UE5_Fern", num_fronds=8, radius=1.3, height=0.85)
proto_boulder = build_mossy_boulder("Proto_UE5_MossBoulder", size=1.6)

# 3. SELECT PILOT FOREST GROVE: West Forest Grove beside Central Avenue
# Defined region: X: -140 to -35, Y: -340 to -220
print("Selecting and populating Phase 1 Pilot Forest Grove (X: -140 to -35, Y: -340 to -220)...")

# Create dedicated Collection for Phase 1 Forest Quality Test
col_p1 = bpy.data.collections.get("Phase1_Photorealistic_Forest_Test")
if not col_p1:
    col_p1 = bpy.data.collections.new("Phase1_Photorealistic_Forest_Test")
    scene.collection.children.link(col_p1)

# Remove any previous test objects in collection
for obj in list(col_p1.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# Build Forest Grove instances
# 1. Tall Pine Canopy Trees (Majestic forest spine)
pine_coords = [
    # Trunk X, Y, Scale, Yaw
    (-45.0, -250.0, 1.15, 0.4),
    (-58.0, -265.0, 1.25, 1.2),
    (-72.0, -245.0, 1.05, 2.1),
    (-85.0, -270.0, 1.30, 0.8),
    (-95.0, -255.0, 1.10, 3.0),
    (-110.0, -280.0, 1.35, 1.7),
    (-125.0, -260.0, 1.20, 2.5),
    (-65.0, -290.0, 1.20, 0.2),
    (-80.0, -305.0, 1.40, 1.5),
    (-100.0, -320.0, 1.30, 2.8),
    (-120.0, -300.0, 1.15, 0.9),
    (-50.0, -325.0, 1.10, 2.3),
    (-75.0, -335.0, 1.25, 1.1),
]

depsgraph = bpy.context.evaluated_depsgraph_get()

for idx, (px, py, scale, yaw) in enumerate(pine_coords):
    # Raycast onto terrain
    s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((px, py, 200.0)), Vector((0, 0, -1)))
    if s:
        proto = proto_pine_tall if scale >= 1.2 else proto_pine_med
        obj = bpy.data.objects.new(f"UE5_ScotsPine_{idx+1:02d}", proto)
        obj.location = hit_loc
        obj.rotation_euler = Euler((random.uniform(-0.04, 0.04), random.uniform(-0.04, 0.04), yaw), 'XYZ')
        obj.scale = Vector((scale, scale, scale))
        col_p1.objects.link(obj)

# 2. Spreading Forest Oaks (Mid-story canopy & deciduous contrast)
oak_coords = [
    (-52.0, -275.0, 1.05, 1.4),
    (-90.0, -240.0, 1.15, 2.8),
    (-115.0, -275.0, 1.00, 0.5),
    (-85.0, -325.0, 1.10, 2.0),
]

for idx, (ox, oy, scale, yaw) in enumerate(oak_coords):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((ox, oy, 200.0)), Vector((0, 0, -1)))
    if s:
        obj = bpy.data.objects.new(f"UE5_ForestOak_{idx+1:02d}", proto_oak)
        obj.location = hit_loc
        obj.rotation_euler = Euler((0, 0, yaw), 'XYZ')
        obj.scale = Vector((scale, scale, scale))
        col_p1.objects.link(obj)

# 3. Dense Woodland Ferns & Understory (Multi-layered forest floor)
fern_obj_data = proto_fern
fern_count = 0
for fx in range(-130, -38, 5):
    for fy in range(-335, -230, 5):
        jx = fx + random.uniform(-2.2, 2.2)
        jy = fy + random.uniform(-2.2, 2.2)
        s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((jx, jy, 200.0)), Vector((0, 0, -1)))
        if s and hit_norm.z > 0.7:
            fern_count += 1
            f_obj = bpy.data.objects.new(f"UE5_Fern_{fern_count:03d}", fern_obj_data)
            f_obj.location = hit_loc
            f_scale = random.uniform(0.75, 1.45)
            f_obj.scale = Vector((f_scale, f_scale, f_scale))
            f_obj.rotation_euler = Euler((0, 0, random.uniform(0, math.pi * 2.0)), 'XYZ')
            col_p1.objects.link(f_obj)

# 4. Mossy Boulders nestled into forest soil
boulder_coords = [
    (-48.0, -260.0, 1.4),
    (-68.0, -280.0, 1.8),
    (-88.0, -295.0, 1.5),
    (-105.0, -315.0, 2.1),
    (-75.0, -250.0, 1.2),
    (-118.0, -265.0, 1.6),
]

for idx, (bx, by, b_scale) in enumerate(boulder_coords):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((bx, by, 200.0)), Vector((0, 0, -1)))
    if s:
        b_obj = bpy.data.objects.new(f"UE5_MossBoulder_{idx+1:02d}", proto_boulder)
        # Sunk 0.3m into ground for natural contact
        b_obj.location = hit_loc - Vector((0, 0, 0.3))
        b_obj.scale = Vector((b_scale, b_scale, b_scale * 0.8))
        b_obj.rotation_euler = Euler((random.uniform(0, 0.5), random.uniform(0, 0.5), random.uniform(0, 6.28)), 'XYZ')
        col_p1.objects.link(b_obj)

print(f"Placed {len(pine_coords)} Scots Pines, {len(oak_coords)} Oaks, {fern_count} Ferns, {len(boulder_coords)} Boulders in test grove.")

# 4. LIGHTING & CAMERA SETUP FOR CINEMATIC UNREAL ENGINE 5 TEST VIEWS
print("Configuring cinematic Unreal Engine 5 golden sunrise lighting and camera views...")

# Directional Sun (Golden Sunrise)
sun = bpy.data.objects.get("Sun_Golden_Hour")
if sun and sun.data:
    sun.data.energy = 9.5
    sun.data.color = (1.0, 0.92, 0.80) # Warm morning gold
    sun.location = Vector((-280.0, -420.0, 380.0))
    sun.rotation_euler = (math.radians(52.0), math.radians(12.0), math.radians(40.0))

# Ambient Skylight fill
sky = bpy.data.objects.get("Sky_Fill")
if sky and sky.data:
    sky.data.energy = 3.2
    sky.data.color = (0.70, 0.85, 1.0) # Atmospheric blue sky fill

# Enable AgX Punchy for rich cinematic dynamic range
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Punchy'
except Exception:
    pass

# Ensure Camera exists
cam = bpy.data.objects.get("Render_Camera")
if not cam:
    cam_data = bpy.data.cameras.new("Render_Camera")
    cam = bpy.data.objects.new("Render_Camera", cam_data)
    scene.collection.objects.link(cam)

cam.data.clip_end = 4000.0
scene.camera = cam

# Set render settings (1920x1080)
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.engine = 'BLENDER_EEVEE'

def aim_camera(cam_obj, target_pt):
    direction = target_pt - cam_obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()

# VIEW 1: Eye-Level Forest Floor & Tree Trunks (Close-up detail showing bark, needles, ferns, moss, soil, shadows)
cam.location = Vector((-55.0, -295.0, 48.5))
aim_camera(cam, Vector((-80.0, -270.0, 52.0)))
cam.data.lens = 32.0
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_floor_closeup.png"
print("Rendering View 1: Forest Floor Close-up...")
bpy.ops.render.render(write_still=True)

# VIEW 2: Medium Forest Grove with Sunbeams & Canopy (Looking into the dense forest grove under the morning sun)
cam.location = Vector((-38.0, -325.0, 47.0))
aim_camera(cam, Vector((-85.0, -275.0, 56.0)))
cam.data.lens = 28.0
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_canopy_sunbeams.png"
print("Rendering View 2: Forest Canopy & Sunbeams...")
bpy.ops.render.render(write_still=True)

# VIEW 3: Context View from Central Avenue (Showing seamless transition from Avenue to the Realistic Forest)
cam.location = Vector((0.0, -330.0, 45.0))
aim_camera(cam, Vector((-65.0, -275.0, 50.0)))
cam.data.lens = 35.0
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_avenue_context.png"
print("Rendering View 3: Avenue Context View...")
bpy.ops.render.render(write_still=True)

# Save incremental version
bpy.ops.wm.save_as_mainfile(filepath="public/models/astra_ue5_phase1_forest_test.blend")
print(">>> PHASE 1 SAVED TO public/models/astra_ue5_phase1_forest_test.blend <<<")
