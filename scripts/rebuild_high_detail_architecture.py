import bpy
import bmesh
import math
from mathutils import Vector, Matrix

print(">>> STARTING HIGH-DETAIL ARCHITECTURAL REBUILD <<<")

# ==============================================================================
# 1. FIX MATERIALS (ELIMINATE BLINDING EMISSIVE & TUNE PBR ALBEDO)
# ==============================================================================
def tune_mat(name, base_color, roughness, metalness=0.0, em_color=(0,0,0,1), em_strength=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
    bsdf = None
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                bsdf = n
                break
    if bsdf:
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        if 'Metallic' in bsdf.inputs:
            bsdf.inputs['Metallic'].default_value = metalness
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = em_color
        if 'Emission Strength' in bsdf.inputs:
            bsdf.inputs['Emission Strength'].default_value = em_strength
    return mat

m_stone = tune_mat('M_Stone_Carved_White', (0.80, 0.78, 0.74, 1.0), roughness=0.68, metalness=0.04)
m_roof = tune_mat('M_Roof_Slate_Blue', (0.16, 0.22, 0.35, 1.0), roughness=0.45, metalness=0.15)
m_gold = tune_mat('M_Gold_Ceremonial', (0.92, 0.76, 0.24, 1.0), roughness=0.30, metalness=0.88)
m_crystal = tune_mat('M_Celestial_Crystal_Blue', (0.20, 0.70, 0.85, 1.0), roughness=0.20, metalness=0.10, em_color=(0.1, 0.6, 0.8, 1), em_strength=0.0)
m_obsidian = tune_mat('M_Gaming_Obsidian', (0.08, 0.08, 0.10, 1.0), roughness=0.35, metalness=0.20)
m_neon_purp = tune_mat('M_Gaming_Neon_Purple', (0.85, 0.15, 0.90, 1.0), roughness=0.2, em_color=(0.85, 0.15, 0.90, 1), em_strength=0.35)
m_neon_cyan = tune_mat('M_Tech_Neon_Cyan', (0.10, 0.85, 0.95, 1.0), roughness=0.2, em_color=(0.10, 0.85, 0.95, 1), em_strength=0.35)
m_fire = tune_mat('M_Festival_Gold_Fire', (0.95, 0.65, 0.15, 1.0), roughness=0.3, em_color=(0.95, 0.65, 0.15, 1), em_strength=0.35)
m_dome_purp = tune_mat('M_Dance_Dome_Purple', (0.65, 0.25, 0.75, 1.0), roughness=0.3, em_color=(0.65, 0.25, 0.75, 1), em_strength=0.25)
m_beacon = tune_mat('M_Celestial_Beacon', (0.30, 0.80, 0.95, 1.0), roughness=0.2, em_color=(0.30, 0.80, 0.95, 1), em_strength=0.40)
m_paving = tune_mat('M_Stone_Paving_Sunburst', (0.75, 0.72, 0.66, 1.0), roughness=0.75, metalness=0.02)
m_wood = tune_mat('M_Warm_Timber', (0.45, 0.28, 0.16, 1.0), roughness=0.65, metalness=0.0)
m_glass = tune_mat('M_Art_Canvas_White', (0.75, 0.85, 0.92, 1.0), roughness=0.15, metalness=0.10)

print("Materials calibrated successfully.")

# Helper to clear existing mesh and rebuild
def prepare_mesh_obj(obj_name, loc):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        mesh = bpy.data.meshes.new(obj_name + "_Mesh")
        obj = bpy.data.objects.new(obj_name, mesh)
        bpy.context.collection.objects.link(obj)
    else:
        bm = bmesh.new()
        bm.to_mesh(obj.data)
        bm.free()
    obj.location = loc
    obj.data.materials.clear()
    return obj

def assign_materials(obj, mat_list):
    for m in mat_list:
        obj.data.materials.append(m)

# Helper geometry primitives in BMesh
def set_faces_mat(verts, mat_idx):
    faces = set(f for v in verts for f in v.link_faces)
    for f in faces:
        f.material_index = mat_idx

def add_box(bm, center, size, mat_idx=0):
    mat = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0)).to_4x4()
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    set_faces_mat(res['verts'], mat_idx)
    return res

