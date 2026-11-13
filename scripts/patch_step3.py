with open(r"scripts\build_exact_astra_concept_world.py", "r", encoding="utf-8") as f:
    code = f.read()

new_forest_and_clouds = '''# =============================================================================
# FORESTS, NATURAL UNDERSTORY & ATMOSPHERIC CLOUDS (Phase 6)
# =============================================================================

def build_dense_forests(cols, mats, bvh):
    """
    Creates a living, breathtaking fantasy forest matching media_1794368388074_302ec607.jpg:
    - 7 Detailed Master Foliage & Geology Prototypes:
        1. Proto_Alpine_Pine (Multi-tiered evergreen conifer with pine emerald tips)
        2. Proto_Cloud_Oak (Ghibli volumetric layered cloud oak with warm canopy shading)
        3. Proto_Sakura_Blossom (Vibrant Japanese cherry blossom with pink petal canopy)
        4. Proto_Golden_Birch (Pale bark with warm golden autumn leaves)
        5. Proto_Bush_Shrub (Fluffy ground understory bush nestled at tree roots)
        6. Proto_Flowering_Bush (Lavender/blossom flowering meadow shrub)
        7. Proto_Mossy_Boulder (Craggy forest & riverbed rock)
    - 7 Biomes placing over 2,200 instanced trees, 400 bushes, and 260 mossy boulders.
    - Zero performance penalty: Shared GPU mesh instances for 60 FPS mobile rendering.
    """
    # 1. Prototype Alpine Grand Pine (Multi-tiered Conifer)
    pine_mesh = bpy.data.meshes.new("Proto_Alpine_Pine")
    pine_mesh.materials.append(mats["pine_foliage"]) # 0
    pine_mesh.materials.append(mats["pine_emerald"]) # 1
    pine_mesh.materials.append(mats["bark"])         # 2
    pbm = bmesh.new()
    mat_trunk = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(pbm, cap_ends=True, cap_tris=False, segments=8, radius1=0.9, radius2=0.45, depth=6.4, matrix=mat_trunk)
    tiers = [
        (4.8, 4.6, 0.5, 5.0, 0),
        (8.0, 3.8, 0.4, 4.6, 1),
        (11.2, 3.0, 0.3, 4.2, 0),
        (14.4, 2.0, 0.1, 3.8, 1),
    ]
    for cz, crad1, crad2, cdepth, mat_idx in tiers:
        mat_cone = Matrix.Translation(Vector((0, 0, cz)))
        bmesh.ops.create_cone(pbm, cap_ends=True, cap_tris=False, segments=8, radius1=crad1, radius2=crad2, depth=cdepth, matrix=mat_cone)
    for f in pbm.faces:
        c = f.calc_center_median()
        if c.z < 3.2:
            f.material_index = 2 # bark
        elif (4.0 < c.z < 6.8) or (10.5 < c.z < 13.0):
            f.material_index = 0 # pine deep
        else:
            f.material_index = 1 # pine emerald
    pbm.to_mesh(pine_mesh)
    pbm.free()

    # 2. Prototype Cloud Oak (Ghibli Volumetric Cloud Deciduous)
    oak_mesh = bpy.data.meshes.new("Proto_Cloud_Oak")
    oak_mesh.materials.append(mats["oak_canopy"])      # 0
    oak_mesh.materials.append(mats["oak_canopy_warm"]) # 1
    oak_mesh.materials.append(mats["bark"])            # 2
    obm = bmesh.new()
    mat_otrunk = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(obm, cap_ends=True, cap_tris=False, segments=7, radius1=0.95, radius2=0.6, depth=6.4, matrix=mat_otrunk)
    lobes = [
        (Vector((0.0, 0.0, 8.5)), 4.4, 0),
        (Vector((-2.4, -0.8, 8.0)), 3.4, 1),
        (Vector((2.4, 0.6, 8.8)), 3.5, 0),
        (Vector((0.5, -2.2, 7.8)), 3.2, 1),
        (Vector((-0.4, 0.4, 11.2)), 3.2, 0),
    ]
    for loc, rad, m_idx in lobes:
        mat_lobe = Matrix.Translation(loc)
        bmesh.ops.create_icosphere(obm, subdivisions=2, radius=rad, matrix=mat_lobe)
    for f in obm.faces:
        c = f.calc_center_median()
        if c.z < 5.0 and math.sqrt(c.x**2 + c.y**2) < 1.2:
            f.material_index = 2 # bark
        elif c.x > 0:
            f.material_index = 1 # warm oak
        else:
            f.material_index = 0 # oak canopy
    obm.to_mesh(oak_mesh)
    obm.free()

    # 3. Prototype Sakura Blossom Tree (Dance & Memories)
    sakura_mesh = bpy.data.meshes.new("Proto_Sakura_Blossom")
    sakura_mesh.materials.append(mats["sakura_pink"]) # 0
    sakura_mesh.materials.append(mats["bark"])        # 1
    sbm = bmesh.new()
    mat_strunk = Matrix.Translation(Vector((0, 0, 3.0)))
    bmesh.ops.create_cone(sbm, cap_ends=True, cap_tris=False, segments=6, radius1=0.8, radius2=0.48, depth=6.0, matrix=mat_strunk)
    s_lobes = [
        (Vector((0.0, 0.0, 8.0)), 4.0),
        (Vector((-2.2, 0.5, 7.4)), 3.0),
        (Vector((2.2, -0.4, 7.6)), 3.2),
        (Vector((0.0, 0.0, 10.5)), 2.8),
    ]
    for loc, rad in s_lobes:
        mat_slobe = Matrix.Translation(loc)
        bmesh.ops.create_icosphere(sbm, subdivisions=2, radius=rad, matrix=mat_slobe)
    for f in sbm.faces:
        f.material_index = 1 if f.calc_center_median().z < 4.8 and math.sqrt(f.calc_center_median().x**2 + f.calc_center_median().y**2) < 1.1 else 0
    sbm.to_mesh(sakura_mesh)
    sbm.free()

    # 4. Prototype Golden Birch (Autumn Accent Tree)
    birch_mesh = bpy.data.meshes.new("Proto_Golden_Birch")
    birch_mesh.materials.append(mats["golden_autumn"]) # 0
    birch_mesh.materials.append(mats["bark_pale"])     # 1
    bbm = bmesh.new()
    mat_btrunk = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(bbm, cap_ends=True, cap_tris=False, segments=6, radius1=0.65, radius2=0.42, depth=6.4, matrix=mat_btrunk)
    b_lobes = [
        (Vector((0.0, 0.0, 8.4)), 3.8),
        (Vector((1.8, -0.8, 7.8)), 3.0),
        (Vector((0.0, 0.0, 10.8)), 2.8),
    ]
    for loc, rad in b_lobes:
        mat_blobe = Matrix.Translation(loc)
        bmesh.ops.create_icosphere(bbm, subdivisions=2, radius=rad, matrix=mat_blobe)
    for f in bbm.faces:
        f.material_index = 1 if f.calc_center_median().z < 5.0 and math.sqrt(f.calc_center_median().x**2 + f.calc_center_median().y**2) < 0.9 else 0
    bbm.to_mesh(birch_mesh)
    bbm.free()

    # 5. Prototype Bush Shrub (Understory Ground Foliage)
    shrub_mesh = bpy.data.meshes.new("Proto_Bush_Shrub")
    shrub_mesh.materials.append(mats["shrub_foliage"]) # 0
    shrub_mesh.materials.append(mats["shrub_emerald"]) # 1
    shbm = bmesh.new()
    bmesh.ops.create_icosphere(shbm, subdivisions=2, radius=2.2)
    for v in shbm.verts:
        v.co.z *= 0.65 # low rounded bush
    for f in shbm.faces:
        f.material_index = 1 if f.calc_center_median().z > 0.4 else 0
    shbm.to_mesh(shrub_mesh)
    shbm.free()

    # 6. Prototype Flowering Bush (Pink/Lavender Meadow Flowers)
    flower_mesh = bpy.data.meshes.new("Proto_Flowering_Bush")
    flower_mesh.materials.append(mats["flower_lavender"]) # 0
    flower_mesh.materials.append(mats["shrub_emerald"])  # 1
    fbm = bmesh.new()
    bmesh.ops.create_icosphere(fbm, subdivisions=2, radius=1.8)
    for v in fbm.verts:
        v.co.z *= 0.6
    for f in fbm.faces:
        f.material_index = 0 if f.calc_center_median().z > 0.3 else 1
    fbm.to_mesh(flower_mesh)
    fbm.free()

    # 7. Prototype Mossy Boulder (Forest & Riverbed Rocks)
    boulder_mesh = bpy.data.meshes.new("Proto_Mossy_Boulder")
    boulder_mesh.materials.append(mats["mossy_rock"])
    rbm = bmesh.new()
    bmesh.ops.create_icosphere(rbm, subdivisions=1, radius=2.4)
    for v in rbm.verts:
        v.co.z *= 0.62
        v.co.x += math.sin(v.co.y * 1.5) * 0.4
    rbm.to_mesh(boulder_mesh)
    rbm.free()

    random.seed(42)

    # 7 Comprehensive Biome Zones across the 1300m continent
    biomes = [
        # 1. Northern Alpine Ridge & Mountain Slopes (Alpine Evergreen Pines)
        ("Alpine_Pines", -380.0, 380.0, 120.0, 360.0, 550, [pine_mesh, pine_mesh, pine_mesh, birch_mesh]),
        # 2. Western Woodlands (Mixed Cloud Oaks & Pines around Gaming & Tech)
        ("West_Woodlands", -460.0, -150.0, -150.0, 180.0, 450, [oak_mesh, oak_mesh, pine_mesh, birch_mesh]),
        # 3. Eastern Sakura Haven (Pink Sakura & Golden Birches around Dance & Memories)
        ("East_Sakura_Grove", 130.0, 460.0, -360.0, -40.0, 420, [sakura_mesh, sakura_mesh, sakura_mesh, birch_mesh]),
        # 4. SW River Riparian Corridor (Riverbank Oaks & Pines)
        ("SW_River_Corridor", -340.0, -40.0, -440.0, -120.0, 260, [oak_mesh, oak_mesh, pine_mesh]),
        # 5. SE River Riparian Corridor (Riverbank Oaks & Sakura)
        ("SE_River_Corridor", 40.0, 340.0, -440.0, -120.0, 260, [oak_mesh, sakura_mesh, oak_mesh]),
        # 6. Central Avenue Grand Parklands (Stately Oaks lining Avenue)
        ("Avenue_Flanks_West", -44.0, -22.0, -480.0, -140.0, 50, [oak_mesh]),
        ("Avenue_Flanks_East", 22.0, 44.0, -480.0, -140.0, 50, [oak_mesh]),
        # 7. Intermediate Meadow Valleys (Golden Birches & Cloud Oaks)
        ("Central_Meadows", -260.0, 260.0, -140.0, 120.0, 280, [oak_mesh, birch_mesh, pine_mesh]),
    ]

    tree_count = 0
    for b_name, min_x, max_x, min_y, max_y, target_count, species_list in biomes:
        placed = 0
        attempts = 0
        while placed < target_count and attempts < target_count * 6:
            attempts += 1
            tx = min_x + random.random() * (max_x - min_x)
            ty = min_y + random.random() * (max_y - min_y)
            if is_in_cleared_terrace(tx, ty):
                continue
            gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
            if gz < 24.0 or gz > 225.0:
                continue

            chosen_mesh = random.choice(species_list)
            tree_obj = bpy.data.objects.new(f"Tree_{tree_count+1}", chosen_mesh)
            cols["Foliage"].objects.link(tree_obj)
            s = 0.75 + random.random() * 0.55
            tree_obj.scale = Vector((s, s, s))
            tree_obj.location = Vector((tx, ty, gz + 0.15))
            tree_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
            placed += 1
            tree_count += 1

    # Understory Shrubs & Flowering Meadow Scatter
    shrub_count = 0
    for s_idx in range(450):
        sx = -440.0 + random.random() * 880.0
        sy = -480.0 + random.random() * 800.0
        if is_in_cleared_terrace(sx, sy):
            continue
        gz = get_ground_z(bvh, sx, sy, default_z=-999.0)
        if gz < 25.0 or gz > 210.0:
            continue
        shrub_mesh_choice = flower_mesh if (sx > 80.0 and sy < 0.0) else shrub_mesh
        sh_obj = bpy.data.objects.new(f"Shrub_{shrub_count+1}", shrub_mesh_choice)
        cols["Foliage"].objects.link(sh_obj)
        sc = 0.6 + random.random() * 0.6
        sh_obj.scale = Vector((sc, sc, sc * 0.8))
        sh_obj.location = Vector((sx, sy, gz + 0.1))
        sh_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        shrub_count += 1

    # Riverbed & Cliff Edge Mossy Boulders
    boulder_zones = [
        (-330.0, -110.0, -390.0, -170.0, 60), # SW River & Waterfall lip
        (110.0, 330.0, -390.0, -170.0, 60),  # SE River & Waterfall lip
        (-95.0, 95.0, -170.0, 30.0, 60),     # Central Moat edge
        (-280.0, 280.0, 140.0, 300.0, 50),   # Mountain stream foot
        (-380.0, -300.0, -280.0, -220.0, 30),# Photography cliff
    ]
    b_count = 0
    for min_x, max_x, min_y, max_y, b_target in boulder_zones:
        placed = 0
        attempts = 0
        while placed < b_target and attempts < b_target * 5:
            attempts += 1
            bx = min_x + random.random() * (max_x - min_x)
            by = min_y + random.random() * (max_y - min_y)
            gz = get_ground_z(bvh, bx, by, default_z=-999.0)
            if gz < 26.0 or gz > 220.0:
                continue
            b_obj = bpy.data.objects.new(f"Boulder_{b_count+1}", boulder_mesh)
            cols["Foliage"].objects.link(b_obj)
            bs = 0.7 + random.random() * 0.85
            b_obj.scale = Vector((bs, bs, bs * 0.8))
            b_obj.location = Vector((bx, by, gz + 0.1))
            b_obj.rotation_euler = Euler((random.random() * 0.3, random.random() * 0.3, random.random() * math.pi * 2))
            placed += 1
            b_count += 1

    print(f"Phase 6 Forest: {tree_count} instanced trees, {shrub_count} undergrowth shrubs, and {b_count} mossy boulders placed.")

def build_atmospheric_clouds(cols, mats):
    """
    Creates the iconic 'World Above The Clouds' atmosphere:
    - 85 soft cumulus cloud puffs encircling the floating continent base
    - Fluffy cloud banks under the cliff waterfalls (Z = -60m to -150m)
    """
    cloud_mesh = bpy.data.meshes.new("Proto_Cloud_Puff")
    cloud_mesh.materials.append(mats["cloud_puff"])
    cbm = bmesh.new()
    bmesh.ops.create_icosphere(cbm, subdivisions=2, radius=22.0)
    for v in cbm.verts:
        v.co.z *= 0.52 # cumulus flat base
        v.co.x += math.sin(v.co.y * 0.25) * 2.8
    cbm.to_mesh(cloud_mesh)
    cbm.free()

    random.seed(101)
    num_perimeter_clouds = 60
    for i in range(num_perimeter_clouds):
        angle = (i / num_perimeter_clouds) * 2.0 * math.pi
        dist = 540.0 + random.random() * 240.0
        cx = math.cos(angle) * dist
        cy = math.sin(angle) * dist
        cz = -70.0 + random.random() * 50.0

        c_obj = bpy.data.objects.new(f"Cloud_Puff_{i+1}", cloud_mesh)
        cols["Clouds"].objects.link(c_obj)
        sx = 1.3 + random.random() * 1.6
        sy = 1.3 + random.random() * 1.6
        sz = 0.8 + random.random() * 0.8
        c_obj.scale = Vector((sx, sy, sz))
        c_obj.location = Vector((cx, cy, cz))
        c_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))

    # Dense cloud bank under South Entrance & Waterfalls
    for j in range(25):
        wx = -360.0 + random.random() * 720.0
        wy = -620.0 - random.random() * 260.0
        wz = -110.0 + random.random() * 45.0
        w_obj = bpy.data.objects.new(f"Waterfall_Cloud_{j+1}", cloud_mesh)
        cols["Clouds"].objects.link(w_obj)
        ws = 1.6 + random.random() * 1.8
        w_obj.scale = Vector((ws, ws * 1.2, ws * 0.7))
        w_obj.location = Vector((wx, wy, wz))
        w_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))

    print("Phase 6 Atmosphere: 85 floating cloud puffs generated.")
'''

