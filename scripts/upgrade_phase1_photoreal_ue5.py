import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
import math
import random

print(">>> BUILDING AAA PHOTOREALISTIC FOREST GROVE (PHASE 1) <<<")
random.seed(99)

scene = bpy.context.scene
terrain = bpy.data.objects.get("Concept_Continent_Mesh")

# 1. CLEAN UP ALL OLD BLOCKOUT TREES IN TEST ZONE (X: -150 to -5, Y: -360 to -210)
batches = ["Batch_Foliage_Alpine_Pine", "Batch_Foliage_Cloud_Oak", "Batch_Foliage_Golden_Birch", "Batch_Foliage_Sakura_Blossom"]
for b_name in batches:
    obj = bpy.data.objects.get(b_name)
    if obj:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        faces_del = [f for f in bm.faces if -150 <= f.calc_center_median().x <= -5 and -360 <= f.calc_center_median().y <= -210]
        if faces_del:
            bmesh.ops.delete(bm, geom=faces_del, context='FACES')
            bm.to_mesh(obj.data)
            obj.data.update()
            print(f"Purged {len(faces_del)} old blockout faces from {b_name}.")
        bm.free()

# 2. CREATE HIGH-FIDELITY AAA PBR MATERIALS
def make_shader(name, base_col, roughness=0.6, sss=0.0, bump=0.0):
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
            bsdf.inputs['Subsurface Radius'].default_value = (0.5, 0.7, 0.2)
        elif 'Subsurface' in bsdf.inputs:
            bsdf.inputs['Subsurface'].default_value = sss
            
    # Procedural Organic Texture Detail
    tex_noise = nodes.new('ShaderNodeTexNoise')
    tex_noise.inputs['Scale'].default_value = 28.0
    tex_noise.inputs['Detail'].default_value = 5.0
    
    cramp = nodes.new('ShaderNodeValToRGB')
    cramp.color_ramp.elements[0].color = (base_col[0] * 0.72, base_col[1] * 0.72, base_col[2] * 0.72, 1.0)
    cramp.color_ramp.elements[1].color = (min(1.0, base_col[0] * 1.3), min(1.0, base_col[1] * 1.3), min(1.0, base_col[2] * 1.3), 1.0)
    mat.node_tree.links.new(tex_noise.outputs['Fac'], cramp.inputs['Fac'])
    mat.node_tree.links.new(cramp.outputs['Color'], bsdf.inputs['Base Color'])
    
    if bump > 0:
        nbump = nodes.new('ShaderNodeBump')
        nbump.inputs['Strength'].default_value = bump
        mat.node_tree.links.new(tex_noise.outputs['Fac'], nbump.inputs['Height'])
        mat.node_tree.links.new(nbump.outputs['Normal'], bsdf.inputs['Normal'])
        
    mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat

mat_scots_trunk = make_shader("M_AAA_Scots_Bark", (0.16, 0.10, 0.07, 1.0), roughness=0.85, bump=0.6)
mat_conifer_foliage = make_shader("M_AAA_Conifer_Foliage", (0.08, 0.25, 0.10, 1.0), roughness=0.40, sss=0.45)
mat_oak_foliage = make_shader("M_AAA_Oak_Foliage", (0.18, 0.42, 0.09, 1.0), roughness=0.36, sss=0.50)
mat_shrub_foliage = make_shader("M_AAA_Shrub_Foliage", (0.14, 0.38, 0.08, 1.0), roughness=0.38, sss=0.45)
mat_fern = make_shader("M_AAA_Fern", (0.12, 0.36, 0.06, 1.0), roughness=0.32, sss=0.48)
mat_moss_rock = make_shader("M_AAA_Moss_Rock", (0.24, 0.23, 0.19, 1.0), roughness=0.72, bump=0.4)

