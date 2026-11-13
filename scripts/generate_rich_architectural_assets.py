import bpy
import bmesh
import math
from mathutils import Vector, Matrix

print(">>> GENERATING COMPLETE HIGH-FIDELITY ARCHITECTURAL SUITE (OPTION A) <<<")

def get_or_create_mat(name, color, roughness=0.5, metalness=0.0, em_color=(0,0,0,1), em_strength=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Base Color'].default_value = color
                n.inputs['Roughness'].default_value = roughness
                if 'Metallic' in n.inputs:
                    n.inputs['Metallic'].default_value = metalness
                if 'Emission Color' in n.inputs:
                    n.inputs['Emission Color'].default_value = em_color
                if 'Emission Strength' in n.inputs:
                    n.inputs['Emission Strength'].default_value = em_strength
    return mat

m_stone = get_or_create_mat('M_Stone_Carved_White', (0.78, 0.76, 0.72, 1.0), roughness=0.68, metalness=0.04)
m_roof = get_or_create_mat('M_Roof_Slate_Blue', (0.16, 0.22, 0.35, 1.0), roughness=0.45, metalness=0.15)
m_gold = get_or_create_mat('M_Gold_Ceremonial', (0.92, 0.76, 0.24, 1.0), roughness=0.30, metalness=0.88)
m_crystal = get_or_create_mat('M_Celestial_Crystal_Blue', (0.20, 0.70, 0.85, 1.0), roughness=0.20, metalness=0.10)
m_obsidian = get_or_create_mat('M_Gaming_Obsidian', (0.08, 0.08, 0.10, 1.0), roughness=0.35, metalness=0.20)
m_neon_purp = get_or_create_mat('M_Gaming_Neon_Purple', (0.85, 0.15, 0.90, 1.0), roughness=0.2, em_color=(0.85, 0.15, 0.90, 1), em_strength=0.35)
m_neon_cyan = get_or_create_mat('M_Tech_Neon_Cyan', (0.10, 0.85, 0.95, 1.0), roughness=0.2, em_color=(0.10, 0.85, 0.95, 1), em_strength=0.35)
m_wood = get_or_create_mat('M_Warm_Timber', (0.42, 0.26, 0.15, 1.0), roughness=0.65, metalness=0.0)
m_glass_warm = get_or_create_mat('M_Window_Warm_Glass', (0.98, 0.88, 0.65, 1.0), roughness=0.15, metalness=0.05, em_color=(0.98, 0.85, 0.55, 1), em_strength=0.25)
m_glass_sky = get_or_create_mat('M_Window_Sky_Glass', (0.75, 0.88, 0.95, 1.0), roughness=0.10, metalness=0.10)
m_paving = get_or_create_mat('M_Stone_Paving_Sunburst', (0.75, 0.72, 0.66, 1.0), roughness=0.75, metalness=0.02)
m_banner_red = get_or_create_mat('M_Festival_Banner_Red', (0.82, 0.12, 0.18, 1.0), roughness=0.55, metalness=0.0)
m_banner_blue = get_or_create_mat('M_Festival_Banner_Blue', (0.12, 0.35, 0.82, 1.0), roughness=0.55, metalness=0.0)

MATS = [m_stone, m_roof, m_gold, m_crystal, m_obsidian, m_neon_purp, m_neon_cyan, m_wood, m_glass_warm, m_glass_sky, m_paving, m_banner_red, m_banner_blue]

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

def add_classical_column(bm, base_center, height, radius=0.5, mat_stone=0, mat_gold=2):
    x, y, z = base_center
    add_box(bm, (x, y, z + 0.3), (radius * 2.6, radius * 2.6, 0.6), mat_idx=mat_stone)
    add_cylinder(bm, (x, y, z + 0.8), r_top=radius * 1.15, r_bot=radius * 1.3, height=0.4, segments=16, mat_idx=mat_stone)
    shaft_h = height - 2.0
    add_cylinder(bm, (x, y, z + 1.0 + shaft_h * 0.5), r_top=radius * 0.9, r_bot=radius, height=shaft_h, segments=16, mat_idx=mat_stone)
    add_cylinder(bm, (x, y, z + 1.0 + shaft_h + 0.2), r_top=radius * 1.1, r_bot=radius * 1.1, height=0.3, segments=16, mat_idx=mat_gold)
    add_box(bm, (x, y, z + height - 0.35), (radius * 2.4, radius * 2.4, 0.7), mat_idx=mat_stone)
    add_box(bm, (x, y, z + height), (radius * 2.7, radius * 2.7, 0.4), mat_idx=mat_gold)

def add_arched_window(bm, wall_center, width=2.4, height=4.5, depth=0.6, normal_dir=(0, 1, 0), mat_wall=0, mat_frame=7, mat_glass=8):
    x, y, z = wall_center
    dx, dy = normal_dir[0], normal_dir[1]
    casing_w = width + 0.5
    casing_h = height + 0.5
    add_box(bm, (x, y, z), (casing_w if dy != 0 else depth, casing_h if dx != 0 else depth, height), mat_idx=mat_wall)
    add_box(bm, (x + dx * 0.15, y + dy * 0.15, z - height * 0.5 - 0.15), (casing_w + 0.3 if dy != 0 else depth + 0.3, casing_h + 0.3 if dx != 0 else depth + 0.3, 0.3), mat_idx=mat_wall)
    add_box(bm, (x + dx * 0.05, y + dy * 0.05, z), (width if dy != 0 else depth * 0.8, width if dx != 0 else depth * 0.8, height - 0.3), mat_idx=mat_frame)
    add_box(bm, (x + dx * 0.08, y + dy * 0.08, z), (width - 0.3 if dy != 0 else 0.15, width - 0.3 if dx != 0 else 0.15, height - 0.6), mat_idx=mat_glass)

def add_balustrade(bm, start_pt, end_pt, height=1.3, mat_stone=0, mat_gold=2):
    sp = Vector(start_pt)
    ep = Vector(end_pt)
    length = (ep - sp).length
    if length < 0.1: return
    mid = (sp + ep) * 0.5
    add_box(bm, (mid.x, mid.y, mid.z + 0.15), (length, 0.4, 0.3), mat_idx=mat_stone)
    add_box(bm, (mid.x, mid.y, mid.z + height - 0.1), (length, 0.45, 0.2), mat_idx=mat_gold)
    num_posts = max(2, int(length / 0.8))
    for i in range(num_posts + 1):
        t = i / num_posts
        pt = sp.lerp(ep, t)
        add_cylinder(bm, (pt.x, pt.y, pt.z + height * 0.5), r_top=0.1, r_bot=0.12, height=height - 0.4, segments=8, mat_idx=mat_stone)

def add_hipped_roof_with_eaves(bm, center, size, roof_h, overhang=1.0, mat_roof=1, mat_trim=2):
    x, y, z = center
    w, d = size[0], size[1]
    add_box(bm, (x, y, z + 0.25), (w + overhang * 2, d + overhang * 2, 0.5), mat_idx=mat_trim)
    add_pyramid(bm, (x, y, z + 0.5 + roof_h * 0.5), base_w=w + overhang * 1.8, base_d=d + overhang * 1.8, height=roof_h, mat_idx=mat_roof)
    add_box(bm, (x, y, z + roof_h + 0.5), (w * 0.35, 0.5, 0.4), mat_idx=mat_trim)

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
    for m in MATS:
        obj.data.materials.append(m)
    return obj

# ==============================================================================
# 1. ARCH_MAIN_ENTRANCE_GATEWAY
# ==============================================================================
print("Crafting Arch_Main_Entrance_Gateway...")
gate_obj = prepare_mesh_obj("Arch_Main_Entrance_Gateway", (0, -520, 26))
bm = bmesh.new()

add_box(bm, (0, 0, 0.5), (42, 20, 1.0), mat_idx=10)
add_stairs(bm, (0, -10, 0), width=28, step_depth=1.2, step_height=0.25, num_steps=4, dir_vec=(0, -1, 0), mat_idx=0)
add_stairs(bm, (0, 10, 0), width=28, step_depth=1.2, step_height=0.25, num_steps=4, dir_vec=(0, 1, 0), mat_idx=0)

portal_w = 14.0
pylon_w = 6.0
pylon_d = 10.0
pylon_h = 22.0

for side in [-1, 1]:
    px = side * (portal_w * 0.5 + pylon_w * 0.5)
    add_box(bm, (px, 0, pylon_h * 0.5 + 1.0), (pylon_w, pylon_d, pylon_h), mat_idx=0)
    for cdy in [-pylon_d * 0.5 + 0.8, pylon_d * 0.5 - 0.8]:
        for cdx in [-pylon_w * 0.35, pylon_w * 0.35]:
            add_classical_column(bm, (px + cdx, cdy, 1.0), height=19.0, radius=0.6, mat_stone=0, mat_gold=2)
    add_arched_window(bm, (px, -pylon_d * 0.5, 12.0), width=2.0, height=4.2, normal_dir=(0, -1, 0), mat_wall=0, mat_frame=7, mat_glass=8)
    add_arched_window(bm, (px, pylon_d * 0.5, 12.0), width=2.0, height=4.2, normal_dir=(0, 1, 0), mat_wall=0, mat_frame=7, mat_glass=8)

add_box(bm, (0, 0, 20.0), (portal_w + pylon_w * 2 + 1.0, pylon_d + 1.2, 3.5), mat_idx=0)
add_box(bm, (0, 0, 22.0), (portal_w + pylon_w * 2 + 1.8, pylon_d + 1.8, 0.7), mat_idx=2)
add_box(bm, (0, 0, 24.0), (20.0, pylon_d, 3.2), mat_idx=0)
add_box(bm, (0, 0, 26.0), (14.0, pylon_d - 1.0, 1.5), mat_idx=0)
add_cylinder(bm, (0, -pylon_d * 0.5 - 0.2, 24.5), r_top=1.8, r_bot=1.8, height=0.4, segments=16, mat_idx=2)
add_cylinder(bm, (0, pylon_d * 0.5 + 0.2, 24.5), r_top=1.8, r_bot=1.8, height=0.4, segments=16, mat_idx=2)

tower_w = 7.5
tower_h = 30.0
for side in [-1, 1]:
    tx = side * (portal_w * 0.5 + pylon_w + tower_w * 0.5)
    add_box(bm, (tx, 0, tower_h * 0.5 + 1.0), (tower_w, tower_w, tower_h), mat_idx=0)
    add_box(bm, (tx, 0, 11.0), (tower_w + 0.6, tower_w + 0.6, 0.6), mat_idx=2)
    add_box(bm, (tx, 0, 21.0), (tower_w + 0.6, tower_w + 0.6, 0.6), mat_idx=2)
    add_box(bm, (tx, 0, tower_h + 1.5), (tower_w + 1.6, tower_w + 1.6, 2.0), mat_idx=0)
    add_hipped_roof_with_eaves(bm, (tx, 0, tower_h + 2.5), (tower_w + 0.8, tower_w + 0.8), roof_h=8.5, overhang=1.2, mat_roof=1, mat_trim=2)
    add_cylinder(bm, (tx, 0, tower_h + 12.0), r_top=0.08, r_bot=0.35, height=3.0, segments=8, mat_idx=2)
    add_arched_window(bm, (tx, -tower_w * 0.5, 16.0), width=1.8, height=3.5, normal_dir=(0, -1, 0), mat_wall=0, mat_frame=7, mat_glass=8)
    add_arched_window(bm, (tx, -tower_w * 0.5, 25.0), width=1.8, height=3.5, normal_dir=(0, -1, 0), mat_wall=0, mat_frame=7, mat_glass=8)

add_box(bm, (-6.5, -pylon_d * 0.5 - 0.3, 13.0), (1.5, 0.1, 7.0), mat_idx=11)
add_box(bm, (6.5, -pylon_d * 0.5 - 0.3, 13.0), (1.5, 0.1, 7.0), mat_idx=12)

bm.to_mesh(gate_obj.data)
bm.free()
print("Arch_Main_Entrance_Gateway crafted.")

# ==============================================================================
# 2. ARCH_ART_CULTURE_STUDIO
# ==============================================================================
print("Crafting Arch_Art_Culture_Studio...")
art_obj = prepare_mesh_obj("Arch_Art_Culture_Studio", (-150, -250, 58))
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.2), r_top=20, r_bot=22, height=2.4, segments=8, mat_idx=10)
add_stairs(bm, (0, -20, 0), width=14, step_depth=1.2, step_height=0.25, num_steps=10, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 8.5), r_top=15, r_bot=15.5, height=12.5, segments=8, mat_idx=0)
for i in range(8):
    if i == 4: continue
    ang = i * math.pi / 4.0
    wx = math.sin(ang) * 15.1
    wy = math.cos(ang) * 15.1
    add_arched_window(bm, (wx, wy, 9.0), width=3.4, height=6.5, depth=0.6, normal_dir=(math.sin(ang), math.cos(ang), 0), mat_wall=0, mat_frame=7, mat_glass=8)

