import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler

def create_procedural_materials():
    mats = {}

    # -------------------------------------------------------------------------
    # 1. REALISTIC MULTI-TONE TERRAIN MATERIAL (NATURAL MEADOW & SLOPE VARIATION)
    # -------------------------------------------------------------------------
    mat_grass = bpy.data.materials.new("M_Terrain_Grass_Realistic")
    mat_grass.use_nodes = True
    nt = mat_grass.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    node_out = nodes.new("ShaderNodeOutputMaterial")
    node_out.location = (1100, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (800, 0)
    bsdf.inputs["Roughness"].default_value = 0.80
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    links.new(bsdf.outputs["BSDF"], node_out.inputs["Surface"])

    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-900, 200)

    # Macro Organic Patch Noise (Scale = 0.025: 40-meter natural landscape zones)
    noise_macro = nodes.new("ShaderNodeTexNoise")
    noise_macro.location = (-650, 300)
    noise_macro.inputs["Scale"].default_value = 0.025
    noise_macro.inputs["Detail"].default_value = 4.0
    noise_macro.inputs["Roughness"].default_value = 0.55
    links.new(geom.outputs["Position"], noise_macro.inputs["Vector"])

    # Medium Meadow Noise (Scale = 0.12: 8-meter grass patches)
    noise_med = nodes.new("ShaderNodeTexNoise")
    noise_med.location = (-650, 50)
    noise_med.inputs["Scale"].default_value = 0.12
    noise_med.inputs["Detail"].default_value = 3.0
    links.new(geom.outputs["Position"], noise_med.inputs["Vector"])

    # Combine macro & medium
    mix_noise = nodes.new("ShaderNodeMix")
    mix_noise.data_type = 'FLOAT'
    mix_noise.location = (-400, 200)
    mix_noise.inputs[0].default_value = 0.65
    links.new(noise_macro.outputs["Fac"], mix_noise.inputs[2])
    links.new(noise_med.outputs["Fac"], mix_noise.inputs[3])

    # ColorRamp for Rich Natural Grass Palette
    ramp_grass = nodes.new("ShaderNodeValToRGB")
    ramp_grass.location = (-150, 250)
    ramp_grass.color_ramp.elements[0].position = 0.0
    ramp_grass.color_ramp.elements[0].color = (0.05, 0.22, 0.06, 1.0) # Deep forest shadow pine grass
    el1 = ramp_grass.color_ramp.elements.new(0.32)
    el1.color = (0.10, 0.38, 0.09, 1.0) # Fresh meadow emerald
    el2 = ramp_grass.color_ramp.elements.new(0.65)
    el2.color = (0.22, 0.50, 0.12, 1.0) # Warm sunlit grass
    ramp_grass.color_ramp.elements[-1].position = 1.0
    ramp_grass.color_ramp.elements[-1].color = (0.38, 0.58, 0.15, 1.0) # Golden sunlit tips
    links.new(mix_noise.outputs[0], ramp_grass.inputs["Fac"])

    # Slope-based Rock & Soil Transition
    sep_xyz = nodes.new("ShaderNodeSeparateXYZ")
    sep_xyz.location = (-650, -200)
    links.new(geom.outputs["Normal"], sep_xyz.inputs["Vector"])

    ramp_slope = nodes.new("ShaderNodeValToRGB")
    ramp_slope.location = (-350, -200)
    ramp_slope.color_ramp.elements[0].position = 0.68 # Steep slope = exposed rock
    ramp_slope.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_slope.color_ramp.elements[1].position = 0.84 # Gentle slope / flat = lush grass
    ramp_slope.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(sep_xyz.outputs["Z"], ramp_slope.inputs["Fac"])

    # Rock & Earth color for cliff slopes
    mix_slope = nodes.new("ShaderNodeMix")
    mix_slope.data_type = 'RGBA'
    mix_slope.location = (200, 100)
    mix_slope.inputs[6].default_value = (0.24, 0.20, 0.17, 1.0) # Earthy cliff rock
    links.new(ramp_slope.outputs["Color"], mix_slope.inputs[0])
    links.new(ramp_grass.outputs["Color"], mix_slope.inputs[7])
    links.new(mix_slope.outputs[2], bsdf.inputs["Base Color"])

    # Micro bump relief for natural terrain
    bump_terrain = nodes.new("ShaderNodeBump")
    bump_terrain.location = (450, -150)
    bump_terrain.inputs["Strength"].default_value = 0.22
    bump_terrain.inputs["Distance"].default_value = 0.15
    links.new(noise_med.outputs["Fac"], bump_terrain.inputs["Height"])
    links.new(bump_terrain.outputs["Normal"], bsdf.inputs["Normal"])

    mats["terrain_grass"] = mat_grass

    # -------------------------------------------------------------------------
    # 2. REALISTIC TREE BARK (VERTICAL FURROWS & TEXTURE)
    # -------------------------------------------------------------------------
    mat_bark = bpy.data.materials.new("M_Tree_Bark_Realistic")
    mat_bark.use_nodes = True
    b_nt = mat_bark.node_tree
    b_nodes = b_nt.nodes
    b_links = b_nt.links
    b_nodes.clear()

    b_out = b_nodes.new("ShaderNodeOutputMaterial")
    b_out.location = (800, 0)
    b_bsdf = b_nodes.new("ShaderNodeBsdfPrincipled")
    b_bsdf.location = (500, 0)
    b_bsdf.inputs["Roughness"].default_value = 0.88
    b_links.new(b_bsdf.outputs["BSDF"], b_out.inputs["Surface"])

    b_geom = b_nodes.new("ShaderNodeNewGeometry")
    b_geom.location = (-600, 100)
    b_map = b_nodes.new("ShaderNodeMapping")
    b_map.location = (-400, 100)
    b_map.inputs["Scale"].default_value = (6.0, 6.0, 1.0) # Stretched along trunk Z
    b_links.new(b_geom.outputs["Position"], b_map.inputs["Vector"])

    b_noise = b_nodes.new("ShaderNodeTexNoise")
    b_noise.location = (-200, 100)
    b_noise.inputs["Scale"].default_value = 3.5
    b_noise.inputs["Detail"].default_value = 4.0
    b_noise.inputs["Roughness"].default_value = 0.65
    b_links.new(b_map.outputs["Vector"], b_noise.inputs["Vector"])

    b_ramp = b_nodes.new("ShaderNodeValToRGB")
    b_ramp.location = (50, 100)
    b_ramp.color_ramp.elements[0].position = 0.0
    b_ramp.color_ramp.elements[0].color = (0.12, 0.08, 0.05, 1.0) # Deep dark furrow
    b_el1 = b_ramp.color_ramp.elements.new(0.45)
    b_el1.color = (0.24, 0.17, 0.11, 1.0) # Weathered warm bark
    b_ramp.color_ramp.elements[-1].position = 1.0
    b_ramp.color_ramp.elements[-1].color = (0.32, 0.25, 0.16, 1.0) # Light bark crest
    b_links.new(b_noise.outputs["Fac"], b_ramp.inputs["Fac"])
    b_links.new(b_ramp.outputs["Color"], b_bsdf.inputs["Base Color"])

    b_bump = b_nodes.new("ShaderNodeBump")
    b_bump.location = (200, -100)
    b_bump.inputs["Strength"].default_value = 0.45
    b_bump.inputs["Distance"].default_value = 0.1
    b_links.new(b_noise.outputs["Fac"], b_bump.inputs["Height"])
    b_links.new(b_bump.outputs["Normal"], b_bsdf.inputs["Normal"])

    mats["bark"] = mat_bark

    # -------------------------------------------------------------------------
    # 3. REALISTIC WHITE BIRCH BARK (CREAMY WHITE WITH DARK LENTICELS)
    # -------------------------------------------------------------------------
    mat_birch = bpy.data.materials.new("M_Birch_Bark_Realistic")
    mat_birch.use_nodes = True
    br_nt = mat_birch.node_tree
    br_nodes = br_nt.nodes
    br_links = br_nt.links
    br_nodes.clear()

    br_out = br_nodes.new("ShaderNodeOutputMaterial")
    br_out.location = (700, 0)
    br_bsdf = br_nodes.new("ShaderNodeBsdfPrincipled")
    br_bsdf.location = (400, 0)
    br_bsdf.inputs["Roughness"].default_value = 0.70
    br_links.new(br_bsdf.outputs["BSDF"], br_out.inputs["Surface"])

    br_geom = br_nodes.new("ShaderNodeNewGeometry")
    br_geom.location = (-600, 100)
    br_map = br_nodes.new("ShaderNodeMapping")
    br_map.location = (-400, 100)
    br_map.inputs["Scale"].default_value = (1.5, 1.5, 12.0)
    br_links.new(br_geom.outputs["Position"], br_map.inputs["Vector"])

    br_noise = br_nodes.new("ShaderNodeTexNoise")
    br_noise.location = (-200, 100)
    br_noise.inputs["Scale"].default_value = 2.5
    br_noise.inputs["Detail"].default_value = 3.0
    br_links.new(br_map.outputs["Vector"], br_noise.inputs["Vector"])

    br_ramp = br_nodes.new("ShaderNodeValToRGB")
    br_ramp.location = (50, 100)
    br_ramp.color_ramp.elements[0].position = 0.65
    br_ramp.color_ramp.elements[0].color = (0.14, 0.12, 0.10, 1.0) # Subtle dark lenticel marks
    br_ramp.color_ramp.elements[1].position = 0.72
    br_ramp.color_ramp.elements[1].color = (0.94, 0.92, 0.88, 1.0) # Silvery-white paper bark
    br_links.new(br_noise.outputs["Fac"], br_ramp.inputs["Fac"])
    br_links.new(br_ramp.outputs["Color"], br_bsdf.inputs["Base Color"])

    mats["birch_bark"] = mat_birch

    # -------------------------------------------------------------------------
    # 4. REALISTIC FOLIAGE SHADERS WITH SUBSURFACE TRANSLUCENCY
    # -------------------------------------------------------------------------
    def make_foliage_mat(name, col_shadow, col_mid, col_sunlit):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        fnt = mat.node_tree
        fnodes = fnt.nodes
        flinks = fnt.links
        fnodes.clear()

        fout = fnodes.new("ShaderNodeOutputMaterial")
        fout.location = (800, 0)
        fbsdf = fnodes.new("ShaderNodeBsdfPrincipled")
        fbsdf.location = (500, 0)
        fbsdf.inputs["Roughness"].default_value = 0.68
        fbsdf.inputs["Sheen Weight"].default_value = 0.40
        fbsdf.inputs["Sheen Tint"].default_value = (0.85, 0.95, 0.6, 1.0)
        fbsdf.inputs["Subsurface Weight"].default_value = 0.20 # Leaf sunlight translucency
        fbsdf.inputs["Subsurface Radius"].default_value = (0.2, 0.4, 0.1)
        flinks.new(fbsdf.outputs["BSDF"], fout.inputs["Surface"])

        fgeom = fnodes.new("ShaderNodeNewGeometry")
        fgeom.location = (-700, 100)
        fnoise = fnodes.new("ShaderNodeTexNoise")
        fnoise.location = (-450, 100)
        fnoise.inputs["Scale"].default_value = 3.5
        fnoise.inputs["Detail"].default_value = 3.0
        flinks.new(fgeom.outputs["Position"], fnoise.inputs["Vector"])

        framp = fnodes.new("ShaderNodeValToRGB")
        framp.location = (-150, 100)
        framp.color_ramp.elements[0].position = 0.0
        framp.color_ramp.elements[0].color = col_shadow
        el_m = framp.color_ramp.elements.new(0.45)
        el_m.color = col_mid
        framp.color_ramp.elements[-1].position = 1.0
        framp.color_ramp.elements[-1].color = col_sunlit
        flinks.new(fnoise.outputs["Fac"], framp.inputs["Fac"])
        flinks.new(framp.outputs["Color"], fbsdf.inputs["Base Color"])

        fbump = fnodes.new("ShaderNodeBump")
        fbump.location = (150, -100)
        fbump.inputs["Strength"].default_value = 0.35
        fbump.inputs["Distance"].default_value = 0.12
        flinks.new(fnoise.outputs["Fac"], fbump.inputs["Height"])
        flinks.new(fbump.outputs["Normal"], fbsdf.inputs["Normal"])

        return mat

    mats["oak_foliage"] = make_foliage_mat(
        "M_Oak_Realistic",
        (0.06, 0.24, 0.05, 1.0),
        (0.12, 0.40, 0.08, 1.0),
        (0.32, 0.58, 0.12, 1.0)
    )

    mats["pine_needles"] = make_foliage_mat(
        "M_Pine_Realistic",
        (0.02, 0.14, 0.05, 1.0),
        (0.06, 0.32, 0.10, 1.0),
        (0.18, 0.48, 0.12, 1.0)
    )

    mats["birch_golden"] = make_foliage_mat(
        "M_Birch_Golden_Realistic",
        (0.40, 0.20, 0.04, 1.0),
        (0.82, 0.48, 0.06, 1.0),
        (0.96, 0.68, 0.12, 1.0)
    )

    mats["fern_leaf"] = make_foliage_mat(
        "M_Fern_Realistic",
        (0.05, 0.20, 0.05, 1.0),
        (0.10, 0.38, 0.08, 1.0),
        (0.24, 0.52, 0.10, 1.0)
    )

    # -------------------------------------------------------------------------
    # 5. REALISTIC WATER WITH RIPPLES & SPECULAR REFLECTION
    # -------------------------------------------------------------------------
    mat_water = bpy.data.materials.new("M_Water_Realistic")
    mat_water.use_nodes = True
    w_nt = mat_water.node_tree
    w_nodes = w_nt.nodes
    w_links = w_nt.links
    w_nodes.clear()

    w_out = w_nodes.new("ShaderNodeOutputMaterial")
    w_out.location = (700, 0)
    w_bsdf = w_nodes.new("ShaderNodeBsdfPrincipled")
    w_bsdf.location = (400, 0)
    w_bsdf.inputs["Base Color"].default_value = (0.04, 0.36, 0.48, 0.90)
    w_bsdf.inputs["Roughness"].default_value = 0.08
    w_bsdf.inputs["Metallic"].default_value = 0.08
    w_bsdf.inputs["Specular IOR Level"].default_value = 0.85
    w_links.new(w_bsdf.outputs["BSDF"], w_out.inputs["Surface"])

    w_geom = w_nodes.new("ShaderNodeNewGeometry")
    w_geom.location = (-600, 100)
    w_noise = w_nodes.new("ShaderNodeTexNoise")
    w_noise.location = (-350, 100)
    w_noise.inputs["Scale"].default_value = 0.6
    w_noise.inputs["Detail"].default_value = 3.0
    w_noise.inputs["Roughness"].default_value = 0.5
    w_links.new(w_geom.outputs["Position"], w_noise.inputs["Vector"])

    w_bump = w_nodes.new("ShaderNodeBump")
    w_bump.location = (100, -100)
    w_bump.inputs["Strength"].default_value = 0.20
    w_bump.inputs["Distance"].default_value = 0.08
    w_links.new(w_noise.outputs["Fac"], w_bump.inputs["Height"])
    w_links.new(w_bump.outputs["Normal"], w_bsdf.inputs["Normal"])

    mats["water"] = mat_water

    # -------------------------------------------------------------------------
    # 6. REALISTIC MOSSY BOULDER MATERIAL
    # -------------------------------------------------------------------------
    mat_rock = bpy.data.materials.new("M_Mossy_Boulder_Realistic")
    mat_rock.use_nodes = True
    r_nt = mat_rock.node_tree
    r_nodes = r_nt.nodes
    r_links = r_nt.links
    r_nodes.clear()

    r_out = r_nodes.new("ShaderNodeOutputMaterial")
    r_out.location = (800, 0)
    r_bsdf = r_nodes.new("ShaderNodeBsdfPrincipled")
    r_bsdf.location = (500, 0)
    r_bsdf.inputs["Roughness"].default_value = 0.88
    r_links.new(r_bsdf.outputs["BSDF"], r_out.inputs["Surface"])

    r_geom = r_nodes.new("ShaderNodeNewGeometry")
    r_geom.location = (-600, 100)
    r_sep = r_nodes.new("ShaderNodeSeparateXYZ")
    r_sep.location = (-400, 100)
    r_links.new(r_geom.outputs["Normal"], r_sep.inputs["Vector"])

    r_ramp = r_nodes.new("ShaderNodeValToRGB")
    r_ramp.location = (-150, 150)
    r_ramp.color_ramp.elements[0].position = 0.40
    r_ramp.color_ramp.elements[0].color = (0.24, 0.22, 0.20, 1.0)
    r_ramp.color_ramp.elements[1].position = 0.70
    r_ramp.color_ramp.elements[1].color = (0.14, 0.36, 0.10, 1.0)
    r_links.new(r_sep.outputs["Z"], r_ramp.inputs["Fac"])
    r_links.new(r_ramp.outputs["Color"], r_bsdf.inputs["Base Color"])

    r_noise = r_nodes.new("ShaderNodeTexNoise")
    r_noise.location = (-350, -100)
    r_noise.inputs["Scale"].default_value = 2.5
    r_links.new(r_geom.outputs["Position"], r_noise.inputs["Vector"])
    r_bump = r_nodes.new("ShaderNodeBump")
    r_bump.location = (150, -100)
    r_bump.inputs["Strength"].default_value = 0.40
    r_links.new(r_noise.outputs["Fac"], r_bump.inputs["Height"])
    r_links.new(r_bump.outputs["Normal"], r_bsdf.inputs["Normal"])

    mats["mossy_rock"] = mat_rock

    return mats