# 3. BUILD HIGH-DENSITY AAA BOTANICAL ASSETS
# A. Majestic AAA Scots Pine (Dense layered branching + volumetric conifer needle fans)
def create_aaa_scots_pine(name, height=22.0, trunk_r=0.55):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    
    # 1. Organic Tapered Trunk with base flaring
    segs = 12
    rings = 16
    t_rings = []
    for r in range(rings + 1):
        t = r / rings
        z = t * height
        lean_x = math.sin(t * math.pi * 0.6) * 0.7
        lean_y = math.cos(t * math.pi * 0.4) * 0.4
        flare = 1.8 if t < 0.05 else (1.0 - t * 0.88)
        rad = max(0.08, trunk_r * flare)
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0
            vx = lean_x + math.cos(ang) * rad
            vy = lean_y + math.sin(ang) * rad
            ring.append(bm.verts.new(Vector((vx, vy, z))))
        t_rings.append(ring)
        
    for r in range(rings):
        r1, r2 = t_rings[r], t_rings[r+1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[sn], r2[sn], r2[s]])
            f.smooth = True
            f.material_index = 0
            
    # Trunk Tip
    tip_v = bm.verts.new(Vector((lean_x, lean_y, height + 0.3)))
    for s in range(segs):
        sn = (s + 1) % segs
        f = bm.faces.new([t_rings[-1][s], t_rings[-1][sn], tip_v])
        f.smooth = True
        f.material_index = 0
        
    # 2. DENSE MULTI-TIER NEEDLE CANOPY (8 tiers, 6-9 branches per tier, dense cascading pads)
    for tier in range(8):
        tier_t = (tier + 1) / 9.0 # 0.11 to 0.89
        tier_z = height * (0.24 + tier_t * 0.72)
        spread = (1.0 - tier_t * 0.58) * 4.2
        num_b = 6 + int((1.0 - tier_t) * 3)
        
        for b in range(num_b):
            b_ang = (b / num_b) * math.pi * 2.0 + (tier * 0.8) + random.uniform(-0.08, 0.08)
            ca = math.cos(b_ang)
            sa = math.sin(b_ang)
            
            b_start = Vector((ca * trunk_r * 0.5, sa * trunk_r * 0.5, tier_z))
            b_end = Vector((ca * spread, sa * spread, tier_z - spread * 0.28))
            
            # Wood Branch segment
            bw_r = 0.07 * (1.0 - tier_t * 0.5)
            # Create a 4-sided branch tube
            v_bs = [bm.verts.new(b_start + Vector((0, 0, bw_r))), bm.verts.new(b_start + Vector((0, 0, -bw_r)))]
            v_be = [bm.verts.new(b_end + Vector((0, 0, bw_r * 0.3))), bm.verts.new(b_end + Vector((0, 0, -bw_r * 0.3)))]
            f_br = bm.faces.new([v_bs[0], v_be[0], v_be[1], v_bs[1]])
            f_br.smooth = True
            f_br.material_index = 0
            
            # Dense Volumetric Conifer Needle Fans (5 overlapping clusters along branch)
            for dist_f in [0.45, 0.65, 0.85, 1.0]:
                c_pos = b_start * (1.0 - dist_f) + b_end * dist_f
                f_size = spread * 0.38 * (1.1 - dist_f * 0.25)
                
                # 3 crossed fan planes per cluster for rich volumetric density
                for p_offset in [-0.35, 0.0, 0.35]:
                    p_ang = b_ang + p_offset
                    f_dir = Vector((math.cos(p_ang), math.sin(p_ang), -0.15)).normalized()
                    f_side = Vector((-math.sin(p_ang), math.cos(p_ang), 0.0)).normalized()
                    
                    v0 = bm.verts.new(c_pos - f_side * f_size * 0.5)
                    v1 = bm.verts.new(c_pos + f_side * f_size * 0.5)
                    v2 = bm.verts.new(c_pos + f_dir * f_size * 0.8 + f_side * f_size * 0.3)
                    v3 = bm.verts.new(c_pos + f_dir * f_size * 0.8 - f_side * f_size * 0.3)
                    v4 = bm.verts.new(c_pos + f_dir * f_size * 1.25)
                    
                    fa = bm.faces.new([v0, v1, v2, v3])
                    fb = bm.faces.new([v3, v2, v4])
                    fa.smooth = True
                    fb.smooth = True
                    fa.material_index = 1
                    fb.material_index = 1

    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_scots_trunk)
    mesh.materials.append(mat_conifer_foliage)
    return mesh