add_box(bm, (0, -16.0, 8.5), (12.0, 4.5, 12.5), mat_idx=0)
for px in [-4.5, -1.5, 1.5, 4.5]:
    add_classical_column(bm, (px, -18.0, 1.5), height=12.0, radius=0.5, mat_stone=0, mat_gold=2)
add_box(bm, (0, -16.5, 15.0), (13.0, 4.8, 2.2), mat_idx=0)
add_box(bm, (0, -18.5, 15.0), (5.0, 0.4, 1.8), mat_idx=2)

add_cylinder(bm, (0, 0, 16.5), r_top=11.0, r_bot=15.2, height=4.5, segments=8, mat_idx=1)
add_cylinder(bm, (0, 0, 20.0), r_top=5.0, r_bot=9.5, height=4.0, segments=8, mat_idx=9)
add_cylinder(bm, (0, 0, 23.0), r_top=0.1, r_bot=1.0, height=3.5, segments=8, mat_idx=2)

add_balustrade(bm, (-16, -10, 2.4), (-16, 10, 2.4), height=1.2, mat_stone=0, mat_gold=2)
add_balustrade(bm, (16, -10, 2.4), (16, 10, 2.4), height=1.2, mat_stone=0, mat_gold=2)
add_box(bm, (-13, -8, 4.5), (0.2, 1.4, 2.0), mat_idx=7)
add_box(bm, (-13, -8, 4.5), (0.1, 1.2, 1.6), mat_idx=0)

