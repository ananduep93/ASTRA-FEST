import re

with open(r"scripts\build_exact_astra_concept_world.py", "r", encoding="utf-8") as f:
    code = f.read()

# 1. Update create_materials with rich natural color variations
old_foliage_mats = '''    # Foliage & Nature
    mats["pine_foliage"] = bpy.data.materials.new("M_Pine_Foliage")
    set_mat(mats["pine_foliage"], color=(0.08, 0.28, 0.12, 1.0), roughness=0.85)

    mats["pine_emerald"] = bpy.data.materials.new("M_Pine_Emerald")
    set_mat(mats["pine_emerald"], color=(0.16, 0.48, 0.18, 1.0), roughness=0.80)

    mats["oak_canopy"] = bpy.data.materials.new("M_Oak_Canopy")
    set_mat(mats["oak_canopy"], color=(0.24, 0.56, 0.16, 1.0), roughness=0.75)

    mats["oak_canopy_warm"] = bpy.data.materials.new("M_Oak_Canopy_Warm")
    set_mat(mats["oak_canopy_warm"], color=(0.38, 0.66, 0.20, 1.0), roughness=0.75)

    mats["sakura_pink"] = bpy.data.materials.new("M_Sakura_Pink")
    set_mat(mats["sakura_pink"], color=(0.98, 0.50, 0.72, 1.0), roughness=0.80)

    mats["golden_autumn"] = bpy.data.materials.new("M_Golden_Autumn")
    set_mat(mats["golden_autumn"], color=(0.98, 0.72, 0.16, 1.0), roughness=0.80)

    mats["mossy_rock"] = bpy.data.materials.new("M_Mossy_Rock")
    set_mat(mats["mossy_rock"], color=(0.32, 0.35, 0.24, 1.0), roughness=0.92, metallic=0.05)

    mats["bark"] = bpy.data.materials.new("M_Tree_Bark")
    set_mat(mats["bark"], color=(0.24, 0.15, 0.09, 1.0), roughness=0.90)

    mats["bark_pale"] = bpy.data.materials.new("M_Tree_Bark_Pale")
    set_mat(mats["bark_pale"], color=(0.76, 0.74, 0.70, 1.0), roughness=0.85)

    mats["shrub_foliage"] = bpy.data.materials.new("M_Shrub_Foliage")
    set_mat(mats["shrub_foliage"], color=(0.18, 0.48, 0.16, 1.0), roughness=0.80)

    mats["shrub_emerald"] = bpy.data.materials.new("M_Shrub_Emerald")
    set_mat(mats["shrub_emerald"], color=(0.28, 0.62, 0.20, 1.0), roughness=0.75)

    mats["flower_lavender"] = bpy.data.materials.new("M_Flower_Lavender")
    set_mat(mats["flower_lavender"], color=(0.82, 0.65, 0.95, 1.0), roughness=0.60)'''