def build_hero_tree_prototypes(mats):
    prototypes = {}

    # -------------------------------------------------------------------------
    # A. HERO REALISTIC ANCIENT OAK
    # -------------------------------------------------------------------------
    oak_mesh = bpy.data.meshes.new("Hero_Realistic_Ancient_Oak")
    oak_mesh.materials.append(mats["bark"])        # 0
    oak_mesh.materials.append(mats["oak_foliage"]) # 1
    bm = bmesh.new()

    trunk_pts = [
        (0.0, 0.0, 0.0, 1.6),
        (0.0, 0.0, 1.8, 1.15),
        (-0.2, 0.1, 4.0, 0.95),
        (-0.4, 0.3, 6.2, 0.85),
    ]
    prev_ring = None
    for px, py, pz, rad in trunk_pts:
        ring = []
        for s in range(12):
            ang = (s / 12) * math.pi * 2.0
            flute = 0.15 * math.cos(ang * 4.0)
            rx = px + math.cos(ang) * rad * (1.0 + flute)
            ry = py + math.sin(ang) * rad * (1.0 + flute)
            ring.append(bm.verts.new(Vector((rx, ry, pz))))
        if prev_ring:
            for s in range(12):
                s_next = (s + 1) % 12
                f = bm.faces.new((prev_ring[s], ring[s], ring[s_next], prev_ring[s_next]))
                f.material_index = 0
                f.smooth = True
        prev_ring = ring

    boughs = [
        (Vector((-0.4, 0.3, 6.0)), Vector((-2.8, -1.2, 9.2)), 0.65, 0.4),
        (Vector((-0.4, 0.3, 6.0)), Vector((2.2, 1.6, 9.8)), 0.62, 0.38),
        (Vector((-0.4, 0.3, 6.0)), Vector((-0.2, 2.6, 11.0)), 0.58, 0.35),
    ]
    for b_start, b_end, r1, r2 in boughs:
        diff = b_end - b_start
        dist = diff.length
        mat_rot = Vector((0, 0, 1)).rotation_difference(diff).to_matrix().to_4x4()
        mat_limb = Matrix.Translation(b_start + diff * 0.5) @ mat_rot
        before_faces = set(bm.faces)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r1, radius2=r2, depth=dist, matrix=mat_limb)
        for f in bm.faces:
            if f not in before_faces:
                f.material_index = 0
                f.smooth = True

    foliage_clusters = [
        (Vector((-3.2, -1.4, 10.2)), 3.2, (1.2, 1.1, 0.85)),
        (Vector((2.6, 1.8, 10.8)), 3.4, (1.15, 1.25, 0.9)),
        (Vector((-0.3, 2.8, 12.2)), 3.1, (1.1, 1.1, 0.95)),
        (Vector((0.0, 0.4, 13.6)), 3.8, (1.3, 1.2, 0.9)),
        (Vector((-1.8, 1.2, 11.8)), 2.6, (1.1, 1.0, 0.85)),
        (Vector((1.6, -0.8, 11.2)), 2.8, (1.0, 1.2, 0.85)),
    ]
    for cloc, crad, cscale in foliage_clusters:
        mat_f = Matrix.Translation(cloc) @ Matrix.Diagonal((cscale[0], cscale[1], cscale[2], 1.0))
        before_leaf_faces = set(bm.faces)
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=crad, matrix=mat_f)
        for v in res["verts"]:
            v.co.x += math.sin(v.co.y * 2.5) * 0.22
            v.co.y += math.cos(v.co.z * 2.5) * 0.22
            v.co.z += math.sin(v.co.x * 2.0) * 0.18
        for f in bm.faces:
            if f not in before_leaf_faces:
                f.material_index = 1 # Foliage material
                f.smooth = True

    bm.to_mesh(oak_mesh)
    bm.free()
    prototypes["oak"] = oak_mesh

    # -------------------------------------------------------------------------
    # B. HERO REALISTIC ALPINE CONIFER / PINE
    # -------------------------------------------------------------------------
    pine_mesh = bpy.data.meshes.new("Hero_Realistic_Alpine_Pine")
    pine_mesh.materials.append(mats["bark"])         # 0
    pine_mesh.materials.append(mats["pine_needles"]) # 1
    pbm = bmesh.new()

    mat_ptrunk = Matrix.Translation(Vector((0, 0, 5.0)))
    before_pfaces = set(pbm.faces)
    bmesh.ops.create_cone(pbm, cap_ends=True, cap_tris=False, segments=10, radius1=0.95, radius2=0.25, depth=10.0, matrix=mat_ptrunk)
    for f in pbm.faces:
        if f not in before_pfaces:
            f.material_index = 0
            f.smooth = True

    tiers = [
        (4.2, 4.8, 1.2, 3.6),
        (6.8, 4.2, 0.9, 3.4),
        (9.4, 3.5, 0.65, 3.2),
        (12.0, 2.7, 0.45, 2.8),
        (14.4, 1.8, 0.2, 2.4),
        (16.4, 0.9, 0.05, 2.0),
    ]
    for cz, r_base, r_top, h in tiers:
        mat_t = Matrix.Translation(Vector((0, 0, cz)))
        before_tfaces = set(pbm.faces)
        bmesh.ops.create_cone(pbm, cap_ends=True, cap_tris=False, segments=10, radius1=r_base, radius2=r_top, depth=h, matrix=mat_t)
        for f in pbm.faces:
            if f not in before_tfaces:
                f.material_index = 1 # Pine needles
                f.smooth = True

    pbm.to_mesh(pine_mesh)
    pbm.free()
    prototypes["pine"] = pine_mesh

    # -------------------------------------------------------------------------
    # C. HERO REALISTIC GOLDEN BIRCH (TRUNK = WHITE BARK, CANOPY = GOLDEN AMBER)
    # -------------------------------------------------------------------------
    birch_mesh = bpy.data.meshes.new("Hero_Realistic_Golden_Birch")
    birch_mesh.materials.append(mats["birch_bark"])   # 0
    birch_mesh.materials.append(mats["birch_golden"]) # 1
    bbm = bmesh.new()

    mat_btrunk = Matrix.Translation(Vector((0.2, 0.1, 4.5)))
    before_bfaces = set(bbm.faces)
    bmesh.ops.create_cone(bbm, cap_ends=True, cap_tris=False, segments=8, radius1=0.45, radius2=0.22, depth=9.0, matrix=mat_btrunk)
    for f in bbm.faces:
        if f not in before_bfaces:
            f.material_index = 0 # Birch bark
            f.smooth = True

    b_canopies = [
        (Vector((0.4, 0.2, 8.8)), 2.6, (1.1, 1.1, 1.2)),
        (Vector((-0.6, -0.4, 7.8)), 1.8, (1.0, 1.0, 0.9)),
        (Vector((0.8, 0.6, 9.8)), 2.2, (1.05, 1.1, 1.0)),
        (Vector((0.1, -0.2, 11.2)), 1.9, (1.0, 0.95, 1.1)),
    ]
    for bloc, brad, bsc in b_canopies:
        mat_bc = Matrix.Translation(bloc) @ Matrix.Diagonal((bsc[0], bsc[1], bsc[2], 1.0))
        before_bleaf_faces = set(bbm.faces)
        res = bmesh.ops.create_icosphere(bbm, subdivisions=2, radius=brad, matrix=mat_bc)
        for v in res["verts"]:
            v.co.x += math.sin(v.co.y * 2.0) * 0.15
            v.co.y += math.cos(v.co.z * 2.0) * 0.15
        for f in bbm.faces:
            if f not in before_bleaf_faces:
                f.material_index = 1 # 100% Golden Foliage!
                f.smooth = True

    bbm.to_mesh(birch_mesh)
    bbm.free()
    prototypes["birch"] = birch_mesh

    # -------------------------------------------------------------------------
    # D. HERO REALISTIC FOREST FERN CLUSTER
    # -------------------------------------------------------------------------
    fern_mesh = bpy.data.meshes.new("Hero_Realistic_Fern_Cluster")
    fern_mesh.materials.append(mats["fern_leaf"]) # 0
    fbm = bmesh.new()
    num_fronds = 10
    for fr in range(num_fronds):
        f_ang = (fr / num_fronds) * math.pi * 2.0 + random.uniform(-0.15, 0.15)
        f_len = random.uniform(1.8, 2.6)
        frond_pts = [
            Vector((0, 0, 0.1)),
            Vector((math.cos(f_ang) * f_len * 0.45, math.sin(f_ang) * f_len * 0.45, 0.9)),
            Vector((math.cos(f_ang) * f_len * 0.85, math.sin(f_ang) * f_len * 0.85, 0.65)),
            Vector((math.cos(f_ang) * f_len * 1.05, math.sin(f_ang) * f_len * 1.05, 0.2)),
        ]
        prev_fl, prev_fr = None, None
        for fidx, fpt in enumerate(frond_pts):
            side = Vector((-math.sin(f_ang), math.cos(f_ang), 0))
            w = (0.28 if fidx == 1 or fidx == 2 else 0.08)
            vl = fbm.verts.new(fpt + side * w)
            vr = fbm.verts.new(fpt - side * w)
            if prev_fl:
                ff = fbm.faces.new((prev_fl, vl, vr, prev_fr))
                ff.material_index = 0
                ff.smooth = True
            prev_fl, prev_fr = vl, vr
    fbm.to_mesh(fern_mesh)
    fbm.free()
    prototypes["fern"] = fern_mesh

    # -------------------------------------------------------------------------
    # E. HERO REALISTIC MOSSY RIVER BOULDER
    # -------------------------------------------------------------------------
    boulder_mesh = bpy.data.meshes.new("Hero_Realistic_Mossy_Boulder")
    boulder_mesh.materials.append(mats["mossy_rock"]) # 0
    rbm = bmesh.new()
    bmesh.ops.create_icosphere(rbm, subdivisions=2, radius=1.6, matrix=Matrix.Diagonal((1.3, 1.1, 0.75, 1.0)))
    for v in rbm.verts:
        v.co.x += math.sin(v.co.y * 3.0) * 0.18
        v.co.y += math.cos(v.co.z * 3.0) * 0.18
        v.co.z += math.sin(v.co.x * 2.5) * 0.12
    for f in rbm.faces:
        f.material_index = 0
        f.smooth = True
    rbm.to_mesh(boulder_mesh)
    rbm.free()
    prototypes["boulder"] = boulder_mesh

    return prototypes