def add_cylinder(bm, center, r_top, r_bot, height, segments=16, mat_idx=0):
    matrix = Matrix.Translation(center)
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=segments,
        radius1=r_bot,
        radius2=r_top,
        depth=height,
        matrix=matrix
    )
    set_faces_mat(res['verts'], mat_idx)
    return res

def add_pyramid(bm, center, base_w, base_d, height, mat_idx=0):
    matrix = Matrix.Translation(center)
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=4,
        radius1=base_w * 0.7071,
        radius2=0.0,
        depth=height,
        matrix=matrix
    )
    set_faces_mat(res['verts'], mat_idx)
    return res

def add_stairs(bm, start_center, width, step_depth, step_height, num_steps, dir_vec=(0, 1, 0), mat_idx=0):
    for i in range(num_steps):
        c = Vector(start_center) + Vector(dir_vec) * (i * step_depth)
        h = (i + 1) * step_height
        box_c = (c.x, c.y, start_center[2] + h * 0.5)
        d_size = step_depth if dir_vec[0] == 0 else width
        w_size = width if dir_vec[0] == 0 else step_depth
        add_box(bm, box_c, (w_size, d_size, h), mat_idx=mat_idx)

# ==============================================================================
# 2. REDESIGN ARCH_MAIN_ENTRANCE_GATEWAY (THE GRAND CEREMONIAL PORTAL)
# ==============================================================================
print("Building Arch_Main_Entrance_Gateway...")
gate_obj = prepare_mesh_obj("Arch_Main_Entrance_Gateway", (0, -520, 26))
assign_materials(gate_obj, [m_stone, m_roof, m_gold, m_paving])
bm = bmesh.new()

# MAT ID: 0=stone, 1=roof, 2=gold, 3=paving
# Portal opening dimensions: 14m wide, 16m high clearance, 8m deep
pylon_w = 5.0
pylon_d = 8.0
pylon_h = 20.0
portal_half_w = 7.0

# 1. Raised foundation terrace
add_box(bm, (0, 0, 0.5), (38, 16, 1.0), mat_idx=3)
add_stairs(bm, (0, -8, 0), width=24, step_depth=1.2, step_height=0.25, num_steps=4, dir_vec=(0, -1, 0), mat_idx=0)
add_stairs(bm, (0, 8, 0), width=24, step_depth=1.2, step_height=0.25, num_steps=4, dir_vec=(0, 1, 0), mat_idx=0)

# 2. Left & Right Main Portal Pylons
left_x = -portal_half_w - (pylon_w * 0.5)
right_x = portal_half_w + (pylon_w * 0.5)
add_box(bm, (left_x, 0, pylon_h * 0.5 + 1.0), (pylon_w, pylon_d, pylon_h), mat_idx=0)
add_box(bm, (right_x, 0, pylon_h * 0.5 + 1.0), (pylon_w, pylon_d, pylon_h), mat_idx=0)

# Fluted classical columns
for side_x in [left_x, right_x]:
    for col_dx in [-1.8, 1.8]:
        for col_dy in [-3.8, 3.8]:
            add_box(bm, (side_x + col_dx, col_dy, 1.8), (1.4, 1.4, 0.6), mat_idx=0)
            add_cylinder(bm, (side_x + col_dx, col_dy, 10.5), r_top=0.55, r_bot=0.6, height=17.0, segments=16, mat_idx=0)
            add_box(bm, (side_x + col_dx, col_dy, 19.5), (1.5, 1.5, 1.0), mat_idx=2)

# Arch entablature & pediment over central span
add_box(bm, (0, 0, 19.0), (portal_half_w * 2 + pylon_w * 2, pylon_d + 1.0, 3.5), mat_idx=0)
add_box(bm, (0, 0, 21.0), (portal_half_w * 2 + pylon_w * 2 + 0.8, pylon_d + 1.4, 0.6), mat_idx=2)
add_box(bm, (0, 0, 22.8), (18.0, pylon_d, 2.8), mat_idx=0)
add_box(bm, (0, 0, 24.5), (12.0, pylon_d - 1.0, 1.2), mat_idx=0)
# Gold Fest Medallion on pediment
add_box(bm, (0, -pylon_d * 0.5 - 0.2, 23.0), (3.5, 0.4, 3.5), mat_idx=2)
add_box(bm, (0, pylon_d * 0.5 + 0.2, 23.0), (3.5, 0.4, 3.5), mat_idx=2)