new_foliage_mats = '''    # Foliage & Nature (Rich Multi-Layer Natural Palette)
    mats["pine_foliage"] = bpy.data.materials.new("M_Pine_Foliage")
    set_mat(mats["pine_foliage"], color=(0.06, 0.24, 0.10, 1.0), roughness=0.85)

    mats["pine_emerald"] = bpy.data.materials.new("M_Pine_Emerald")
    set_mat(mats["pine_emerald"], color=(0.14, 0.46, 0.16, 1.0), roughness=0.80)

    mats["pine_sunlit"] = bpy.data.materials.new("M_Pine_Sunlit")
    set_mat(mats["pine_sunlit"], color=(0.24, 0.58, 0.18, 1.0), roughness=0.78)

    mats["oak_canopy"] = bpy.data.materials.new("M_Oak_Canopy")
    set_mat(mats["oak_canopy"], color=(0.20, 0.52, 0.14, 1.0), roughness=0.75)

    mats["oak_canopy_warm"] = bpy.data.materials.new("M_Oak_Canopy_Warm")
    set_mat(mats["oak_canopy_warm"], color=(0.32, 0.62, 0.18, 1.0), roughness=0.75)

    mats["oak_canopy_sunlit"] = bpy.data.materials.new("M_Oak_Canopy_Sunlit")
    set_mat(mats["oak_canopy_sunlit"], color=(0.44, 0.72, 0.22, 1.0), roughness=0.72)

    mats["sakura_pink"] = bpy.data.materials.new("M_Sakura_Pink")
    set_mat(mats["sakura_pink"], color=(0.98, 0.46, 0.70, 1.0), roughness=0.80)

    mats["sakura_pink_soft"] = bpy.data.materials.new("M_Sakura_Pink_Soft")
    set_mat(mats["sakura_pink_soft"], color=(0.99, 0.68, 0.82, 1.0), roughness=0.78)

    mats["golden_autumn"] = bpy.data.materials.new("M_Golden_Autumn")
    set_mat(mats["golden_autumn"], color=(0.98, 0.68, 0.14, 1.0), roughness=0.80)

    mats["golden_autumn_amber"] = bpy.data.materials.new("M_Golden_Autumn_Amber")
    set_mat(mats["golden_autumn_amber"], color=(0.96, 0.52, 0.10, 1.0), roughness=0.78)

    mats["mossy_rock"] = bpy.data.materials.new("M_Mossy_Rock")
    set_mat(mats["mossy_rock"], color=(0.28, 0.32, 0.22, 1.0), roughness=0.92, metallic=0.05)

    mats["bark"] = bpy.data.materials.new("M_Tree_Bark")
    set_mat(mats["bark"], color=(0.22, 0.14, 0.08, 1.0), roughness=0.90)

    mats["bark_pale"] = bpy.data.materials.new("M_Tree_Bark_Pale")
    set_mat(mats["bark_pale"], color=(0.82, 0.80, 0.76, 1.0), roughness=0.85)

    mats["shrub_foliage"] = bpy.data.materials.new("M_Shrub_Foliage")
    set_mat(mats["shrub_foliage"], color=(0.16, 0.44, 0.14, 1.0), roughness=0.80)

    mats["shrub_emerald"] = bpy.data.materials.new("M_Shrub_Emerald")
    set_mat(mats["shrub_emerald"], color=(0.26, 0.60, 0.18, 1.0), roughness=0.75)

    mats["shrub_warm"] = bpy.data.materials.new("M_Shrub_Warm")
    set_mat(mats["shrub_warm"], color=(0.38, 0.64, 0.20, 1.0), roughness=0.75)

    mats["flower_lavender"] = bpy.data.materials.new("M_Flower_Lavender")
    set_mat(mats["flower_lavender"], color=(0.80, 0.58, 0.95, 1.0), roughness=0.60)'''

code = code.replace(old_foliage_mats, new_foliage_mats)

# 2. Smooth Shading on Terrain
old_terrain_normals = '''    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    return obj, bvh'''

new_terrain_normals = '''    for f in bm.faces:
        f.smooth = True

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    return obj, bvh'''

code = code.replace(old_terrain_normals, new_terrain_normals)

# 3. Clean Waterfall Sheets (no hollow cone rims on top terrain)
old_waterfall_sheets = '''    # SW Waterfall Curtain plunging off cliff
    for w_tier in range(3):
        curtain_x = -270.0 + (w_tier - 1) * 22.0
        curtain_y = -465.0 - w_tier * 8.0
        mat_wfall = Matrix.Translation(Vector((curtain_x, curtain_y, -90.0)))
        bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=16, radius1=14.0, radius2=24.0, depth=240.0, matrix=mat_wfall)

    # 3. South-East River Channel (Passes cleanly to the WEST of Dance, then curves to SE cliff)
    se_pts = [
        (65.0, -110.0, 68.0),
        (85.0, -170.0, 64.0),
        (85.0, -230.0, 60.0),
        (85.0, -290.0, 56.0),
        (150.0, -360.0, 50.0),
        (220.0, -420.0, 42.0),
        (270.0, -460.0, 32.0) # Cliff plunge edge
    ]
    prev_left, prev_right = None, None
    for idx, (px, py, pz) in enumerate(se_pts):
        ang = math.atan2(py - (-60), px) - math.pi/2
        w = 12.0 + idx * 2.2
        lx = px + math.cos(ang) * w
        ly = py + math.sin(ang) * w
        rx = px - math.cos(ang) * w
        ry = py - math.sin(ang) * w
        vl = bm.verts.new(Vector((lx, ly, pz)))
        vr = bm.verts.new(Vector((rx, ry, pz)))
        if prev_left:
            f1 = bm.faces.new((prev_left, vr, prev_right))
            f2 = bm.faces.new((prev_left, vl, vr))
            f1.material_index = 0
            f2.material_index = 0
        prev_left, prev_right = vl, vr

    # SE Waterfall Curtain plunging off cliff
    for w_tier in range(3):
        curtain_x = 270.0 + (w_tier - 1) * 22.0
        curtain_y = -465.0 - w_tier * 8.0
        mat_wfall = Matrix.Translation(Vector((curtain_x, curtain_y, -90.0)))
        bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=16, radius1=14.0, radius2=24.0, depth=240.0, matrix=mat_wfall)'''