bm.to_mesh(art_obj.data)
bm.free()
print("Arch_Art_Culture_Studio crafted.")

# ==============================================================================
# 3. ARCH_PHOTOGRAPHY_TERRACE
# ==============================================================================
print("Crafting Arch_Photography_Terrace...")
photo_obj = prepare_mesh_obj("Arch_Photography_Terrace", (-330, -260, 60))
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.5), r_top=22, r_bot=24, height=3.0, segments=24, mat_idx=10)
for i in range(24):
    if 3 <= i <= 5: continue
    ang = i * math.pi * 2 / 24.0
    bx = math.sin(ang) * 21.0
    by = math.cos(ang) * 21.0
    add_box(bm, (bx, by, 3.6), (1.2, 1.2, 1.4), mat_idx=0)
add_stairs(bm, (0, -22, 0), width=12, step_depth=1.2, step_height=0.25, num_steps=12, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 8.5), r_top=10.0, r_bot=10.5, height=12.0, segments=16, mat_idx=0)
for i in range(8):
    ang = i * math.pi / 4.0
    ax = math.sin(ang) * 10.4
    ay = math.cos(ang) * 10.4
    add_arched_window(bm, (ax, ay, 9.0), width=2.4, height=4.5, depth=0.6, normal_dir=(math.sin(ang), math.cos(ang), 0), mat_wall=0, mat_frame=2, mat_glass=8)