# 3. Twin Square Watchtowers (Left & Right Wings)
tower_size = 6.5
tower_h = 28.0
tower_l_x = left_x - (pylon_w * 0.5) - (tower_size * 0.5)
tower_r_x = right_x + (pylon_w * 0.5) + (tower_size * 0.5)

for tx in [tower_l_x, tower_r_x]:
    add_box(bm, (tx, 0, tower_h * 0.5 + 1.0), (tower_size, tower_size, tower_h), mat_idx=0)
    add_box(bm, (tx, 0, 18.0), (tower_size + 0.6, tower_size + 0.6, 0.8), mat_idx=2)
    add_box(bm, (tx, 0, tower_h + 1.5), (tower_size + 1.2, tower_size + 1.2, 1.8), mat_idx=0)
    add_pyramid(bm, (tx, 0, tower_h + 6.5), base_w=tower_size + 1.6, base_d=tower_size + 1.6, height=8.0, mat_idx=1)
    add_cylinder(bm, (tx, 0, tower_h + 11.0), r_top=0.08, r_bot=0.35, height=2.5, segments=8, mat_idx=2)

bm.to_mesh(gate_obj.data)
bm.free()
print("Arch_Main_Entrance_Gateway built.")

# ==============================================================================
# 3. REDESIGN ARCH_ART_CULTURE_STUDIO (BEAUX-ARTS ATELIER & GLASS DOME)
# ==============================================================================
print("Building Arch_Art_Culture_Studio...")
art_obj = prepare_mesh_obj("Arch_Art_Culture_Studio", (-150, -250, 58))
assign_materials(art_obj, [m_stone, m_roof, m_gold, m_glass, m_paving])
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.0), r_top=18, r_bot=19, height=2.0, segments=8, mat_idx=4)
add_stairs(bm, (0, -18, 0), width=12, step_depth=1.2, step_height=0.25, num_steps=8, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 8.0), r_top=14, r_bot=14, height=12.0, segments=8, mat_idx=0)
for angle_idx in range(8):
    ang = angle_idx * math.pi / 4.0
    wx = math.sin(ang) * 14.05
    wy = math.cos(ang) * 14.05
    if angle_idx != 4:
        add_box(bm, (wx, wy, 8.5), (3.2, 0.4, 6.5), mat_idx=3)

# Columned Portico Front
add_box(bm, (0, -15.5, 8.0), (10.0, 4.0, 12.0), mat_idx=0)
for px in [-4.0, -1.3, 1.3, 4.0]:
    add_cylinder(bm, (px, -17.2, 7.5), r_top=0.45, r_bot=0.5, height=11.0, segments=12, mat_idx=0)
add_box(bm, (0, -16.0, 14.0), (11.0, 4.5, 2.0), mat_idx=0)
add_box(bm, (0, -17.5, 14.0), (4.0, 0.5, 1.5), mat_idx=2)

add_cylinder(bm, (0, 0, 16.0), r_top=10, r_bot=13.5, height=4.0, segments=8, mat_idx=1)
add_cylinder(bm, (0, 0, 19.0), r_top=4.0, r_bot=8.0, height=3.5, segments=8, mat_idx=3)
add_cylinder(bm, (0, 0, 22.0), r_top=0.1, r_bot=1.0, height=3.0, segments=8, mat_idx=2)

bm.to_mesh(art_obj.data)
bm.free()
print("Arch_Art_Culture_Studio built.")

# ==============================================================================
# 4. REDESIGN ARCH_PHOTOGRAPHY_TERRACE (OBSERVATORY & CAMERA ROTUNDA)
# ==============================================================================
print("Building Arch_Photography_Terrace...")
photo_obj = prepare_mesh_obj("Arch_Photography_Terrace", (-330, -260, 60))
assign_materials(photo_obj, [m_stone, m_roof, m_gold, m_crystal, m_paving])
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.0), r_top=20, r_bot=22, height=2.0, segments=24, mat_idx=4)
for i in range(24):
    if i < 4 or i > 20: continue
    ang = i * math.pi * 2 / 24.0
    bx = math.sin(ang) * 19.2
    by = math.cos(ang) * 19.2
    add_box(bm, (bx, by, 2.8), (1.2, 1.2, 1.6), mat_idx=0)

