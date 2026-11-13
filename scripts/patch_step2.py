import re

with open(r"scripts\build_exact_astra_concept_world.py", "r", encoding="utf-8") as f:
    code = f.read()

# Replace build_arch_gaming_arena, build_arch_music_zone, build_arch_summit_citadel
new_gaming_and_music_citadel = '''# 8. Gaming Arena (-310, 50) — Epic Neon-Lit Colosseum Stadium
def build_arch_gaming_arena(cols, mats, bvh):
    pos_x, pos_y = -310.0, 50.0
    ground_z = 110.0

    mesh = bpy.data.meshes.new("Arch_Gaming_Arena")
    obj = bpy.data.objects.new("Arch_Gaming_Arena", mesh)
    cols["Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["gaming_obsidian"])    # 0
    obj.data.materials.append(mats["stone_white"])       # 1
    obj.data.materials.append(mats["gaming_neon_purple"]) # 2
    obj.data.materials.append(mats["tech_neon_cyan"])     # 3

    bm = bmesh.new()

    # Outer Colosseum Heavy Basalt Foundation (Diameter 76m)
    mat_outer = Matrix.Translation(Vector((0, 0, 3.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=38.0, radius2=37.0, depth=7.0, matrix=mat_outer)

    # Colosseum Arched Outer Buttresses (18 Arches around perimeter)
    for b_idx in range(18):
        b_angle = (b_idx / 18.0) * math.pi * 2.0
        bx = math.cos(b_angle) * 36.8
        by = math.sin(b_angle) * 36.8
        mat_buttress = Matrix.Translation(Vector((bx, by, 7.0))) @ Matrix.Rotation(b_angle, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_buttress @ Matrix.Diagonal((3.2, 5.0, 8.0, 1)))

    # Concentric Tiered Stadium Seating (4 Tiers)
    for s_tier in range(4):
        t_rad = 34.0 - s_tier * 5.2
        mat_tier = Matrix.Translation(Vector((0, 0, 3.0 + s_tier * 1.5)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=t_rad, radius2=t_rad - 1.2, depth=1.8, matrix=mat_tier)

    # Sunken Central Cyber Arena Floor (Diameter 28m)
    mat_stage = Matrix.Translation(Vector((0, 0, 3.4)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=14.0, radius2=13.8, depth=1.6, matrix=mat_stage)

    # Concentric Glowing Neon Battle Rings
    mat_ring_p = Matrix.Translation(Vector((0, 0, 4.3)))
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=32, radius1=13.4, radius2=12.2, depth=0.2, matrix=mat_ring_p)
    mat_ring_c = Matrix.Translation(Vector((0, 0, 4.35)))
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=7.5, radius2=6.2, depth=0.2, matrix=mat_ring_c)

    # 4 Grand Holographic Pylon Towers framing North/South/East/West entries
    for p_angle in [0.0, math.pi * 0.5, math.pi, math.pi * 1.5]:
        px = math.cos(p_angle) * 38.0
        py = math.sin(p_angle) * 38.0
        mat_tow = Matrix.Translation(Vector((px, py, 11.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=3.2, radius2=2.2, depth=16.0, matrix=mat_tow)
        mat_fin = Matrix.Translation(Vector((px, py, 20.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=2.0, radius2=0.2, depth=5.0, matrix=mat_fin)

    for f in bm.faces:
        c = f.calc_center_median()
        if (4.1 < c.z < 4.6 and 11.8 < math.sqrt(c.x**2 + c.y**2) < 13.8) or c.z > 19.0:
            f.material_index = 2 # neon purple
        elif 4.1 < c.z < 4.6 and math.sqrt(c.x**2 + c.y**2) < 7.8:
            f.material_index = 3 # neon cyan
        elif c.z < 3.2 or math.sqrt(c.x**2 + c.y**2) < 32.0:
            f.material_index = 1 # stone
        else:
            f.material_index = 0 # obsidian

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

# 9. Tech & Coding (-220, 190) — Aerodynamic Sci-Fi Innovation Pavilion
def build_arch_tech_coding(cols, mats, bvh):
    pos_x, pos_y = -220.0, 190.0
    ground_z = 135.0

    mesh = bpy.data.meshes.new("Arch_Tech_Coding")
    obj = bpy.data.objects.new("Arch_Tech_Coding", mesh)
    cols["Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["vintage_camera_alloy"]) # 0
    obj.data.materials.append(mats["stone_white"])          # 1
    obj.data.materials.append(mats["tech_neon_cyan"])       # 2
    obj.data.materials.append(mats["crystal_glow"])         # 3

    bm = bmesh.new()

    # Stepped Terrace Base
    mat_base = Matrix.Translation(Vector((0, 0, 1.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=32.0, radius2=30.0, depth=3.0, matrix=mat_base)

    # Curved Aerodynamic Tech Canopy
    mat_canopy = Matrix.Translation(Vector((0, 0, 12.0))) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=14.0, radius2=13.0, depth=42.0, matrix=mat_canopy)

    # Glowing Cyan Light Ribbons along Canopy
    for y_offset in [-10.0, 0.0, 10.0]:
        mat_light = Matrix.Translation(Vector((0, y_offset, 14.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_light @ Matrix.Diagonal((43.0, 1.2, 0.6, 1)))

    # Holographic '</>' Billboard Portal
    mat_b1 = Matrix.Translation(Vector((-6.0, -12.0, 15.0))) @ Matrix.Rotation(math.radians(35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b1 @ Matrix.Diagonal((1.2, 1.2, 7.5, 1)))
    mat_b2 = Matrix.Translation(Vector((-6.0, -12.0, 10.5))) @ Matrix.Rotation(math.radians(-35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b2 @ Matrix.Diagonal((1.2, 1.2, 7.5, 1)))
    mat_slash = Matrix.Translation(Vector((0, -12.0, 12.8))) @ Matrix.Rotation(math.radians(22), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_slash @ Matrix.Diagonal((1.0, 1.0, 11.0, 1)))
    mat_b3 = Matrix.Translation(Vector((6.0, -12.0, 15.0))) @ Matrix.Rotation(math.radians(-35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b3 @ Matrix.Diagonal((1.2, 1.2, 7.5, 1)))
    mat_b4 = Matrix.Translation(Vector((6.0, -12.0, 10.5))) @ Matrix.Rotation(math.radians(35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b4 @ Matrix.Diagonal((1.2, 1.2, 7.5, 1)))

    for f in bm.faces:
        c = f.calc_center_median()
        if (c.y < -11.0 and 8.0 < c.z < 18.0) or (c.z > 13.5 and abs(c.y) < 12.0):
            f.material_index = 2 # neon cyan
        elif c.z > 10.0:
            f.material_index = 0 # alloy canopy
        else:
            f.material_index = 1 # stone

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

# 10. Music Zone Amphitheatre (200, 160) — Grand Classical Greek/Roman Acoustic Theatre
def build_arch_music_zone(cols, mats, bvh):
    pos_x, pos_y = 200.0, 160.0
    ground_z = 125.0

    mesh = bpy.data.meshes.new("Arch_Music_Zone")
    obj = bpy.data.objects.new("Arch_Music_Zone", mesh)
    cols["Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_white"])       # 0
    obj.data.materials.append(mats["stone_paving"])      # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2
    obj.data.materials.append(mats["festival_gold_fire"])# 3

    bm = bmesh.new()

    # Semicircular Tiered Marble Seating Steps (6 Tiers, Carved into hill facing South)
    for tier in range(6):
        r = 42.0 - tier * 4.4
        tz = 1.8 + tier * 1.6
        mat_t = Matrix.Translation(Vector((0, 6.0, tz)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=r, radius2=r - 1.2, depth=1.6, matrix=mat_t)

    # Grand Acoustic Orchestral Stage (Facing South)
    mat_stage = Matrix.Translation(Vector((0, -8.0, 2.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=18.0, radius2=17.0, depth=2.4, matrix=mat_stage)

    # Colonnaded Classical Back Wall (12 Classical Pillars framing Stage)
    col_rad = 22.0
    for ci in range(12):
        c_ang = math.radians(15 + ci * 13.6)
        cx = math.cos(c_ang) * col_rad - col_rad * 0.5
        cy = math.sin(c_ang) * col_rad - 6.0
        mat_col = Matrix.Translation(Vector((cx, cy, 10.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=1.2, radius2=1.0, depth=14.0, matrix=mat_col)

    # Grand Acoustic Shell Arch (Sound Projector)
    mat_shell = Matrix.Translation(Vector((0, -4.0, 14.0))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=16.0, radius2=15.0, depth=14.0, matrix=mat_shell)

    # Golden Sound Finial Trim Arch
    mat_garch = Matrix.Translation(Vector((0, -11.0, 14.0))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=16.4, radius2=16.4, depth=1.6, matrix=mat_garch)

    for f in bm.faces:
        c = f.calc_center_median()
        if c.y < -10.0 and c.z > 8.0:
            f.material_index = 2 # gold arch trim
        elif c.y < -5.0 and 2.0 < c.z < 6.0:
            f.material_index = 3 # warm stage glow
        elif c.z < 2.5:
            f.material_index = 1 # paving
        else:
            f.material_index = 0 # stone

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

# 11. Theatre Hall (330, 90) — Classical Opera House Facade
def build_arch_theatre_hall(cols, mats, bvh):
    pos_x, pos_y = 330.0, 90.0
    ground_z = 105.0

    mesh = bpy.data.meshes.new("Arch_Theatre_Hall")
    obj = bpy.data.objects.new("Arch_Theatre_Hall", mesh)
    cols["Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_white"])       # 0
    obj.data.materials.append(mats["theatre_warm_gold"]) # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2

    bm = bmesh.new()

    # Grand Stone Plinth & Steps
    mat_base = Matrix.Translation(Vector((0, 0, 2.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_base @ Matrix.Diagonal((38.0, 28.0, 4.0, 1)))

    # Main Opera House Hall
    mat_hall = Matrix.Translation(Vector((0, 4.0, 13.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_hall @ Matrix.Diagonal((34.0, 20.0, 18.0, 1)))

    # Classical Colonnade Portico (6 Classical Columns facing South)
    for col_x in [-14.0, -8.4, -2.8, 2.8, 8.4, 14.0]:
        mat_col = Matrix.Translation(Vector((col_x, -8.0, 11.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=1.4, radius2=1.2, depth=14.0, matrix=mat_col)

    # Triangular Classical Pediment Roof
    mat_ped = Matrix.Translation(Vector((0, -8.0, 21.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=3, radius1=19.0, radius2=19.0, depth=4.0, matrix=mat_ped)

    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > 20.0:
            f.material_index = 2 # gold pediment
        elif c.y < -4.0 and 4.0 < c.z < 18.0:
            f.material_index = 1 # warm theatre entrance
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

# 12. Main Stage / Celestial Summit Citadel (0, 360) — Fairytale Gothic Mountain Palace
def build_arch_summit_citadel(cols, mats, bvh):
    pos_x, pos_y = 0.0, 360.0
    ground_z = 220.0

    mesh = bpy.data.meshes.new("Arch_Celestial_Summit_Citadel")
    obj = bpy.data.objects.new("Arch_Celestial_Summit_Citadel", mesh)
    cols["Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_white"])       # 0
    obj.data.materials.append(mats["roof_slate"])        # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2
    obj.data.materials.append(mats["crystal_glow"])      # 3

    bm = bmesh.new()

    # Massive Castle Mountain Keep Foundation (Width 84m, Depth 56m)
    mat_base = Matrix.Translation(Vector((0, 0, 9.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_base @ Matrix.Diagonal((84.0, 56.0, 18.0, 1)))

    # Main Cathedral Nave & High Hall
    mat_nave = Matrix.Translation(Vector((0, 2.0, 26.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_nave @ Matrix.Diagonal((46.0, 38.0, 26.0, 1)))

    # Grand Gothic Entrance Portal & Portico
    mat_port = Matrix.Translation(Vector((0, -22.0, 12.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_port @ Matrix.Diagonal((24.0, 16.0, 22.0, 1)))
    # Arched Portal Doorway
    mat_door = Matrix.Translation(Vector((0, -28.0, 10.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_door @ Matrix.Diagonal((10.0, 8.0, 18.0, 1)))

    # 6 Flying Buttress Wings flanking the keep
    for butt_x in [-38.0, 38.0]:
        for butt_y in [-18.0, 2.0, 22.0]:
            mat_butt = Matrix.Translation(Vector((butt_x, butt_y, 22.0)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_butt @ Matrix.Diagonal((6.0, 4.0, 30.0, 1)))

    # Four Outer Corner Spire Towers (Gothic Spire Tops)
    for sx, sy in [(-34, -20), (-34, 20), (34, -20), (34, 20)]:
        mat_tow = Matrix.Translation(Vector((sx, sy, 32.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=6.5, radius2=4.8, depth=46.0, matrix=mat_tow)
        mat_spire = Matrix.Translation(Vector((sx, sy, 65.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=4.8, radius2=0.2, depth=26.0, matrix=mat_spire)

    # Master Celestial Peak Spire (Reaches Z = 345m, i.e. local Z = 125m)
    mat_ctow = Matrix.Translation(Vector((0, 0, 52.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=9.5, radius2=6.2, depth=38.0, matrix=mat_ctow)
    mat_cspire = Matrix.Translation(Vector((0, 0, 88.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=6.4, radius2=0.2, depth=42.0, matrix=mat_cspire)

    # Vertical Glowing Skyward Light Beam (Piercing the heavens!)
    mat_beam = Matrix.Translation(Vector((0, 0, 145.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=4.2, radius2=10.0, depth=95.0, matrix=mat_beam)

    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > 110.0 or (c.z > 78.0 and math.sqrt(c.x**2 + c.y**2) < 4.5):
            f.material_index = 3 # crystal beam glow
        elif (c.z < 18.0 and c.y < -25.0) or (c.z > 72.0 and abs(c.x) > 22.0) or c.z > 98.0:
            f.material_index = 2 # gold filigree & portal
        elif (c.z > 48.0 and abs(c.x) > 22.0) or (38.0 < c.z < 78.0 and math.sqrt(c.x**2 + c.y**2) < 9.0):
            f.material_index = 1 # slate roof
        else:
            f.material_index = 0 # stone palace

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
'''

# Find start of build_arch_gaming_arena and end of build_arch_summit_citadel
start_marker = "# 8. Gaming Arena (-310, 50)"
end_marker = "# 13. Floating Satellite Islands"

p1 = code.find(start_marker)
p2 = code.find(end_marker)
if p1 != -1 and p2 != -1:
    code = code[:p1] + new_gaming_and_music_citadel + "\n" + code[p2:]
    print("Updated Gaming, Music, and Citadel architecture.")
else:
    print(f"ERROR: markers not found ({p1}, {p2})")

with open(r"scripts\build_exact_astra_concept_world.py", "w", encoding="utf-8") as f:
    f.write(code)
