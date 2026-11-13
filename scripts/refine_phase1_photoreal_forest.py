import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
import math
import random

print(">>> REFINING PHASE 1: HIGH-FIDELITY PHOTOREALISTIC FOREST GROVE <<<")
random.seed(42)

scene = bpy.context.scene
terrain = bpy.data.objects.get("Concept_Continent_Mesh")

# 1. REMOVE OLD BLOCKOUT TREES SPECIFICALLY FROM PHASE 1 TEST ZONE
# Zone: X: -145 to -30, Y: -345 to -215
batches = ["Batch_Foliage_Alpine_Pine", "Batch_Foliage_Cloud_Oak", "Batch_Foliage_Golden_Birch", "Batch_Foliage_Sakura_Blossom"]
for b_name in batches:
    obj = bpy.data.objects.get(b_name)
    if obj:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        # Find faces with centers in test zone
        faces_to_remove = []
        for f in bm.faces:
            c = f.calc_center_median()
            if -145 <= c.x <= -30 and -345 <= c.y <= -215:
                faces_to_remove.append(f)
        if faces_to_remove:
            bmesh.ops.delete(bm, geom=faces_to_remove, context='FACES')
            bm.to_mesh(obj.data)
            obj.data.update()
            print(f"Removed {len(faces_to_remove)} old blockout faces from {b_name} in test zone.")
        bm.free()