add_stairs(bm, (0, -20, 0), width=10, step_depth=1.2, step_height=0.25, num_steps=8, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 7.5), r_top=9.0, r_bot=9.5, height=11.0, segments=16, mat_idx=0)
for i in range(8):
    ang = i * math.pi / 4.0
    ax = math.sin(ang) * 9.5
    ay = math.cos(ang) * 9.5
    add_box(bm, (ax, ay, 8.0), (2.2, 0.4, 4.0), mat_idx=2)

add_cylinder(bm, (0, 0, 13.5), r_top=10.5, r_bot=9.5, height=1.2, segments=16, mat_idx=0)
add_cylinder(bm, (0, 0, 16.5), r_top=5.0, r_bot=9.5, height=5.0, segments=16, mat_idx=1)

add_cylinder(bm, (0, 0, 20.0), r_top=2.2, r_bot=2.5, height=2.0, segments=12, mat_idx=2)
add_cylinder(bm, (1.5, -1.5, 22.0), r_top=0.7, r_bot=0.9, height=5.5, segments=12, mat_idx=2)
add_cylinder(bm, (2.6, -2.6, 24.2), r_top=0.85, r_bot=0.75, height=1.0, segments=12, mat_idx=3)

bm.to_mesh(photo_obj.data)
bm.free()
print("Arch_Photography_Terrace built.")

# ==============================================================================
# 5. REDESIGN ARCH_ASTRA_MEMORIES (CLASSICAL PANTHEON & MUSEUM)
# ==============================================================================
print("Building Arch_Astra_Memories...")
memo_obj = prepare_mesh_obj("Arch_Astra_Memories", (310, -220, 55))
assign_materials(memo_obj, [m_stone, m_roof, m_gold, m_paving])
bm = bmesh.new()

add_box(bm, (0, 0, 1.0), (32, 22, 2.0), mat_idx=3)
add_stairs(bm, (0, -11, 0), width=26, step_depth=1.2, step_height=0.25, num_steps=8, dir_vec=(0, -1, 0), mat_idx=0)

for i in range(6):
    cx = -11.0 + (i * 4.4)
    cy = -7.5
    add_box(bm, (cx, cy, 2.4), (1.2, 1.2, 0.8), mat_idx=0)
    add_cylinder(bm, (cx, cy, 7.5), r_top=0.45, r_bot=0.5, height=9.5, segments=16, mat_idx=0)
    add_box(bm, (cx, cy, 12.6), (1.4, 1.4, 0.7), mat_idx=2)

add_box(bm, (0, -7.5, 13.5), (26.0, 3.5, 1.6), mat_idx=0)
add_box(bm, (0, -7.5, 15.5), (24.0, 3.0, 2.4), mat_idx=0)
add_box(bm, (0, -9.2, 15.5), (6.0, 0.4, 1.8), mat_idx=2)

add_cylinder(bm, (0, 2.0, 8.0), r_top=9.0, r_bot=9.0, height=12.0, segments=20, mat_idx=0)
add_cylinder(bm, (0, 2.0, 15.5), r_top=3.0, r_bot=8.8, height=3.5, segments=20, mat_idx=1)
add_cylinder(bm, (0, 2.0, 18.0), r_top=0.8, r_bot=1.4, height=1.6, segments=12, mat_idx=2)

add_box(bm, (-11.0, 3.0, 6.5), (8.0, 14.0, 9.0), mat_idx=0)
add_box(bm, (11.0, 3.0, 6.5), (8.0, 14.0, 9.0), mat_idx=0)
add_box(bm, (-11.0, 3.0, 11.4), (8.8, 14.8, 0.8), mat_idx=2)
add_box(bm, (11.0, 3.0, 11.4), (8.8, 14.8, 0.8), mat_idx=2)