add_cylinder(bm, (0, 0, 15.0), r_top=11.5, r_bot=10.5, height=1.4, segments=16, mat_idx=0)
add_cylinder(bm, (0, 0, 18.0), r_top=5.5, r_bot=10.5, height=5.5, segments=16, mat_idx=1)

add_cylinder(bm, (0, 0, 22.0), r_top=2.4, r_bot=2.8, height=2.4, segments=12, mat_idx=2)
add_cylinder(bm, (1.8, -1.8, 24.5), r_top=0.7, r_bot=0.9, height=6.0, segments=12, mat_idx=2)
add_cylinder(bm, (3.2, -3.2, 27.0), r_top=0.95, r_bot=0.8, height=1.2, segments=12, mat_idx=9)

bm.to_mesh(photo_obj.data)
bm.free()
print("Arch_Photography_Terrace crafted.")

# ==============================================================================
# 4. ARCH_ASTRA_MEMORIES
# ==============================================================================
print("Crafting Arch_Astra_Memories...")
memo_obj = prepare_mesh_obj("Arch_Astra_Memories", (310, -220, 55))
bm = bmesh.new()

add_box(bm, (0, 0, 1.2), (36, 24, 2.4), mat_idx=10)
add_stairs(bm, (0, -12, 0), width=28, step_depth=1.2, step_height=0.25, num_steps=10, dir_vec=(0, -1, 0), mat_idx=0)