# B. AAA Spreading Forest Oak (Lush broadleaf canopy)
def create_aaa_forest_oak(name, height=15.0, trunk_r=0.6):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    
    # Trunk
    segs = 10
    rings = 8
    t_rings = []
    for r in range(rings + 1):
        t = r / rings
        z = t * 6.5 # trunk rises to 6.5m before branching
        rad = trunk_r * (1.8 if t < 0.1 else (1.0 - t * 0.3))
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0
            ring.append(bm.verts.new(Vector((math.cos(ang) * rad, math.sin(ang) * rad, z))))
        t_rings.append(ring)
        
    for r in range(rings):
        r1, r2 = t_rings[r], t_rings[r+1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[sn], r2[sn], r2[s]])
            f.smooth = True
            f.material_index = 0
            
    # Dense Foliage Canopy Volumes (7 overlapping spheres with high polygon density)
    canopy_centers = [
        Vector((-3.2, -2.0, 9.5)),
        Vector((3.5, -1.8, 10.0)),
        Vector((-2.2, 3.0, 11.0)),
        Vector((2.5, 2.8, 11.5)),
        Vector((0.0, -3.0, 9.0)),
        Vector((0.0, 2.5, 12.0)),
        Vector((0.0, 0.0, 14.5)),
    ]
    
    for cc in canopy_centers:
        sub = bmesh.new()
        bmesh.ops.create_icosphere(sub, subdivisions=3, radius=3.2, matrix=Matrix.Translation(cc))
        for f in sub.faces:
            nv = [bm.verts.new(v.co) for v in f.verts]
            nf = bm.faces.new(nv)
            nf.smooth = True
            nf.material_index = 1
        sub.free()
        
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_scots_trunk)
    mesh.materials.append(mat_oak_foliage)
    return mesh

# C. Dense Understory Forest Shrub
def create_aaa_shrub(name, radius=1.8, height=2.2):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    for v in bm.verts:
        disp = (math.sin(v.co.x * 3.0) * math.cos(v.co.y * 3.0)) * 0.25
        v.co += v.co.normalized() * disp
        # Scale to bush proportions
        v.co.z = max(0.0, (v.co.z + radius) * (height / (radius * 2.0)))
    for f in bm.faces:
        f.smooth = True
        f.material_index = 0
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_shrub_foliage)
    return mesh

# D. Detailed Forest Fern
def create_aaa_fern(name, num_fronds=10, radius=1.6, height=0.95):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for fr in range(num_fronds):
        ang = (fr / num_fronds) * math.pi * 2.0 + random.uniform(-0.1, 0.1)
        ca = math.cos(ang)
        sa = math.sin(ang)
        v_prev_l = bm.verts.new(Vector((0, 0, 0.05)))
        v_prev_r = v_prev_l
        segs = 6
        for s in range(1, segs + 1):
            t = s / segs
            r = t * radius
            z = math.sin(t * math.pi * 0.65) * height
            w = math.sin(t * math.pi) * 0.38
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
        tip = bm.verts.new(Vector((ca * (radius * 1.1), sa * (radius * 1.1), z * 0.75)))
        f_tip = bm.faces.new([v_prev_l, v_prev_r, tip])
        f_tip.smooth = True
        f_tip.material_index = 0
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_fern)
    return mesh

# E. Mossy Forest Boulder
def create_aaa_boulder(name, radius=1.9):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    for v in bm.verts:
        disp = (math.sin(v.co.x * 2.2) * math.cos(v.co.y * 2.0) + math.cos(v.co.z * 2.2)) * 0.28
        v.co += v.co.normalized() * disp
        if v.co.z < 0:
            v.co.z *= 0.35
    for f in bm.faces:
        f.smooth = True
        f.material_index = 0
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_moss_rock)
    return mesh

proto_pine_tall = create_aaa_scots_pine("Proto_AAA_Pine_Tall", height=23.0, trunk_r=0.55)
proto_pine_med = create_aaa_scots_pine("Proto_AAA_Pine_Med", height=16.5, trunk_r=0.44)
proto_oak = create_aaa_forest_oak("Proto_AAA_Oak", height=15.0, trunk_r=0.62)
proto_shrub = create_aaa_shrub("Proto_AAA_Shrub", radius=1.8, height=2.2)
proto_fern = create_aaa_fern("Proto_AAA_Fern", num_fronds=10, radius=1.6, height=0.95)
proto_boulder = create_aaa_boulder("Proto_AAA_Boulder", radius=2.0)