bm.to_mesh(memo_obj.data)
bm.free()
print("Arch_Astra_Memories built.")

# ==============================================================================
# 6. REDESIGN ARCH_DANCE_ARENA (GRAND OPERA & BALLROOM ROTUNDA)
# ==============================================================================
print("Building Arch_Dance_Arena...")
dance_obj = prepare_mesh_obj("Arch_Dance_Arena", (150, -250, 58))
assign_materials(dance_obj, [m_stone, m_roof, m_gold, m_dome_purp, m_paving])
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.2), r_top=22, r_bot=24, height=2.4, segments=24, mat_idx=4)
add_stairs(bm, (-8, -20, 0), width=6, step_depth=1.0, step_height=0.25, num_steps=10, dir_vec=(0, -1, 0), mat_idx=0)
add_stairs(bm, (8, -20, 0), width=6, step_depth=1.0, step_height=0.25, num_steps=10, dir_vec=(0, -1, 0), mat_idx=0)

for i in range(12):
    ang = i * math.pi * 2 / 12.0
    px = math.sin(ang) * 17.0
    py = math.cos(ang) * 17.0
    add_cylinder(bm, (px, py, 7.5), r_top=0.55, r_bot=0.6, height=10.5, segments=12, mat_idx=0)
    add_box(bm, (px, py, 13.0), (1.6, 1.6, 0.6), mat_idx=2)

add_cylinder(bm, (0, 0, 13.8), r_top=17.8, r_bot=17.8, height=1.0, segments=24, mat_idx=0)

add_cylinder(bm, (0, 0, 8.5), r_top=13.0, r_bot=13.0, height=12.5, segments=24, mat_idx=0)
add_cylinder(bm, (0, 0, 17.5), r_top=5.0, r_bot=12.8, height=6.5, segments=24, mat_idx=3)
add_cylinder(bm, (0, 0, 22.0), r_top=2.0, r_bot=2.5, height=3.0, segments=12, mat_idx=2)
add_cylinder(bm, (0, 0, 24.5), r_top=0.1, r_bot=0.4, height=2.5, segments=8, mat_idx=2)

bm.to_mesh(dance_obj.data)
bm.free()
print("Arch_Dance_Arena built.")

# ==============================================================================
# 7. REDESIGN ARCH_CENTRAL_GRAND_PLAZA (SUNBURST FORUM & ROYAL PAVILION)
# ==============================================================================
print("Building Arch_Central_Grand_PlAZA...")
plaza_obj = prepare_mesh_obj("Arch_Central_Grand_Plaza", (0, -60, 71))
assign_materials(plaza_obj, [m_stone, m_roof, m_gold, m_paving])
bm = bmesh.new()

add_cylinder(bm, (0, 0, 0.4), r_top=32, r_bot=34, height=0.8, segments=32, mat_idx=3)
add_cylinder(bm, (0, 0, 1.2), r_top=26, r_bot=28, height=0.8, segments=32, mat_idx=0)
add_cylinder(bm, (0, 0, 2.0), r_top=20, r_bot=22, height=0.8, segments=32, mat_idx=3)

for side in [-1, 1]:
    for col_i in range(5):
        ang = (col_i * 0.22 + 0.45) * side
        cx = math.sin(ang) * 25.0
        cy = math.cos(ang) * 25.0
        add_cylinder(bm, (cx, cy, 6.0), r_top=0.5, r_bot=0.55, height=8.0, segments=12, mat_idx=0)
        add_box(bm, (cx, cy, 10.4), (1.5, 1.5, 0.8), mat_idx=2)

add_cylinder(bm, (0, 0, 2.8), r_top=10, r_bot=10.5, height=0.8, segments=8, mat_idx=0)
for p_i in range(8):
    ang = p_i * math.pi / 4.0
    px = math.sin(ang) * 8.5
    py = math.cos(ang) * 8.5
    add_cylinder(bm, (px, py, 7.5), r_top=0.45, r_bot=0.5, height=8.5, segments=12, mat_idx=0)
    add_box(bm, (px, py, 12.0), (1.4, 1.4, 0.6), mat_idx=2)