for i in range(6):
    cx = -12.5 + (i * 5.0)
    add_classical_column(bm, (cx, -8.0, 2.4), height=11.0, radius=0.55, mat_stone=0, mat_gold=2)

add_box(bm, (0, -8.0, 14.5), (28.0, 4.0, 2.0), mat_idx=0)
add_box(bm, (0, -8.0, 17.0), (26.0, 3.5, 3.0), mat_idx=0)
add_box(bm, (0, -10.0, 17.0), (6.5, 0.4, 2.2), mat_idx=2)

add_cylinder(bm, (0, 3.0, 9.0), r_top=10.0, r_bot=10.0, height=14.0, segments=20, mat_idx=0)
add_cylinder(bm, (0, 3.0, 17.5), r_top=3.5, r_bot=9.8, height=4.2, segments=20, mat_idx=1)
add_cylinder(bm, (0, 3.0, 20.5), r_top=0.9, r_bot=1.6, height=2.0, segments=12, mat_idx=2)

for side in [-1, 1]:
    wx = side * 13.0
    add_box(bm, (wx, 4.0, 7.5), (9.0, 16.0, 11.0), mat_idx=0)
    add_box(bm, (wx, 4.0, 13.5), (9.8, 16.8, 1.0), mat_idx=2)
    add_arched_window(bm, (wx, -4.0, 8.0), width=2.2, height=4.5, normal_dir=(0, -1, 0), mat_wall=0, mat_frame=7, mat_glass=8)

bm.to_mesh(memo_obj.data)
bm.free()
print("Arch_Astra_Memories crafted.")

# ==============================================================================
# 5. ARCH_DANCE_ARENA
# ==============================================================================
print("Crafting Arch_Dance_Arena...")
dance_obj = prepare_mesh_obj("Arch_Dance_Arena", (150, -250, 58))
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.5), r_top=24, r_bot=26, height=3.0, segments=24, mat_idx=10)
add_stairs(bm, (-9, -22, 0), width=7, step_depth=1.0, step_height=0.25, num_steps=12, dir_vec=(0, -1, 0), mat_idx=0)
add_stairs(bm, (9, -22, 0), width=7, step_depth=1.0, step_height=0.25, num_steps=12, dir_vec=(0, -1, 0), mat_idx=0)

for i in range(12):
    ang = i * math.pi * 2 / 12.0
    px = math.sin(ang) * 18.0
    py = math.cos(ang) * 18.0
    add_classical_column(bm, (px, py, 3.0), height=11.5, radius=0.55, mat_stone=0, mat_gold=2)
add_cylinder(bm, (0, 0, 15.2), r_top=19.0, r_bot=19.0, height=1.2, segments=24, mat_idx=0)