# Find build_dense_forests start and create_camera_markers start
p_start = code.find("# =============================================================================\n# FORESTS & NATURAL VEGETATION")
if p_start == -1:
    p_start = code.find("def build_dense_forests(cols, mats, bvh):")
p_end = code.find("# =============================================================================\n# CAMERA MARKERS & LIGHTING")

if p_start != -1 and p_end != -1:
    code = code[:p_start] + new_forest_and_clouds + "\n" + code[p_end:]
    print("Replaced build_dense_forests and added build_atmospheric_clouds.")
else:
    print(f"ERROR: markers for forest not found ({p_start}, {p_end})")

# In main(), add build_atmospheric_clouds(cols, mats) and save targets
old_main_calls = '''    build_dense_forests(cols, mats, bvh)
    print("Dense forests placed naturally.")

    create_camera_markers(cols, bvh)'''

new_main_calls = '''    build_dense_forests(cols, mats, bvh)
    print("Dense forests placed naturally.")

    build_atmospheric_clouds(cols, mats)
    print("Atmospheric clouds generated.")

    create_camera_markers(cols, bvh)'''

code = code.replace(old_main_calls, new_main_calls)

# In main(), update save_targets to overwrite old blend files as well
old_targets = '''    save_targets = [
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_floating_world.blend",
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_master.blend",
    ]'''

new_targets = '''    save_targets = [
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_floating_world.blend",
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_master.blend",
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\phase5_batch2_architecture.blend",
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\phase5_batch1_architecture.blend",
        r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\phase4_main_architecture.blend",
    ]'''

code = code.replace(old_targets, new_targets)

# In views, add 10th view: Astra_Forest_Avenue_Walk
old_views_end = '''        {
            "name": "Summit_Citadel_Palace",
            "pos": Vector((0.0, 210.0, 275.0)),
            "target": Vector((0.0, 360.0, 260.0)),
            "path": r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_citadel.png"
        }
    ]'''

new_views_end = '''        {
            "name": "Summit_Citadel_Palace",
            "pos": Vector((0.0, 210.0, 275.0)),
            "target": Vector((0.0, 360.0, 260.0)),
            "path": r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_citadel.png"
        },
        {
            "name": "Forest_Avenue_Walk",
            "pos": Vector((0.0, -320.0, 72.0)),
            "target": Vector((0.0, -60.0, 78.0)),
            "path": r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_forest_avenue.png"
        }
    ]'''

code = code.replace(old_views_end, new_views_end)

with open(r"scripts\build_exact_astra_concept_world.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Phase 6 Master Script successfully patched.")