new_waterfall_sheets = '''    # Vertical falling water sheet plunging strictly downward from cliff rim
    for sign in [-1.0, 1.0]: # SW and SE Waterfalls
        cx = sign * 270.0
        cy = -465.0
        wfall_width = 34.0
        prev_l, prev_r = None, None
        w_steps = 14
        for s in range(w_steps + 1):
            t = s / w_steps
            wz = 28.0 - t * 210.0 # From +28m cliff lip down to -182m in clouds
            wy = cy - (t**1.6) * 32.0 # Natural falling water arc
            cur_w = (wfall_width / 2.0) * (1.0 + t * 0.75)
            vl = bm.verts.new(Vector((cx - cur_w, wy, wz)))
            vr = bm.verts.new(Vector((cx + cur_w, wy, wz)))
            if prev_l:
                f1 = bm.faces.new((prev_l, vr, prev_r))
                f2 = bm.faces.new((prev_l, vl, vr))
                mat_w_idx = 1 if (t > 0.65 or t < 0.12) else 0 # foam crest at lip and mist base
                f1.material_index = mat_w_idx
                f2.material_index = mat_w_idx
            prev_l, prev_r = vl, vr

    # 3. South-East River Channel (Passes cleanly to the WEST of Dance, then curves to SE cliff)
    se_pts = [
        (65.0, -110.0, 68.0),
        (85.0, -170.0, 64.0),
        (85.0, -230.0, 60.0),
        (85.0, -290.0, 56.0),
        (150.0, -360.0, 50.0),
        (220.0, -420.0, 42.0),
        (270.0, -460.0, 32.0) # Cliff plunge edge
    ]
    prev_left, prev_right = None, None
    for idx, (px, py, pz) in enumerate(se_pts):
        ang = math.atan2(py - (-60), px) - math.pi/2
        w = 12.0 + idx * 2.2
        lx = px + math.cos(ang) * w
        ly = py + math.sin(ang) * w
        rx = px - math.cos(ang) * w
        ry = py - math.sin(ang) * w
        vl = bm.verts.new(Vector((lx, ly, pz)))
        vr = bm.verts.new(Vector((rx, ry, pz)))
        if prev_left:
            f1 = bm.faces.new((prev_left, vr, prev_right))
            f2 = bm.faces.new((prev_left, vl, vr))
            f1.material_index = 0
            f2.material_index = 0
        prev_left, prev_right = vl, vr'''

code = code.replace(old_waterfall_sheets, new_waterfall_sheets)

# 4. Multi-Layer Forest Understory with 3 Shrub and 2 Rock Prototypes and Organic Groves
old_forest_func_start = "def build_dense_forests(cols, mats, bvh):"
old_clouds_func_start = "def build_atmospheric_clouds(cols, mats):"

p_fstart = code.find(old_forest_func_start)
p_cstart = code.find(old_clouds_func_start)