# 2. CREATE PHOTOREALISTIC PBR MATERIALS
def create_pbr_mat(name, base_col, roughness=0.7, sss=0.0, bump_strength=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = base_col
    bsdf.inputs['Roughness'].default_value = roughness
    if sss > 0:
        if 'Subsurface Weight' in bsdf.inputs:
            bsdf.inputs['Subsurface Weight'].default_value = sss
            bsdf.inputs['Subsurface Radius'].default_value = (0.4, 0.6, 0.2)
        elif 'Subsurface' in bsdf.inputs:
            bsdf.inputs['Subsurface'].default_value = sss
    
    # Procedural organic noise for natural detail
    tex_noise = nodes.new('ShaderNodeTexNoise')
    tex_noise.inputs['Scale'].default_value = 35.0
    tex_noise.inputs['Detail'].default_value = 4.0
    
    cramp = nodes.new('ShaderNodeValToRGB')
    # Darken and lighten base color slightly
    c1 = (base_col[0] * 0.75, base_col[1] * 0.75, base_col[2] * 0.75, 1.0)
    c2 = (min(1.0, base_col[0] * 1.25), min(1.0, base_col[1] * 1.25), min(1.0, base_col[2] * 1.25), 1.0)
    cramp.color_ramp.elements[0].color = c1
    cramp.color_ramp.elements[1].color = c2
    mat.node_tree.links.new(tex_noise.outputs['Fac'], cramp.inputs['Fac'])
    mat.node_tree.links.new(cramp.outputs['Color'], bsdf.inputs['Base Color'])
    
    if bump_strength > 0:
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = bump_strength
        mat.node_tree.links.new(tex_noise.outputs['Fac'], bump.inputs['Height'])
        mat.node_tree.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
        
    mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat

mat_scots_bark = create_pbr_mat("M_Scots_Bark", (0.15, 0.10, 0.07, 1.0), roughness=0.88, bump_strength=0.55)
mat_pine_needle = create_pbr_mat("M_Pine_Needle_Photoreal", (0.09, 0.26, 0.11, 1.0), roughness=0.42, sss=0.45)
mat_oak_bark = create_pbr_mat("M_Oak_Bark", (0.18, 0.14, 0.10, 1.0), roughness=0.85, bump_strength=0.45)
mat_oak_leaf = create_pbr_mat("M_Oak_Leaf_Photoreal", (0.16, 0.38, 0.08, 1.0), roughness=0.38, sss=0.50)
mat_fern_leaf = create_pbr_mat("M_Fern_Photoreal", (0.14, 0.35, 0.07, 1.0), roughness=0.35, sss=0.45)
mat_moss_boulder = create_pbr_mat("M_Moss_Boulder", (0.22, 0.22, 0.18, 1.0), roughness=0.75, bump_strength=0.35)

# 3. BUILD DETAILED HIGH-FIDELITY BOTANICAL ASSETS
print("Generating high-fidelity Scots Pine with multi-tier branchlets and needles...")

# Scots Pine: Natural curved trunk + wood branches + dense needle clusters
def build_detailed_scots_pine(name, height=20.0, trunk_r=0.48):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    
    # 1. Main Trunk
    segs = 12
    rings = 14
    trunk_rings = []
    for r_idx in range(rings + 1):
        t = r_idx / rings
        z = t * height
        lean_x = math.sin(t * math.pi * 0.7) * 0.6
        lean_y = math.cos(t * math.pi * 0.5) * 0.4
        flare = 1.7 if t < 0.06 else (1.0 - t * 0.88)
        radius = max(0.06, trunk_r * flare)
        
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0
            vx = lean_x + math.cos(ang) * radius
            vy = lean_y + math.sin(ang) * radius
            ring.append(bm.verts.new(Vector((vx, vy, z))))
        trunk_rings.append(ring)
        
    for r_idx in range(rings):
        r1 = trunk_rings[r_idx]
        r2 = trunk_rings[r_idx + 1]
        for s in range(segs):
            s_next = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[s_next], r2[s_next], r2[s]])
            f.smooth = True
            f.material_index = 0
            
    # Cap tip
    tip_v = bm.verts.new(Vector((lean_x, lean_y, height + 0.2)))
    for s in range(segs):
        s_next = (s + 1) % segs
        f = bm.faces.new([trunk_rings[-1][s], trunk_rings[-1][s_next], tip_v])
        f.smooth = True
        f.material_index = 0
        
    # 2. Branches & Dense Needle Fans
    # 6 tiers of branches
    for tier in range(7):
        tier_t = (tier + 1) / 8.0 # 0.12 to 0.88
        tier_z = height * (0.28 + tier_t * 0.68)
        tier_spread = (1.0 - tier_t * 0.6) * 3.8
        num_branches = 5 + int((1.0 - tier_t) * 3)
        
        for b in range(num_branches):
            b_ang = (b / num_branches) * math.pi * 2.0 + (tier * 0.85) + random.uniform(-0.1, 0.1)
            ca = math.cos(b_ang)
            sa = math.sin(b_ang)
            
            # Branch start at trunk
            b_start = Vector((ca * trunk_r * 0.6, sa * trunk_r * 0.6, tier_z))
            # Branch reach
            b_reach = Vector((ca * tier_spread, sa * tier_spread, tier_z - tier_spread * 0.22))
            
            # Create branch wood segment (slender tube)
            bw_r = 0.08 * (1.0 - tier_t * 0.5)
            # 2 branch segment points
            b_mid = b_start * 0.4 + b_reach * 0.6 + Vector((0, 0, 0.1))
            
            # Wood cylinder
            w_pts = [b_start, b_mid, b_reach]
            prev_w_ring = []
            for wp_idx, wp in enumerate(w_pts):
                w_ring = []
                for ws in range(5):
                    w_ang = (ws / 5.0) * math.pi * 2.0
                    w_rad = bw_r * (1.0 - wp_idx * 0.35)
                    wx = wp.x + math.sin(w_ang) * w_rad
                    wy = wp.y - math.cos(w_ang) * w_rad
                    w_ring.append(bm.verts.new(Vector((wx, wy, wp.z))))
                if prev_w_ring:
                    for ws in range(5):
                        ws_n = (ws + 1) % 5
                        f = bm.faces.new([prev_w_ring[ws], prev_w_ring[ws_n], w_ring[ws_n], w_ring[ws]])
                        f.smooth = True
                        f.material_index = 0
                prev_w_ring = w_ring
                
            # Needle Fan Clusters along the branch (3 dense needle fans per branch)
            for nf_idx in [0.55, 0.8, 1.0]:
                nf_center = b_start * (1.0 - nf_idx) + b_reach * nf_idx
                nf_size = tier_spread * 0.38 * (1.2 - nf_idx * 0.3)
                
                # Multi-plane crossed conifer needle pads (4 overlapping layers for dense look)
                for pad_rot in [-0.4, -0.15, 0.15, 0.4]:
                    p_ang = b_ang + pad_rot
                    p_dir = Vector((math.cos(p_ang), math.sin(p_ang), -0.12)).normalized()
                    p_side = Vector((-math.sin(p_ang), math.cos(p_ang), 0.0)).normalized()
                    
                    v_p0 = bm.verts.new(nf_center - p_side * nf_size * 0.45)
                    v_p1 = bm.verts.new(nf_center + p_side * nf_size * 0.45)
                    v_p2 = bm.verts.new(nf_center + p_dir * nf_size * 0.85 + p_side * nf_size * 0.25)
                    v_p3 = bm.verts.new(nf_center + p_dir * nf_size * 0.85 - p_side * nf_size * 0.25)
                    v_p4 = bm.verts.new(nf_center + p_dir * nf_size * 1.15)
                    
                    f1 = bm.faces.new([v_p0, v_p1, v_p2, v_p3])
                    f2 = bm.faces.new([v_p3, v_p2, v_p4])
                    f1.smooth = True
                    f2.smooth = True
                    f1.material_index = 1
                    f2.material_index = 1
                    
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_scots_bark)
    mesh.materials.append(mat_pine_needle)
    return mesh