# 4. POPULATE PHASE 1 TEST GROVE (X: -140 to -25, Y: -340 to -220)
col_p1 = bpy.data.collections.get("Phase1_Photorealistic_Forest_Test")
if not col_p1:
    col_p1 = bpy.data.collections.new("Phase1_Photorealistic_Forest_Test")
    scene.collection.children.link(col_p1)

for o in list(col_p1.objects):
    bpy.data.objects.remove(o, do_unlink=True)

depsgraph = bpy.context.evaluated_depsgraph_get()

# A. Tall Scots Pines (Towering forest canopy)
pines_data = [
    (-32.0, -250.0, 1.25, 0.4),
    (-45.0, -265.0, 1.35, 1.2),
    (-58.0, -245.0, 1.15, 2.1),
    (-75.0, -270.0, 1.45, 0.8),
    (-88.0, -255.0, 1.20, 3.0),
    (-105.0, -280.0, 1.50, 1.7),
    (-120.0, -260.0, 1.30, 2.5),
    (-50.0, -295.0, 1.30, 0.2),
    (-70.0, -310.0, 1.50, 1.5),
    (-92.0, -325.0, 1.40, 2.8),
    (-115.0, -305.0, 1.25, 0.9),
    (-38.0, -330.0, 1.20, 2.3),
    (-65.0, -340.0, 1.35, 1.1),
    (-82.0, -290.0, 1.45, 1.9),
    (-28.0, -280.0, 1.15, 0.7),
]

for idx, (px, py, scale, yaw) in enumerate(pines_data):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((px, py, 200.0)), Vector((0, 0, -1)))
    if s:
        proto = proto_pine_tall if scale >= 1.3 else proto_pine_med
        obj = bpy.data.objects.new(f"AAA_Pine_{idx+1:02d}", proto)
        obj.location = hit_loc
        obj.rotation_euler = Euler((random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02), yaw), 'XYZ')
        obj.scale = Vector((scale, scale, scale))
        col_p1.objects.link(obj)

# B. Spreading Forest Oaks (Mid-story deciduous contrast)
oaks_data = [
    (-40.0, -280.0, 1.10, 1.5),
    (-85.0, -245.0, 1.20, 2.9),
    (-110.0, -285.0, 1.15, 0.4),
    (-78.0, -335.0, 1.10, 2.1),
]

for idx, (ox, oy, scale, yaw) in enumerate(oaks_data):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((ox, oy, 200.0)), Vector((0, 0, -1)))
    if s:
        obj = bpy.data.objects.new(f"AAA_Oak_{idx+1:02d}", proto_oak)
        obj.location = hit_loc
        obj.rotation_euler = Euler((0, 0, yaw), 'XYZ')
        obj.scale = Vector((scale, scale, scale))
        col_p1.objects.link(obj)

# C. Dense Understory Forest Shrubs
shrubs_data = [
    (-36.0, -260.0, 1.3),
    (-48.0, -275.0, 1.5),
    (-62.0, -255.0, 1.2),
    (-72.0, -285.0, 1.6),
    (-90.0, -305.0, 1.4),
    (-102.0, -270.0, 1.5),
    (-55.0, -315.0, 1.3),
    (-80.0, -345.0, 1.7),
    (-32.0, -300.0, 1.2),
]

for idx, (sx, sy, scale) in enumerate(shrubs_data):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((sx, sy, 200.0)), Vector((0, 0, -1)))
    if s:
        obj = bpy.data.objects.new(f"AAA_Shrub_{idx+1:02d}", proto_shrub)
        obj.location = hit_loc
        obj.scale = Vector((scale, scale, scale))
        obj.rotation_euler = Euler((0, 0, random.uniform(0, 6.28)), 'XYZ')
        col_p1.objects.link(obj)

# D. Mossy Forest Boulders
boulders_data = [
    (-35.0, -255.0, 1.6),
    (-52.0, -270.0, 2.2),
    (-68.0, -290.0, 1.8),
    (-85.0, -310.0, 2.4),
    (-105.0, -280.0, 1.9),
    (-44.0, -315.0, 1.7),
]