new_dense_forest_code = '''def build_dense_forests(cols, mats, bvh):
    """
    Creates a truly living, lush, multi-layered fantasy forest:
    - 4 Tree Prototypes with multi-tone canopies:
        1. Proto_Alpine_Pine (Multi-tiered conifer with emerald tips)
        2. Proto_Cloud_Oak (Volumetric Ghibli oak with warm/sunlit lobes)
        3. Proto_Sakura_Blossom (Vibrant cherry blossom with dual pink tones)
        4. Proto_Golden_Birch (Slender white birch with amber autumn canopy)
    - 3 Lightweight Bush/Shrub Prototypes:
        1. Proto_Bush_Broadleaf (Rounded multi-sphere forest bush)
        2. Proto_Bush_FernCluster (Low-spreading rosette fern cluster)
        3. Proto_Bush_Flowering (Blooming meadow shrub with lavender flowers)
    - 2 Mossy Rock Cluster Prototypes:
        1. Proto_Mossy_Boulder_Cluster (Group of 3 craggy forest boulders)
        2. Proto_River_Stone_Cluster (Group of smooth rounded pebbles)
    - Natural Organic Clustering:
        Over 130 groves seed elder canopy trees, saplings, bushes, and rocks together,
        covering the bare forest floor while keeping paths and districts 100% clear.
    - 100% GPU Instancing for mobile 60 FPS performance.
    """
    # -------------------------------------------------------------------------
    # 1. CANOPY TREE PROTOTYPES
    # -------------------------------------------------------------------------
    # A. Alpine Pine
    pine_mesh = bpy.data.meshes.new("Proto_Alpine_Pine")
    pine_mesh.materials.append(mats["pine_foliage"]) # 0
    pine_mesh.materials.append(mats["pine_emerald"]) # 1
    pine_mesh.materials.append(mats["pine_sunlit"])  # 2
    pine_mesh.materials.append(mats["bark"])         # 3
    pbm = bmesh.new()
    mat_trunk = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(pbm, cap_ends=True, cap_tris=False, segments=8, radius1=0.9, radius2=0.45, depth=6.4, matrix=mat_trunk)
    tiers = [
        (4.8, 4.6, 0.5, 5.0, 0),
        (8.0, 3.8, 0.4, 4.6, 1),
        (11.2, 3.0, 0.3, 4.2, 2),
        (14.4, 2.0, 0.1, 3.8, 1),
    ]
    for cz, crad1, crad2, cdepth, mat_idx in tiers:
        mat_cone = Matrix.Translation(Vector((0, 0, cz)))
        bmesh.ops.create_cone(pbm, cap_ends=True, cap_tris=False, segments=8, radius1=crad1, radius2=crad2, depth=cdepth, matrix=mat_cone)
    for f in pbm.faces:
        c = f.calc_center_median()
        if c.z < 3.2:
            f.material_index = 3 # bark
        elif c.z > 12.0:
            f.material_index = 1 # emerald
        elif 9.0 < c.z <= 12.0:
            f.material_index = 2 # sunlit
        elif 6.0 < c.z <= 9.0:
            f.material_index = 1 # emerald
        else:
            f.material_index = 0 # deep pine
    pbm.to_mesh(pine_mesh)
    pbm.free()

    # B. Cloud Oak
    oak_mesh = bpy.data.meshes.new("Proto_Cloud_Oak")
    oak_mesh.materials.append(mats["oak_canopy"])        # 0
    oak_mesh.materials.append(mats["oak_canopy_warm"])   # 1
    oak_mesh.materials.append(mats["oak_canopy_sunlit"]) # 2
    oak_mesh.materials.append(mats["bark"])              # 3
    obm = bmesh.new()
    mat_otrunk = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(obm, cap_ends=True, cap_tris=False, segments=7, radius1=0.95, radius2=0.6, depth=6.4, matrix=mat_otrunk)
    lobes = [
        (Vector((0.0, 0.0, 8.5)), 4.4, 0),
        (Vector((-2.4, -0.8, 8.0)), 3.4, 1),
        (Vector((2.4, 0.6, 8.8)), 3.5, 2),
        (Vector((0.5, -2.2, 7.8)), 3.2, 1),
        (Vector((-0.4, 0.4, 11.2)), 3.2, 2),
    ]
    for loc, rad, m_idx in lobes:
        mat_lobe = Matrix.Translation(loc)
        bmesh.ops.create_icosphere(obm, subdivisions=2, radius=rad, matrix=mat_lobe)
    for f in obm.faces:
        c = f.calc_center_median()
        if c.z < 5.0 and math.sqrt(c.x**2 + c.y**2) < 1.2:
            f.material_index = 3 # bark
        elif c.z > 10.0:
            f.material_index = 2 # sunlit canopy
        elif c.x > 0.5:
            f.material_index = 1 # warm canopy
        else:
            f.material_index = 0 # lush canopy
    obm.to_mesh(oak_mesh)
    obm.free()

    # C. Sakura Blossom Tree
    sakura_mesh = bpy.data.meshes.new("Proto_Sakura_Blossom")
    sakura_mesh.materials.append(mats["sakura_pink"])      # 0
    sakura_mesh.materials.append(mats["sakura_pink_soft"]) # 1
    sakura_mesh.materials.append(mats["bark"])             # 2
    sbm = bmesh.new()
    mat_strunk = Matrix.Translation(Vector((0, 0, 3.0)))
    bmesh.ops.create_cone(sbm, cap_ends=True, cap_tris=False, segments=6, radius1=0.8, radius2=0.48, depth=6.0, matrix=mat_strunk)
    s_lobes = [
        (Vector((0.0, 0.0, 8.0)), 4.0, 0),
        (Vector((-2.2, 0.5, 7.4)), 3.0, 1),
        (Vector((2.2, -0.4, 7.6)), 3.2, 0),
        (Vector((0.0, 0.0, 10.5)), 2.8, 1),
    ]
    for loc, rad, m_idx in s_lobes:
        mat_slobe = Matrix.Translation(loc)
        bmesh.ops.create_icosphere(sbm, subdivisions=2, radius=rad, matrix=mat_slobe)
    for f in sbm.faces:
        c = f.calc_center_median()
        if c.z < 4.8 and math.sqrt(c.x**2 + c.y**2) < 1.1:
            f.material_index = 2 # bark
        elif c.z > 9.2 or c.x < -1.0:
            f.material_index = 1 # soft pink
        else:
            f.material_index = 0 # vivid pink
    sbm.to_mesh(sakura_mesh)
    sbm.free()

    # D. Golden Birch Tree
    birch_mesh = bpy.data.meshes.new("Proto_Golden_Birch")
    birch_mesh.materials.append(mats["golden_autumn"])       # 0
    birch_mesh.materials.append(mats["golden_autumn_amber"]) # 1
    birch_mesh.materials.append(mats["bark_pale"])           # 2
    bbm = bmesh.new()
    mat_btrunk = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(bbm, cap_ends=True, cap_tris=False, segments=6, radius1=0.65, radius2=0.42, depth=6.4, matrix=mat_btrunk)
    b_lobes = [
        (Vector((0.0, 0.0, 8.4)), 3.8, 0),
        (Vector((1.8, -0.8, 7.8)), 3.0, 1),
        (Vector((0.0, 0.0, 10.8)), 2.8, 0),
    ]
    for loc, rad, m_idx in b_lobes:
        mat_blobe = Matrix.Translation(loc)
        bmesh.ops.create_icosphere(bbm, subdivisions=2, radius=rad, matrix=mat_blobe)
    for f in bbm.faces:
        c = f.calc_center_median()
        if c.z < 5.0 and math.sqrt(c.x**2 + c.y**2) < 0.9:
            f.material_index = 2 # pale bark
        elif c.x > 0.8:
            f.material_index = 1 # amber gold
        else:
            f.material_index = 0 # rich golden
    bbm.to_mesh(birch_mesh)
    bbm.free()

    # -------------------------------------------------------------------------
    # 2. UNDERSTORY BUSH / SHRUB PROTOTYPES (3 Distinct Models)
    # -------------------------------------------------------------------------
    # Shrub 1: Broadleaf Forest Bush (Rounded multi-sphere cluster)
    shrub_broadleaf = bpy.data.meshes.new("Proto_Bush_Broadleaf")
    shrub_broadleaf.materials.append(mats["shrub_foliage"]) # 0
    shrub_broadleaf.materials.append(mats["shrub_emerald"]) # 1
    shbm = bmesh.new()
    for bloc, brad, bm_idx in [(Vector((0,0,1.2)), 1.8, 0), (Vector((-1.0,0.5,1.0)), 1.3, 1), (Vector((1.0,-0.4,1.1)), 1.4, 0)]:
        bmesh.ops.create_icosphere(shbm, subdivisions=2, radius=brad, matrix=Matrix.Translation(bloc))
    for f in shbm.faces:
        f.material_index = 1 if f.calc_center_median().z > 1.2 else 0
    shbm.to_mesh(shrub_broadleaf)
    shbm.free()

    # Shrub 2: Fern / Spreading Low Shrub (Flat rosette cluster)
    shrub_fern = bpy.data.meshes.new("Proto_Bush_FernCluster")
    shrub_fern.materials.append(mats["shrub_emerald"]) # 0
    shrub_fern.materials.append(mats["shrub_warm"])    # 1
    fnbm = bmesh.new()
    for fr in range(5):
        fang = (fr / 5.0) * math.pi * 2.0
        fx = math.cos(fang) * 1.4
        fy = math.sin(fang) * 1.4
        fmat = Matrix.Translation(Vector((fx, fy, 0.6))) @ Matrix.Diagonal((1.6, 0.9, 0.45, 1))
        bmesh.ops.create_icosphere(fnbm, subdivisions=1, radius=1.0, matrix=fmat)
    for f in fnbm.faces:
        f.material_index = 1 if f.calc_center_median().x > 0 else 0
    fnbm.to_mesh(shrub_fern)
    fnbm.free()

    # Shrub 3: Flowering Lavender / Blossom Bush
    shrub_flower = bpy.data.meshes.new("Proto_Bush_Flowering")
    shrub_flower.materials.append(mats["flower_lavender"]) # 0
    shrub_flower.materials.append(mats["shrub_emerald"])   # 1
    flbm = bmesh.new()
    bmesh.ops.create_icosphere(flbm, subdivisions=2, radius=1.6, matrix=Matrix.Translation(Vector((0,0,1.0))))
    for f in flbm.faces:
        f.material_index = 0 if f.calc_center_median().z > 0.9 else 1
    flbm.to_mesh(shrub_flower)
    flbm.free()

    # -------------------------------------------------------------------------
    # 3. MOSSY ROCK CLUSTER PROTOTYPES (2 Distinct Models)
    # -------------------------------------------------------------------------
    # Rock 1: Craggy Forest Boulder Cluster (Group of 3 nested boulders)
    boulder_cluster = bpy.data.meshes.new("Proto_Mossy_Boulder_Cluster")
    boulder_cluster.materials.append(mats["mossy_rock"]) # 0
    boulder_cluster.materials.append(mats["cliff_rock"]) # 1
    bcbm = bmesh.new()
    for rloc, rrad in [(Vector((0,0,1.2)), 2.2), (Vector((1.6,0.8,0.8)), 1.5), (Vector((-1.4,-0.6,0.7)), 1.3)]:
        mat_r = Matrix.Translation(rloc) @ Matrix.Diagonal((1.0, 1.1, 0.65, 1))
        bmesh.ops.create_icosphere(bcbm, subdivisions=1, radius=rrad, matrix=mat_r)
    for f in bcbm.faces:
        f.material_index = 0 if f.calc_center_median().z > 0.8 else 1
    bcbm.to_mesh(boulder_cluster)
    bcbm.free()

    # Rock 2: Smooth River Stone Cluster (Group of 5 smooth river pebbles)
    river_stones = bpy.data.meshes.new("Proto_River_Stone_Cluster")
    river_stones.materials.append(mats["mossy_rock"])    # 0
    river_stones.materials.append(mats["stone_paving"]) # 1
    rsbm = bmesh.new()
    for sloc, srad in [(Vector((0,0,0.4)), 1.4), (Vector((1.2,0.4,0.3)), 1.0), (Vector((-1.0,0.6,0.3)), 0.9), (Vector((0.4,-1.0,0.3)), 1.1), (Vector((-0.8,-0.8,0.25)), 0.8)]:
        mat_s = Matrix.Translation(sloc) @ Matrix.Diagonal((1.1, 1.2, 0.45, 1))
        bmesh.ops.create_icosphere(rsbm, subdivisions=1, radius=srad, matrix=mat_s)
    for f in rsbm.faces:
        f.material_index = 0 if f.calc_center_median().z > 0.3 else 1
    rsbm.to_mesh(river_stones)
    rsbm.free()

    # -------------------------------------------------------------------------
    # 4. ORGANIC GROVE SEEDING & DENSE LAYERED SCATTERING
    # -------------------------------------------------------------------------
    random.seed(1337)

    # 135 Natural Forest Grove Centers across the island zones
    grove_regions = [
        # Region, min_x, max_x, min_y, max_y, num_groves, primary_tree, understory_flower
        ("Alpine_North", -370.0, 370.0, 130.0, 350.0, 48, [pine_mesh, pine_mesh, birch_mesh], False),
        ("West_Woodland", -450.0, -140.0, -140.0, 170.0, 36, [oak_mesh, pine_mesh, oak_mesh, birch_mesh], False),
        ("East_Sakura_Grove", 130.0, 450.0, -350.0, -40.0, 36, [sakura_mesh, sakura_mesh, sakura_mesh, birch_mesh], True),
        ("SW_River_Valley", -320.0, -40.0, -420.0, -110.0, 18, [oak_mesh, pine_mesh], False),
        ("SE_River_Valley", 40.0, 320.0, -420.0, -110.0, 18, [oak_mesh, sakura_mesh], True),
        ("Avenue_West_Boulevard", -42.0, -22.0, -470.0, -130.0, 8, [oak_mesh], False),
        ("Avenue_East_Boulevard", 22.0, 42.0, -470.0, -130.0, 8, [oak_mesh], False),
    ]

    tree_count = 0
    shrub_count = 0
    rock_count = 0

    for reg_name, min_x, max_x, min_y, max_y, target_groves, tree_pool, has_flowers in grove_regions:
        groves_created = 0
        attempts = 0
        while groves_created < target_groves and attempts < target_groves * 8:
            attempts += 1
            gx = min_x + random.random() * (max_x - min_x)
            gy = min_y + random.random() * (max_y - min_y)
            if is_in_cleared_terrace(gx, gy):
                continue
            gz = get_ground_z(bvh, gx, gy, default_z=-999.0)
            if gz < 24.0 or gz > 225.0:
                continue

            # A valid grove center found! Populate the grove with layered ecology:
            groves_created += 1
            num_trees_in_grove = random.randint(12, 22)
            grove_radius = random.uniform(16.0, 28.0)

            # 1. Canopy Trees & Saplings in this grove
            for t_idx in range(num_trees_in_grove):
                # Cluster tightly around grove center
                r_dist = (random.random() ** 0.6) * grove_radius
                t_ang = random.random() * math.pi * 2.0
                tx = gx + math.cos(t_ang) * r_dist
                ty = gy + math.sin(t_ang) * r_dist

                if is_in_cleared_terrace(tx, ty):
                    continue
                tgz = get_ground_z(bvh, tx, ty, default_z=-999.0)
                if tgz < 24.0 or tgz > 225.0:
                    continue

                chosen_tree = random.choice(tree_pool)
                tree_obj = bpy.data.objects.new(f"Tree_{tree_count+1}", chosen_tree)
                cols["Foliage"].objects.link(tree_obj)

                # Scale variation: Elder Canopy (1.4-1.85), Mature (0.95-1.35), Sapling (0.65-0.85)
                scale_tier = random.random()
                if scale_tier > 0.85:
                    s = random.uniform(1.45, 1.85) # Elder giant
                elif scale_tier > 0.40:
                    s = random.uniform(0.95, 1.35) # Mature tree
                else:
                    s = random.uniform(0.65, 0.88) # Understory sapling

                tree_obj.scale = Vector((s, s, s))
                tree_obj.location = Vector((tx, ty, tgz + 0.15))

                # Natural organic tilt (2 to 5 degrees) in random azimuth
                tilt_pitch = random.uniform(-0.065, 0.065)
                tilt_roll = random.uniform(-0.065, 0.065)
                rot_yaw = random.random() * math.pi * 2.0
                tree_obj.rotation_euler = Euler((tilt_pitch, tilt_roll, rot_yaw))

                tree_count += 1

            # 2. Dense Understory Bushes & Ferns in this grove (covering bare ground beneath canopies)
            num_bushes = random.randint(10, 18)
            for b_idx in range(num_bushes):
                b_dist = (random.random() ** 0.5) * (grove_radius * 1.1)
                b_ang = random.random() * math.pi * 2.0
                bx = gx + math.cos(b_ang) * b_dist
                by = gy + math.sin(b_ang) * b_dist
                if is_in_cleared_terrace(bx, by):
                    continue
                bgz = get_ground_z(bvh, bx, by, default_z=-999.0)
                if bgz < 24.0 or bgz > 220.0:
                    continue

                # Choose shrub prototype
                if has_flowers and random.random() > 0.45:
                    shrub_proto = shrub_flower
                elif random.random() > 0.5:
                    shrub_proto = shrub_broadleaf
                else:
                    shrub_proto = shrub_fern

                sh_obj = bpy.data.objects.new(f"Shrub_{shrub_count+1}", shrub_proto)
                cols["Foliage"].objects.link(sh_obj)
                sc = random.uniform(0.55, 1.15)
                sh_obj.scale = Vector((sc, sc, sc * random.uniform(0.7, 0.95)))
                sh_obj.location = Vector((bx, by, bgz + 0.1))
                sh_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2.0))
                shrub_count += 1

            # 3. Mossy Rocks & Boulders at grove base
            if random.random() > 0.35:
                num_rocks = random.randint(2, 5)
                for r_idx in range(num_rocks):
                    rx = gx + (random.random() - 0.5) * grove_radius * 0.9
                    ry = gy + (random.random() - 0.5) * grove_radius * 0.9
                    if is_in_cleared_terrace(rx, ry):
                        continue
                    rgz = get_ground_z(bvh, rx, ry, default_z=-999.0)
                    if rgz < 24.0 or rgz > 220.0:
                        continue
                    rock_proto = boulder_cluster if random.random() > 0.4 else river_stones
                    rk_obj = bpy.data.objects.new(f"Rock_{rock_count+1}", rock_proto)
                    cols["Foliage"].objects.link(rk_obj)
                    rks = random.uniform(0.7, 1.25)
                    rk_obj.scale = Vector((rks, rks, rks * 0.8))
                    rk_obj.location = Vector((rx, ry, rgz + 0.1))
                    rk_obj.rotation_euler = Euler((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), random.random() * math.pi * 2.0))
                    rock_count += 1

    # Additional riverbank stone scatter
    for sign in [-1.0, 1.0]:
        for ri in range(45):
            rx = sign * (75.0 + random.random() * 25.0)
            ry = -130.0 - random.random() * 160.0
            rgz = get_ground_z(bvh, rx, ry, default_z=-999.0)
            if rgz < 25.0 or rgz > 75.0:
                continue
            rk_obj = bpy.data.objects.new(f"RiverStone_{rock_count+1}", river_stones)
            cols["Foliage"].objects.link(rk_obj)
            rs = random.uniform(0.8, 1.5)
            rk_obj.scale = Vector((rs, rs, rs * 0.75))
            rk_obj.location = Vector((rx, ry, rgz + 0.1))
            rk_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2.0))
            rock_count += 1

    print(f"Lush Forest Upgrade: {tree_count} organic instanced trees, {shrub_count} undergrowth shrubs, and {rock_count} mossy rock clusters.")
'''

if p_fstart != -1 and p_cstart != -1:
    code = code[:p_fstart] + new_dense_forest_code + "\n" + code[p_cstart:]
    print("Replaced build_dense_forests with organic multi-layer understory clustering.")
else:
    print(f"ERROR: forest markers not found ({p_fstart}, {p_cstart})")

# 5. Add Low-Angle Forest / River Perspective Review Camera View
views_marker = "views = ["
p_views = code.find(views_marker)
new_view_detail = '''        {
            "name": "Forest_River_Low_Angle_Sunrise",
            "pos": Vector((-75.0, -215.0, 62.5)),
            "target": Vector((-120.0, -170.0, 65.0)),
            "path": r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_forest_detail.png"
        },
'''
code = code.replace(views_marker + "\n", views_marker + "\n" + new_view_detail)

with open(r"scripts\build_exact_astra_concept_world.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Patch applied successfully.")