# Detailed Woodland Fern
def build_detailed_fern(name, num_fronds=9, radius=1.4, height=0.85):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for fr in range(num_fronds):
        ang = (fr / num_fronds) * math.pi * 2.0 + random.uniform(-0.1, 0.1)
        ca = math.cos(ang)
        sa = math.sin(ang)
        
        # Arching frond with serrated leaflet pairs
        v_prev_l = bm.verts.new(Vector((0, 0, 0.05)))
        v_prev_r = v_prev_l
        
        segs = 6
        for s in range(1, segs + 1):
            t = s / segs
            r = t * radius
            z = math.sin(t * math.pi * 0.65) * height
            w = math.sin(t * math.pi) * 0.35 # widest in middle
            
            cx = ca * r
            cy = sa * r
            perp_x = -sa * w * 0.5
            perp_y = ca * w * 0.5
            
            vl = bm.verts.new(Vector((cx + perp_x, cy + perp_y, z)))
            vr = bm.verts.new(Vector((cx - perp_x, cy - perp_y, z)))
            
            if s == 1:
                f = bm.faces.new([v_prev_l, vr, vl])
            else:
                f = bm.faces.new([v_prev_l, v_prev_r, vr, vl])
            f.smooth = True
            f.material_index = 0
            v_prev_l = vl
            v_prev_r = vr
            
        tip = bm.verts.new(Vector((ca * (radius * 1.08), sa * (radius * 1.08), z * 0.75)))
        f_tip = bm.faces.new([v_prev_l, v_prev_r, tip])
        f_tip.smooth = True
        f_tip.material_index = 0
        
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_fern_leaf)
    return mesh

# Mossy Forest Boulder
def build_moss_boulder(name, radius=1.8):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    for v in bm.verts:
        # Organic rock facets
        disp = (math.sin(v.co.x * 2.5) * math.cos(v.co.y * 2.0) + math.cos(v.co.z * 2.5)) * 0.22
        v.co += v.co.normalized() * disp
        if v.co.z < 0:
            v.co.z *= 0.35
    for f in bm.faces:
        f.smooth = True
        f.material_index = 0
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_moss_boulder)
    return mesh

proto_pine_hero_tall = build_detailed_scots_pine("Proto_ScotsPine_Hero_Tall", height=22.0, trunk_r=0.52)
proto_pine_hero_med = build_detailed_scots_pine("Proto_ScotsPine_Hero_Med", height=16.0, trunk_r=0.42)
proto_fern_hero = build_detailed_fern("Proto_Fern_Hero", num_fronds=10, radius=1.5, height=0.9)
proto_boulder_hero = build_moss_boulder("Proto_Boulder_Hero", radius=1.8)

# 4. POPULATE PHASE 1 TEST GROVE
col_p1 = bpy.data.collections.get("Phase1_Photorealistic_Forest_Test")
if not col_p1:
    col_p1 = bpy.data.collections.new("Phase1_Photorealistic_Forest_Test")
    scene.collection.children.link(col_p1)

# Clear existing objects in col_p1
for o in list(col_p1.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# Pine placements in test grove
pines = [
    # (x, y, scale, yaw)
    (-42.0, -245.0, 1.25, 0.4),
    (-55.0, -260.0, 1.35, 1.2),
    (-68.0, -240.0, 1.15, 2.1),
    (-82.0, -265.0, 1.40, 0.8),
    (-92.0, -250.0, 1.20, 3.0),
    (-108.0, -275.0, 1.45, 1.7),
    (-122.0, -255.0, 1.30, 2.5),
    (-62.0, -285.0, 1.30, 0.2),
    (-78.0, -300.0, 1.50, 1.5),
    (-96.0, -315.0, 1.35, 2.8),
    (-116.0, -295.0, 1.25, 0.9),
    (-48.0, -320.0, 1.20, 2.3),
    (-72.0, -330.0, 1.35, 1.1),
    (-60.0, -310.0, 1.10, 0.6),
    (-88.0, -285.0, 1.40, 1.9),
]

depsgraph = bpy.context.evaluated_depsgraph_get()

for idx, (px, py, scale, yaw) in enumerate(pines):
    s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((px, py, 200.0)), Vector((0, 0, -1)))
    if s:
        proto = proto_pine_hero_tall if scale >= 1.3 else proto_pine_hero_med
        obj = bpy.data.objects.new(f"Hero_ScotsPine_{idx+1:02d}", proto)
        obj.location = hit_loc
        obj.rotation_euler = Euler((random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03), yaw), 'XYZ')
        obj.scale = Vector((scale, scale, scale))
        col_p1.objects.link(obj)

# Boulders
boulders = [
    (-46.0, -252.0, 1.6),
    (-65.0, -275.0, 2.0),
    (-84.0, -290.0, 1.7),
    (-102.0, -310.0, 2.2),
    (-72.0, -245.0, 1.4),
    (-115.0, -260.0, 1.8),
    (-58.0, -305.0, 1.5),
]