add_cylinder(bm, (0, 0, 9.5), r_top=14.0, r_bot=14.0, height=14.0, segments=24, mat_idx=0)
add_cylinder(bm, (0, 0, 19.0), r_top=5.5, r_bot=13.8, height=7.5, segments=24, mat_idx=1)
add_cylinder(bm, (0, 0, 24.0), r_top=2.2, r_bot=2.8, height=3.5, segments=12, mat_idx=2)
add_cylinder(bm, (0, 0, 27.0), r_top=0.1, r_bot=0.5, height=3.0, segments=8, mat_idx=2)

bm.to_mesh(dance_obj.data)
bm.free()
print("Arch_Dance_Arena crafted.")

# ==============================================================================
# 6. ARCH_CENTRAL_GRAND_PLAZA
# ==============================================================================
print("Crafting Arch_Central_Grand_Plaza...")
plaza_obj = prepare_mesh_obj("Arch_Central_Grand_Plaza", (0, -60, 71))
bm = bmesh.new()

add_cylinder(bm, (0, 0, 0.5), r_top=34, r_bot=36, height=1.0, segments=32, mat_idx=10)
add_cylinder(bm, (0, 0, 1.5), r_top=28, r_bot=30, height=1.0, segments=32, mat_idx=0)
add_cylinder(bm, (0, 0, 2.5), r_top=22, r_bot=24, height=1.0, segments=32, mat_idx=10)

for side in [-1, 1]:
    for col_i in range(6):
        ang = (col_i * 0.20 + 0.40) * side
        cx = math.sin(ang) * 26.0
        cy = math.cos(ang) * 26.0
        add_classical_column(bm, (cx, cy, 1.5), height=9.0, radius=0.5, mat_stone=0, mat_gold=2)

add_cylinder(bm, (0, 0, 3.5), r_top=11, r_bot=11.5, height=1.0, segments=8, mat_idx=0)
for p_i in range(8):
    ang = p_i * math.pi / 4.0
    px = math.sin(ang) * 9.5
    py = math.cos(ang) * 9.5
    add_classical_column(bm, (px, py, 4.0), height=9.0, radius=0.45, mat_stone=0, mat_gold=2)

add_hipped_roof_with_eaves(bm, (0, 0, 13.5), (14, 14), roof_h=3.5, overhang=1.5, mat_roof=1, mat_trim=2)
add_hipped_roof_with_eaves(bm, (0, 0, 17.0), (8, 8), roof_h=3.0, overhang=1.0, mat_roof=1, mat_trim=2)
add_cylinder(bm, (0, 0, 21.0), r_top=0.1, r_bot=0.5, height=3.5, segments=8, mat_idx=2)

bm.to_mesh(plaza_obj.data)
bm.free()
print("Arch_Central_Grand_Plaza crafted.")

# ==============================================================================
# 7. ARCH_MUSIC_ZONE
# ==============================================================================
print("Crafting Arch_Music_Zone...")
music_obj = prepare_mesh_obj("Arch_Music_Zone", (200, 160, 125))
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.5), r_top=26, r_bot=28, height=3.0, segments=24, mat_idx=10)
add_stairs(bm, (0, -27, 0), width=16, step_depth=1.2, step_height=0.25, num_steps=12, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 3.5), r_top=16, r_bot=16.5, height=1.5, segments=24, mat_idx=7)

add_cylinder(bm, (0, 5.0, 11.5), r_top=16.5, r_bot=17.0, height=17.0, segments=24, mat_idx=0)
add_cylinder(bm, (0, 7.5, 10.5), r_top=14.0, r_bot=14.5, height=15.0, segments=24, mat_idx=1)
add_cylinder(bm, (0, 10.0, 9.5), r_top=11.5, r_bot=12.0, height=13.0, segments=24, mat_idx=2)

for tx in [-18.0, 18.0]:
    add_box(bm, (tx, 3.0, 9.0), (3.0, 3.0, 16.0), mat_idx=7)
    add_pyramid(bm, (tx, 3.0, 18.5), base_w=4.0, base_d=4.0, height=4.0, mat_idx=2)