add_cylinder(bm, (0, 0, 13.5), r_top=6.0, r_bot=10.5, height=2.5, segments=8, mat_idx=1)
add_cylinder(bm, (0, 0, 15.5), r_top=2.0, r_bot=6.5, height=2.0, segments=8, mat_idx=1)
add_cylinder(bm, (0, 0, 18.0), r_top=0.1, r_bot=0.5, height=3.0, segments=8, mat_idx=2)

bm.to_mesh(plaza_obj.data)
bm.free()
print("Arch_Central_Grand_Plaza built.")

# ==============================================================================
# 8. REDESIGN ARCH_FESTIVAL_EXPERIENCES (AMPHITHEATRE & CANOPY STAGE)
# ==============================================================================
print("Building Arch_Festival_Experiences...")
fest_obj = prepare_mesh_obj("Arch_Festival_Experiences", (440, -250, 45))
assign_materials(fest_obj, [m_stone, m_wood, m_gold, m_fire, m_paving])
bm = bmesh.new()

for tier in range(5):
    r_in = 14.0 + (tier * 2.2)
    r_out = r_in + 2.0
    h = (tier + 1) * 0.7
    add_cylinder(bm, (0, 0, h * 0.5), r_top=r_out, r_bot=r_out, height=h, segments=24, mat_idx=0)

add_box(bm, (0, -2.0, 1.0), (18.0, 10.0, 2.0), mat_idx=1)
add_stairs(bm, (0, -7.5, 0), width=10, step_depth=1.0, step_height=0.25, num_steps=8, dir_vec=(0, -1, 0), mat_idx=0)

add_box(bm, (0, 4.0, 6.0), (16.0, 1.2, 8.0), mat_idx=1)
add_box(bm, (0, 4.0, 10.5), (17.0, 1.6, 1.0), mat_idx=2)

for px in [-9.5, 9.5]:
    add_box(bm, (px, -1.0, 6.5), (1.8, 1.8, 11.0), mat_idx=0)
    add_cylinder(bm, (px, -1.0, 12.8), r_top=0.6, r_bot=0.6, height=1.6, segments=8, mat_idx=3)

bm.to_mesh(fest_obj.data)
bm.free()
print("Arch_Festival_Experiences built.")

# ==============================================================================
# 9. REDESIGN ARCH_GAMING_ARENA (CYBER COLOSSEUM & ESPORTS STADIUM)
# ==============================================================================
print("Building Arch_Gaming_Arena...")
game_obj = prepare_mesh_obj("Arch_Gaming_Arena", (-310, 50, 110))
assign_materials(game_obj, [m_obsidian, m_stone, m_neon_purp, m_neon_cyan, m_paving])
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.5), r_top=24, r_bot=26, height=3.0, segments=8, mat_idx=1)
add_stairs(bm, (0, -25, 0), width=14, step_depth=1.2, step_height=0.25, num_steps=12, dir_vec=(0, -1, 0), mat_idx=1)

add_cylinder(bm, (0, 0, 8.5), r_top=21, r_bot=23, height=11.0, segments=8, mat_idx=0)
add_cylinder(bm, (0, 0, 14.3), r_top=21.4, r_bot=21.4, height=0.6, segments=8, mat_idx=2)

for px in [-9.0, 9.0]:
    add_box(bm, (px, -20.0, 11.0), (3.0, 3.5, 19.0), mat_idx=0)
    add_box(bm, (px, -21.8, 11.0), (0.6, 0.4, 16.0), mat_idx=3)

add_box(bm, (0, -5.0, 19.5), (26.0, 18.0, 2.0), mat_idx=0)
add_box(bm, (0, -5.0, 20.8), (24.0, 16.0, 0.6), mat_idx=2)

add_cylinder(bm, (0, 0, 3.8), r_top=10, r_bot=11, height=1.6, segments=8, mat_idx=0)
add_cylinder(bm, (0, 0, 4.8), r_top=7, r_bot=7, height=0.4, segments=8, mat_idx=3)

bm.to_mesh(game_obj.data)
bm.free()
print("Arch_Gaming_Arena built.")