def apply_pilot_showcase():
    print("=== Applying Realistic Forest Pilot Showcase (v3 Clean Fidelity) ===")

    mats = create_procedural_materials()

    terr_obj = bpy.data.objects.get("Concept_Continent_Mesh")
    if terr_obj and len(terr_obj.data.materials) > 0:
        terr_obj.data.materials[0] = mats["terrain_grass"]
        print("Replaced M_Terrain_Grass with M_Terrain_Grass_Realistic.")

    river_obj = bpy.data.objects.get("River_And_Waterfalls")
    if river_obj and len(river_obj.data.materials) > 0:
        river_obj.data.materials[0] = mats["water"]
        print("Replaced M_Water_River with M_Water_Realistic.")

    prototypes = build_hero_tree_prototypes(mats)

    pilot_min_x, pilot_max_x = -105.0, -22.0
    pilot_min_y, pilot_max_y = -340.0, -175.0

    foliage_col = bpy.data.collections.get("Forests_And_Foliage")
    pilot_col = bpy.data.collections.get("Pilot_Realistic_Forest_SW")
    if not pilot_col:
        pilot_col = bpy.data.collections.new("Pilot_Realistic_Forest_SW")
        bpy.context.scene.collection.children.link(pilot_col)

    # Clear previous pilot objects
    for obj in list(pilot_col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    # Remove placeholder trees inside this pilot zone
    removed_count = 0
    for obj in list(foliage_col.objects):
        ox, oy = obj.location.x, obj.location.y
        if pilot_min_x <= ox <= pilot_max_x and pilot_min_y <= oy <= pilot_max_y:
            foliage_col.objects.unlink(obj)
            removed_count += 1
    print(f"Removed {removed_count} placeholder objects inside pilot zone.")

    from mathutils.bvhtree import BVHTree
    depsgraph = bpy.context.evaluated_depsgraph_get()
    terr_eval = terr_obj.evaluated_get(depsgraph)
    bvh = BVHTree.FromObject(terr_eval, depsgraph)

    def get_z(x, y):
        ray_origin = Vector((x, y, 300.0))
        ray_dir = Vector((0.0, 0.0, -1.0))
        loc, norm, idx, dist = bvh.ray_cast(ray_origin, ray_dir)
        return loc.z if loc else 50.0

    random.seed(42)
    hero_trees = [
        (-55.0, -225.0, 14, "oak"),
        (-78.0, -255.0, 12, "pine"),
        (-42.0, -275.0, 10, "birch"),
        (-68.0, -305.0, 12, "oak"),
        (-35.0, -210.0, 8, "pine"),
    ]

    placed_trees = 0
    for cx, cy, count, t_type in hero_trees:
        proto = prototypes[t_type]
        for i in range(count):
            dist = (random.random() ** 0.5) * 18.0
            ang = random.random() * math.pi * 2.0
            tx = cx + math.cos(ang) * dist
            ty = cy + math.sin(ang) * dist

            if tx > -18.0:
                continue
            if abs(tx - (-85.0)) < 7.0 and abs(ty - (-250.0)) < 12.0:
                continue

            tz = get_z(tx, ty)
            if tz < 30.0 or tz > 80.0:
                continue

            obj = bpy.data.objects.new(f"Hero_Tree_{placed_trees+1}_{t_type}", proto)
            pilot_col.objects.link(obj)

            sc = random.uniform(0.75, 1.45)
            obj.scale = Vector((sc, sc, sc * random.uniform(0.85, 1.15)))
            obj.location = Vector((tx, ty, tz + 0.1))

            tilt_p = random.uniform(-0.05, 0.05)
            tilt_r = random.uniform(-0.05, 0.05)
            yaw = random.random() * math.pi * 2.0
            obj.rotation_euler = Euler((tilt_p, tilt_r, yaw))
            placed_trees += 1

            num_ferns = random.randint(2, 5)
            for fi in range(num_ferns):
                fang = random.random() * math.pi * 2.0
                fdist = random.uniform(1.2, 3.2) * sc
                fx = tx + math.cos(fang) * fdist
                fy = ty + math.sin(fang) * fdist
                fz = get_z(fx, fy)
                f_obj = bpy.data.objects.new(f"Hero_Fern_{placed_trees}_{fi+1}", prototypes["fern"])
                pilot_col.objects.link(f_obj)
                f_sc = random.uniform(0.7, 1.3)
                f_obj.scale = Vector((f_sc, f_sc, f_sc))
                f_obj.location = Vector((fx, fy, fz + 0.05))
                f_obj.rotation_euler = Euler((0, 0, random.random() * math.pi * 2.0))

    placed_rocks = 0
    for ri in range(32):
        rx = -85.0 + random.uniform(-16.0, 16.0)
        ry = random.uniform(-330.0, -180.0)
        rz = get_z(rx, ry)
        r_obj = bpy.data.objects.new(f"Hero_Boulder_{ri+1}", prototypes["boulder"])
        pilot_col.objects.link(r_obj)
        r_sc = random.uniform(0.8, 1.8)
        r_obj.scale = Vector((r_sc, r_sc, r_sc * 0.7))
        r_obj.location = Vector((rx, ry, rz + 0.1))
        r_obj.rotation_euler = Euler((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), random.random() * math.pi * 2.0))
        placed_rocks += 1

    print(f"Pilot Showcase: {placed_trees} realistic trees, ferns, and {placed_rocks} mossy boulders.")

    cam_col = bpy.data.collections.get("Camera_Markers")
    if not cam_col:
        cam_col = bpy.data.collections.new("Camera_Markers")
        bpy.context.scene.collection.children.link(cam_col)

    def render_shot(name, pos, target, out_path, lens=38.0):
        existing = bpy.data.objects.get(name)
        if existing:
            bpy.data.objects.remove(existing, do_unlink=True)

        cam_data = bpy.data.cameras.new(name)
        cam_data.lens = lens
        cam_obj = bpy.data.objects.new(name, cam_data)
        cam_col.objects.link(cam_obj)
        cam_obj.location = pos

        direction = target - pos
        rot_quat = direction.to_track_quat('-Z', 'Y')
        cam_obj.rotation_euler = rot_quat.to_euler()

        bpy.context.scene.camera = cam_obj
        bpy.context.scene.render.resolution_x = 1920
        bpy.context.scene.render.resolution_y = 1080
        bpy.context.scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {out_path}")

    # Shot 1: Hero Cinematic View along Avenue & River
    render_shot(
        "Cam_Pilot_Hero_View",
        Vector((-22.0, -280.0, 56.5)),
        Vector((-75.0, -235.0, 58.0)),
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\pilot_forest_hero_view.png",
        lens=35.0
    )

    # Shot 2: Close-up Tree Bark, Ferns & Mossy Rock Detail (At human eye-level: z=58.6)
    render_shot(
        "Cam_Pilot_Closeup_Detail",
        Vector((-46.0, -242.0, 58.6)),
        Vector((-64.0, -234.0, 59.2)),
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\pilot_forest_closeup.png",
        lens=45.0
    )

    # Shot 3: Context Overview (how pilot grove integrates into the island)
    render_shot(
        "Cam_Pilot_Context_Overview",
        Vector((0.0, -420.0, 110.0)),
        Vector((-60.0, -240.0, 55.0)),
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\pilot_forest_context.png",
        lens=32.0
    )

    save_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_pilot_realistic_forest.blend"
    bpy.ops.wm.save_as_mainfile(filepath=save_path)
    print(f"Saved pilot blend file: {save_path}")

if __name__ == "__main__":
    apply_pilot_showcase()