bm.to_mesh(music_obj.data)
bm.free()
print("Arch_Music_Zone crafted.")

# ==============================================================================
# 8. ARCH_GAMING_ARENA
# ==============================================================================
print("Crafting Arch_Gaming_Arena...")
game_obj = prepare_mesh_obj("Arch_Gaming_Arena", (-310, 50, 110))
bm = bmesh.new()

add_cylinder(bm, (0, 0, 1.8), r_top=26, r_bot=28, height=3.6, segments=8, mat_idx=0)
add_stairs(bm, (0, -27, 0), width=16, step_depth=1.2, step_height=0.25, num_steps=14, dir_vec=(0, -1, 0), mat_idx=0)

add_cylinder(bm, (0, 0, 9.5), r_top=23, r_bot=25, height=13.0, segments=8, mat_idx=4)
add_cylinder(bm, (0, 0, 16.2), r_top=23.4, r_bot=23.4, height=0.6, segments=8, mat_idx=5)

for px in [-10.0, 10.0]:
    add_box(bm, (px, -22.0, 12.0), (3.5, 4.0, 22.0), mat_idx=4)
    add_box(bm, (px, -24.1, 12.0), (0.7, 0.4, 18.0), mat_idx=6)

add_box(bm, (0, -6.0, 21.0), (28.0, 20.0, 2.2), mat_idx=4)
add_box(bm, (0, -6.0, 22.4), (26.0, 18.0, 0.6), mat_idx=5)
add_cylinder(bm, (0, 0, 4.5), r_top=11, r_bot=12, height=2.0, segments=8, mat_idx=4)
add_cylinder(bm, (0, 0, 5.8), r_top=8, r_bot=8, height=0.5, segments=8, mat_idx=6)

bm.to_mesh(game_obj.data)
bm.free()
print("Arch_Gaming_Arena crafted.")

# ==============================================================================
# 9. ARCH_TECH_CODING
# ==============================================================================
print("Crafting Arch_Tech_Coding...")
tech_obj = prepare_mesh_obj("Arch_Tech_Coding", (-220, 190, 135))
bm = bmesh.new()

add_box(bm, (0, 0, 2.5), (24, 24, 5.0), mat_idx=0)
add_stairs(bm, (0, -12, 0), width=12, step_depth=1.2, step_height=0.25, num_steps=20, dir_vec=(0, -1, 0), mat_idx=0)

add_box(bm, (0, 0, 8.5), (18, 18, 8.0), mat_idx=9)
add_hipped_roof_with_eaves(bm, (0, 0, 13.5), (19, 19), roof_h=4.5, overhang=2.2, mat_roof=1, mat_trim=6)

add_box(bm, (0, 0, 17.5), (13, 13, 6.0), mat_idx=9)
add_hipped_roof_with_eaves(bm, (0, 0, 21.5), (14, 14), roof_h=3.8, overhang=1.8, mat_roof=1, mat_trim=6)

add_box(bm, (0, 0, 24.5), (8, 8, 4.5), mat_idx=0)
add_hipped_roof_with_eaves(bm, (0, 0, 27.5), (9, 9), roof_h=3.2, overhang=1.4, mat_roof=1, mat_trim=2)

add_cylinder(bm, (0, 0, 32.0), r_top=0.1, r_bot=0.5, height=7.0, segments=8, mat_idx=6)

bm.to_mesh(tech_obj.data)
bm.free()
print("Arch_Tech_Coding crafted.")

# ==============================================================================
# 10. ARCH_THEATRE_HALL
# ==============================================================================
print("Crafting Arch_Theatre_Hall...")
theatre_obj = prepare_mesh_obj("Arch_Theatre_Hall", (330, 90, 105))
bm = bmesh.new()

add_box(bm, (0, 0, 1.8), (32, 24, 3.6), mat_idx=10)
add_stairs(bm, (0, -12, 0), width=22, step_depth=1.2, step_height=0.25, num_steps=14, dir_vec=(0, -1, 0), mat_idx=0)