# ==============================================================================
# 10. REDESIGN ARCH_TECH_CODING (CYBER TECH PAGODA & CITADEL)
# ==============================================================================
print("Building Arch_Tech_Coding...")
tech_obj = prepare_mesh_obj("Arch_Tech_Coding", (-220, 190, 135))
assign_materials(tech_obj, [m_stone, m_roof, m_neon_cyan, m_glass, m_paving])
bm = bmesh.new()

add_box(bm, (0, 0, 2.0), (22, 22, 4.0), mat_idx=0)
add_stairs(bm, (0, -11, 0), width=10, step_depth=1.2, step_height=0.25, num_steps=16, dir_vec=(0, -1, 0), mat_idx=0)

add_box(bm, (0, 0, 7.5), (16, 16, 7.0), mat_idx=3)
add_pyramid(bm, (0, 0, 12.5), base_w=22, base_d=22, height=4.0, mat_idx=1)
add_box(bm, (0, 0, 11.2), (22.8, 22.8, 0.5), mat_idx=2)

add_box(bm, (0, 0, 16.0), (12, 12, 5.0), mat_idx=3)
add_pyramid(bm, (0, 0, 19.8), base_w=17, base_d=17, height=3.5, mat_idx=1)

add_box(bm, (0, 0, 22.5), (8, 8, 4.0), mat_idx=0)
add_pyramid(bm, (0, 0, 25.5), base_w=12, base_d=12, height=3.0, mat_idx=1)

add_cylinder(bm, (0, 0, 29.0), r_top=0.1, r_bot=0.5, height=6.0, segments=8, mat_idx=2)

bm.to_mesh(tech_obj.data)
bm.free()
print("Arch_Tech_Coding built.")

# ==============================================================================
# 11. REDESIGN ARCH_MUSIC_ZONE (ACOUSTIC SHELL CONCERT PAVILION)
# ==============================================================================
print("Building Arch_Music_Zone...")
music_obj = prepare_mesh_obj("Arch_Music_Zone", (200, 160, 125))
assign_materials(music_obj, [m_stone, m_wood, m_gold, m_roof, m_paving])
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.2), r_top=24, r_bot=26, height=2.4, segments=24, mat_idx=4)
add_stairs(bm, (0, -25, 0), width=14, step_depth=1.2, step_height=0.25, num_steps=10, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 2.8), r_top=14, r_bot=14.5, height=1.6, segments=24, mat_idx=1)

add_cylinder(bm, (0, 4.0, 10.5), r_top=15.0, r_bot=15.5, height=15.0, segments=24, mat_idx=0)
add_cylinder(bm, (0, 6.5, 9.5), r_top=12.5, r_bot=13.0, height=13.0, segments=24, mat_idx=3)
add_cylinder(bm, (0, 9.0, 8.5), r_top=10.0, r_bot=10.5, height=11.0, segments=24, mat_idx=2)

for tx in [-16.0, 16.0]:
    add_box(bm, (tx, 2.0, 8.0), (2.4, 2.4, 14.0), mat_idx=0)
    add_pyramid(bm, (tx, 2.0, 16.5), base_w=3.2, base_d=3.2, height=3.5, mat_idx=2)

bm.to_mesh(music_obj.data)
bm.free()
print("Arch_Music_Zone built.")

# ==============================================================================
# 12. REDESIGN ARCH_THEATRE_HALL (EXECUTIVE SENATE & CURIA)
# ==============================================================================
print("Building Arch_Theatre_Hall...")
theatre_obj = prepare_mesh_obj("Arch_Theatre_Hall", (330, 90, 105))
assign_materials(theatre_obj, [m_stone, m_roof, m_gold, m_paving])
bm = bmesh.new()

add_box(bm, (0, 0, 1.5), (28, 22, 3.0), mat_idx=3)
add_stairs(bm, (0, -11, 0), width=20, step_depth=1.2, step_height=0.25, num_steps=12, dir_vec=(0, -1, 0), mat_idx=0)

for i in range(4):
    cx = -9.0 + (i * 6.0)
    cy = -7.5
    add_box(bm, (cx, cy, 3.5), (1.6, 1.6, 1.0), mat_idx=0)
    add_cylinder(bm, (cx, cy, 9.5), r_top=0.6, r_bot=0.65, height=11.0, segments=16, mat_idx=0)
    add_box(bm, (cx, cy, 15.5), (1.8, 1.8, 1.0), mat_idx=2)