for idx, (bx, by, b_scale) in enumerate(boulders):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((bx, by, 200.0)), Vector((0, 0, -1)))
    if s:
        b_obj = bpy.data.objects.new(f"Hero_MossBoulder_{idx+1:02d}", proto_boulder_hero)
        b_obj.location = hit_loc - Vector((0, 0, 0.4))
        b_obj.scale = Vector((b_scale, b_scale, b_scale * 0.85))
        b_obj.rotation_euler = Euler((0.2, 0.1, random.uniform(0, 6.28)), 'XYZ')
        col_p1.objects.link(b_obj)

# Ferns understory
fern_count = 0
for fx in range(-125, -35, 6):
    for fy in range(-330, -225, 6):
        jx = fx + random.uniform(-2.5, 2.5)
        jy = fy + random.uniform(-2.5, 2.5)
        s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((jx, jy, 200.0)), Vector((0, 0, -1)))
        if s and hit_norm.z > 0.65:
            fern_count += 1
            f_obj = bpy.data.objects.new(f"Hero_Fern_{fern_count:03d}", proto_fern_hero)
            f_obj.location = hit_loc
            f_scale = random.uniform(0.85, 1.5)
            f_obj.scale = Vector((f_scale, f_scale, f_scale))
            f_obj.rotation_euler = Euler((0, 0, random.uniform(0, math.pi * 2.0)), 'XYZ')
            col_p1.objects.link(f_obj)

print(f"Populated grove with {len(pines)} Hero Scots Pines, {len(boulders)} Mossy Boulders, {fern_count} Woodland Ferns.")

# 5. CINEMATIC LIGHTING & PROPER ELEVATION CAMERAS
print("Setting up cinematic sunrise lighting and camera shots...")
sun = bpy.data.objects.get("Sun_Golden_Hour")
if sun and sun.data:
    sun.data.energy = 11.0
    sun.data.color = (1.0, 0.91, 0.76) # Rich golden morning sun
    sun.location = Vector((-320.0, -450.0, 420.0))
    sun.rotation_euler = (math.radians(48.0), math.radians(14.0), math.radians(38.0))

sky = bpy.data.objects.get("Sky_Fill")
if sky and sky.data:
    sky.data.energy = 3.6
    sky.data.color = (0.68, 0.84, 1.0)

cam = bpy.data.objects.get("Render_Camera")
if not cam:
    cam_data = bpy.data.cameras.new("Render_Camera")
    cam = bpy.data.objects.new("Render_Camera", cam_data)
    scene.collection.objects.link(cam)

cam.data.clip_end = 4000.0
cam.data.clip_start = 0.2
scene.camera = cam
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.engine = 'BLENDER_EEVEE'

def get_z(x, y):
    s, loc, _, _ = terrain.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
    return loc.z if s else 52.0

def setup_cam(cam_obj, eye_xy, eye_h, target_xy, target_h, lens=32.0):
    cam_z = get_z(eye_xy[0], eye_xy[1]) + eye_h
    tgt_z = get_z(target_xy[0], target_xy[1]) + target_h
    c_pos = Vector((eye_xy[0], eye_xy[1], cam_z))
    t_pos = Vector((target_xy[0], target_xy[1], tgt_z))
    cam_obj.location = c_pos
    direction = t_pos - c_pos
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam_obj.data.lens = lens

# SHOT 1: Close-up eye-level Hero View into Forest Grove (showing bark detail, needle foliage, ferns, moss boulder, morning shadows)
setup_cam(cam, eye_xy=(-48.0, -280.0), eye_h=2.2, target_xy=(-78.0, -260.0), target_h=4.5, lens=30.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_hero_view.png"
print(f"Rendering Shot 1 at {cam.location}...")
bpy.ops.render.render(write_still=True)

# SHOT 2: Forest Canopy with Golden Sunrise Sunbeams
setup_cam(cam, eye_xy=(-62.0, -305.0), eye_h=3.5, target_xy=(-80.0, -265.0), target_h=12.0, lens=26.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_canopy_sunbeams.png"
print(f"Rendering Shot 2 at {cam.location}...")
bpy.ops.render.render(write_still=True)

# SHOT 3: Avenue to Forest Transition Context View
setup_cam(cam, eye_xy=(-12.0, -315.0), eye_h=4.0, target_xy=(-68.0, -265.0), target_h=6.0, lens=36.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_avenue_context.png"
print(f"Rendering Shot 3 at {cam.location}...")
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath="public/models/astra_ue5_phase1_forest_test.blend")
print(">>> REFINED PHASE 1 FOREST TEST COMPLETE & SAVED! <<<")