for i in range(4):
    cx = -10.5 + (i * 7.0)
    add_classical_column(bm, (cx, -8.5, 3.6), height=13.0, radius=0.65, mat_stone=0, mat_gold=2)

add_box(bm, (0, -8.5, 17.5), (24.0, 4.5, 2.0), mat_idx=0)
add_box(bm, (0, -8.5, 20.0), (22.0, 4.0, 3.0), mat_idx=0)
add_box(bm, (0, -10.8, 20.0), (6.0, 0.4, 2.2), mat_idx=2)

add_box(bm, (0, 4.0, 11.5), (24.0, 18.0, 16.0), mat_idx=0)
add_hipped_roof_with_eaves(bm, (0, 4.0, 20.5), (25.0, 19.0), roof_h=5.5, overhang=1.5, mat_roof=1, mat_trim=2)

bm.to_mesh(theatre_obj.data)
bm.free()
print("Arch_Theatre_Hall crafted.")

# ==============================================================================
# 11. ARCH_CELESTIAL_SUMMIT_CITADEL
# ==============================================================================
print("Crafting Arch_Celestial_Summit_Citadel...")
summit_obj = prepare_mesh_obj("Arch_Celestial_Summit_Citadel", (0, 360, 220))
bm = bmesh.new()

add_box(bm, (0, 0, 3.5), (40, 32, 7.0), mat_idx=0)
add_stairs(bm, (0, -16, 0), width=18, step_depth=1.2, step_height=0.25, num_steps=28, dir_vec=(0, -1, 0), mat_idx=0)

add_box(bm, (0, 0, 15.0), (22, 20, 18.0), mat_idx=0)
for side in [-1, 1]:
    bx = side * 13.5
    add_box(bm, (bx, 0, 13.0), (2.2, 16.0, 14.0), mat_idx=0)
    add_pyramid(bm, (bx, 0, 21.0), base_w=3.5, base_d=3.5, height=4.5, mat_idx=1)

for tx in [-15.5, 15.5]:
    for ty in [-9.0, 9.0]:
        add_cylinder(bm, (tx, ty, 16.5), r_top=3.2, r_bot=3.4, height=26.0, segments=16, mat_idx=0)
        add_cylinder(bm, (tx, ty, 29.8), r_top=3.8, r_bot=3.4, height=1.6, segments=16, mat_idx=0)
        cone = bmesh.ops.create_cone(
            bm, cap_ends=True, segments=16, radius1=4.0, radius2=0.0, depth=9.0,
            matrix=Matrix.Translation((tx, ty, 35.0))
        )
        set_faces_mat(cone['verts'], 1)
        add_cylinder(bm, (tx, ty, 40.0), r_top=0.08, r_bot=0.35, height=2.5, segments=8, mat_idx=2)

add_cylinder(bm, (0, 0, 28.0), r_top=7.5, r_bot=8.5, height=9.0, segments=8, mat_idx=0)
spire = bmesh.ops.create_cone(
    bm, cap_ends=True, segments=8, radius1=8.0, radius2=0.0, depth=24.0,
    matrix=Matrix.Translation((0, 0, 44.0))
)
set_faces_mat(spire['verts'], 1)

add_cylinder(bm, (0, 0, 56.5), r_top=1.2, r_bot=1.2, height=2.2, segments=8, mat_idx=3)
add_cylinder(bm, (0, 0, 58.2), r_top=0.1, r_bot=0.7, height=3.5, segments=8, mat_idx=2)

bm.to_mesh(summit_obj.data)
bm.free()
print("Arch_Celestial_Summit_Citadel crafted.")

# ==============================================================================
# SAVE & EXPORT DRACO GLB
# ==============================================================================
print("Saving astra_concept_master.blend...")
bpy.ops.wm.save_mainfile(filepath="public/models/astra_concept_master.blend")

print("Exporting public/models/astra_concept_master.glb with Draco compression...")
bpy.ops.export_scene.gltf(
    filepath="public/models/astra_concept_master.glb",
    export_format='GLB',
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=7,
    export_apply=True
)

print(">>> OPTION A COMPLETED SUCCESSFULLY! <<<")