add_box(bm, (0, -7.5, 16.5), (22.0, 4.0, 1.8), mat_idx=0)
add_box(bm, (0, -7.5, 18.8), (20.0, 3.5, 2.8), mat_idx=0)
add_box(bm, (0, -9.5, 18.8), (5.0, 0.4, 2.0), mat_idx=2)

add_box(bm, (0, 3.0, 10.0), (22.0, 16.0, 14.0), mat_idx=0)
add_pyramid(bm, (0, 3.0, 18.5), base_w=24, base_d=18, height=4.5, mat_idx=1)

bm.to_mesh(theatre_obj.data)
bm.free()
print("Arch_Theatre_Hall built.")

# ==============================================================================
# 13. REDESIGN ARCH_CELESTIAL_SUMMIT_CITADEL (GOTHIC PALACE & SPIRE)
# ==============================================================================
print("Building Arch_Celestial_Summit_Citadel...")
summit_obj = prepare_mesh_obj("Arch_Celestial_Summit_Citadel", (0, 360, 220))
assign_materials(summit_obj, [m_stone, m_roof, m_gold, m_beacon, m_paving])
bm = bmesh.new()

add_box(bm, (0, 0, 3.0), (36, 28, 6.0), mat_idx=0)
add_stairs(bm, (0, -14, 0), width=16, step_depth=1.2, step_height=0.25, num_steps=24, dir_vec=(0, -1, 0), mat_idx=0)

add_box(bm, (0, 0, 14.0), (20, 18, 16.0), mat_idx=0)
for side in [-1, 1]:
    bx = side * 12.0
    add_box(bm, (bx, 0, 12.0), (2.0, 14.0, 12.0), mat_idx=0)
    add_pyramid(bm, (bx, 0, 19.5), base_w=3.0, base_d=3.0, height=4.0, mat_idx=1)

for tx in [-14.0, 14.0]:
    for ty in [-8.0, 8.0]:
        add_cylinder(bm, (tx, ty, 15.0), r_top=3.0, r_bot=3.2, height=24.0, segments=16, mat_idx=0)
        add_cylinder(bm, (tx, ty, 27.5), r_top=3.6, r_bot=3.2, height=1.5, segments=16, mat_idx=0)
        add_cone = bmesh.ops.create_cone(
            bm, cap_ends=True, segments=16, radius1=3.8, radius2=0.0, depth=8.0,
            matrix=Matrix.Translation((tx, ty, 32.5))
        )
        set_faces_mat(add_cone['verts'], 1)
        add_cylinder(bm, (tx, ty, 37.0), r_top=0.08, r_bot=0.3, height=2.0, segments=8, mat_idx=2)

add_cylinder(bm, (0, 0, 26.0), r_top=7.0, r_bot=8.0, height=8.0, segments=8, mat_idx=0)
spire_res = bmesh.ops.create_cone(
    bm, cap_ends=True, segments=8, radius1=7.5, radius2=0.0, depth=22.0,
    matrix=Matrix.Translation((0, 0, 41.0))
)
set_faces_mat(spire_res['verts'], 1)

add_cylinder(bm, (0, 0, 52.5), r_top=1.0, r_bot=1.0, height=2.0, segments=8, mat_idx=3)
add_cylinder(bm, (0, 0, 54.0), r_top=0.1, r_bot=0.6, height=3.0, segments=8, mat_idx=2)

bm.to_mesh(summit_obj.data)
bm.free()
print("Arch_Celestial_Summit_Citadel built.")

# ==============================================================================
# 14. SAVE BLEND & EXPORT PRODUCTION GLB WITH DRACO COMPRESSION
# ==============================================================================
print("Saving astra_concept_master.blend...")
bpy.ops.wm.save_mainfile(filepath="public/models/astra_concept_master.blend")

print("Exporting public/models/astra_concept_master.glb with Draco...")
bpy.ops.export_scene.gltf(
    filepath="public/models/astra_concept_master.glb",
    export_format='GLB',
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=7,
    export_apply=True
)

print(">>> ALL ARCHITECTURAL REBUILD & EXPORT COMPLETED! <<<")