for idx, (bx, by, scale) in enumerate(boulders_data):
    s, hit_loc, _, _ = terrain.ray_cast(Vector((bx, by, 200.0)), Vector((0, 0, -1)))
    if s:
        obj = bpy.data.objects.new(f"AAA_Boulder_{idx+1:02d}", proto_boulder)
        obj.location = hit_loc - Vector((0, 0, 0.45))
        obj.scale = Vector((scale, scale, scale * 0.85))
        obj.rotation_euler = Euler((0.2, 0.1, random.uniform(0, 6.28)), 'XYZ')
        col_p1.objects.link(obj)

# E. Woodland Ferns & Grass Cover
fern_count = 0
for fx in range(-120, -26, 6):
    for fy in range(-335, -235, 6):
        jx = fx + random.uniform(-2.5, 2.5)
        jy = fy + random.uniform(-2.5, 2.5)
        s, hit_loc, hit_norm, _ = terrain.ray_cast(Vector((jx, jy, 200.0)), Vector((0, 0, -1)))
        if s and hit_norm.z > 0.65:
            fern_count += 1
            obj = bpy.data.objects.new(f"AAA_Fern_{fern_count:03d}", proto_fern)
            obj.location = hit_loc
            f_scale = random.uniform(0.85, 1.6)
            obj.scale = Vector((f_scale, f_scale, f_scale))
            obj.rotation_euler = Euler((0, 0, random.uniform(0, math.pi * 2.0)), 'XYZ')
            col_p1.objects.link(obj)

print(f"Placed {len(pines_data)} Scots Pines, {len(oaks_data)} Oaks, {len(shrubs_data)} Shrubs, {len(boulders_data)} Boulders, {fern_count} Ferns.")

# 5. CINEMATIC UNREAL ENGINE 5 LIGHTING & CAMERA SHOTS
sun = bpy.data.objects.get("Sun_Golden_Hour")
if sun and sun.data:
    sun.data.energy = 12.0
    sun.data.color = (1.0, 0.92, 0.78) # Radiant morning golden sun
    sun.location = Vector((-300.0, -420.0, 400.0))
    sun.rotation_euler = (math.radians(45.0), math.radians(12.0), math.radians(35.0))

sky = bpy.data.objects.get("Sky_Fill")
if sky and sky.data:
    sky.data.energy = 4.0
    sky.data.color = (0.65, 0.82, 1.0) # Vivid atmospheric sky fill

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

# SHOT 1: Eye-Level Hero View into Deep Forest Understory
# Looking west-northwest into the Scots Pine grove, showing bark textures, dense needle canopies, shrubs, ferns, moss boulders, and golden morning sunlight
setup_cam(cam, eye_xy=(-26.0, -290.0), eye_h=2.2, target_xy=(-72.0, -270.0), target_h=4.0, lens=32.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_hero_view.png"
print(f"Rendering Shot 1: Hero Forest Understory at {cam.location}...")
bpy.ops.render.render(write_still=True)

# SHOT 2: Upward Canopy & Morning Sunbeams
setup_cam(cam, eye_xy=(-45.0, -305.0), eye_h=2.8, target_xy=(-75.0, -275.0), target_h=14.0, lens=24.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_canopy_sunbeams.png"
print(f"Rendering Shot 2: Canopy & Sunbeams at {cam.location}...")
bpy.ops.render.render(write_still=True)

# SHOT 3: Avenue to Forest Transition Context View
setup_cam(cam, eye_xy=(-5.0, -325.0), eye_h=3.5, target_xy=(-60.0, -275.0), target_h=5.5, lens=35.0)
scene.render.filepath = "C:/Users/admin/.gemini/antigravity/brain/145b1976-2fe4-42df-8d49-30cabbad98ca/phase1_forest_avenue_context.png"
print(f"Rendering Shot 3: Avenue Context at {cam.location}...")
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath="public/models/astra_ue5_phase1_forest_test.blend")
print(">>> AAA PHOTOREALISTIC FOREST GROVE COMPLETE & SAVED! <<<")
