import re

with open(r"scripts\build_exact_astra_concept_world.py", "r", encoding="utf-8") as f:
    code = f.read()

# -----------------------------------------------------------------------------
# 1. UPGRADE MATERIALS WITH VIBRANT FANTASY PALETTE (CONCEPT ART FIDELITY)
# -----------------------------------------------------------------------------
old_mats_block = '''    # Terrain & Rock
    mats["terrain_grass"] = bpy.data.materials.new("M_Terrain_Grass")
    set_mat(mats["terrain_grass"], color=(0.42, 0.65, 0.38, 1.0), roughness=0.88)

    mats["cliff_rock"] = bpy.data.materials.new("M_Cliff_Rock")
    set_mat(mats["cliff_rock"], color=(0.46, 0.44, 0.40, 1.0), roughness=0.92)

    mats["stone_paving"] = bpy.data.materials.new("M_Stone_Paving")
    set_mat(mats["stone_paving"], color=(0.78, 0.77, 0.74, 1.0), roughness=0.65)

    mats["stone_white"] = bpy.data.materials.new("M_Stone_White")
    set_mat(mats["stone_white"], color=(0.90, 0.90, 0.88, 1.0), roughness=0.55)

    mats["stone_dark"] = bpy.data.materials.new("M_Stone_Dark")
    set_mat(mats["stone_dark"], color=(0.30, 0.30, 0.32, 1.0), roughness=0.70)

    # Water & Mist (Optimized Mobile Materials: zero transmission for 60 FPS)
    mats["water_river"] = bpy.data.materials.new("M_Water_River")
    set_mat(mats["water_river"], color=(0.45, 0.85, 0.95, 0.82), roughness=0.10, metallic=0.05)

    mats["waterfall_foam"] = bpy.data.materials.new("M_Waterfall_Foam")
    set_mat(mats["waterfall_foam"], color=(0.95, 0.98, 1.0, 0.90), roughness=0.40, emission=(0.85, 0.95, 1.0, 1.0), emission_strength=1.2)'''

new_mats_block = '''    # Terrain & Rock (Rich saturated fantasy palette matching reference art)
    mats["terrain_grass"] = bpy.data.materials.new("M_Terrain_Grass")
    set_mat(mats["terrain_grass"], color=(0.14, 0.45, 0.12, 1.0), roughness=0.82)

    mats["cliff_rock"] = bpy.data.materials.new("M_Cliff_Rock")
    set_mat(mats["cliff_rock"], color=(0.30, 0.26, 0.22, 1.0), roughness=0.92)

    mats["stone_paving"] = bpy.data.materials.new("M_Stone_Paving")
    set_mat(mats["stone_paving"], color=(0.76, 0.72, 0.65, 1.0), roughness=0.62)

    mats["stone_white"] = bpy.data.materials.new("M_Stone_White")
    set_mat(mats["stone_white"], color=(0.92, 0.90, 0.86, 1.0), roughness=0.50)

    mats["stone_dark"] = bpy.data.materials.new("M_Stone_Dark")
    set_mat(mats["stone_dark"], color=(0.24, 0.22, 0.25, 1.0), roughness=0.70)

    # Water & Mist (Deep alpine mountain turquoise blue with specular glint)
    mats["water_river"] = bpy.data.materials.new("M_Water_River")
    set_mat(mats["water_river"], color=(0.06, 0.36, 0.52, 0.88), roughness=0.15, metallic=0.10)

    mats["waterfall_foam"] = bpy.data.materials.new("M_Waterfall_Foam")
    set_mat(mats["waterfall_foam"], color=(0.95, 0.98, 1.0, 0.92), roughness=0.35, emission=(0.85, 0.95, 1.0, 1.0), emission_strength=1.5)'''

code = code.replace(old_mats_block, new_mats_block)

# -----------------------------------------------------------------------------
# 2. UPGRADE FOLIAGE MATERIALS TO SATURATED LUSH TONES
# -----------------------------------------------------------------------------
old_foliage_block = '''    # Foliage & Nature (Rich Multi-Layer Natural Palette)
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
    set_mat(mats["golden_autumn_amber"], color=(0.96, 0.52, 0.10, 1.0), roughness=0.78)'''

new_foliage_block = '''    # Foliage & Nature (Vibrant, high-contrast fantasy palette)
    mats["pine_foliage"] = bpy.data.materials.new("M_Pine_Foliage")
    set_mat(mats["pine_foliage"], color=(0.04, 0.20, 0.08, 1.0), roughness=0.85)

    mats["pine_emerald"] = bpy.data.materials.new("M_Pine_Emerald")
    set_mat(mats["pine_emerald"], color=(0.10, 0.45, 0.15, 1.0), roughness=0.80)

    mats["pine_sunlit"] = bpy.data.materials.new("M_Pine_Sunlit")
    set_mat(mats["pine_sunlit"], color=(0.28, 0.58, 0.15, 1.0), roughness=0.78)

    mats["oak_canopy"] = bpy.data.materials.new("M_Oak_Canopy")
    set_mat(mats["oak_canopy"], color=(0.12, 0.44, 0.10, 1.0), roughness=0.75)

    mats["oak_canopy_warm"] = bpy.data.materials.new("M_Oak_Canopy_Warm")
    set_mat(mats["oak_canopy_warm"], color=(0.28, 0.55, 0.14, 1.0), roughness=0.75)

    mats["oak_canopy_sunlit"] = bpy.data.materials.new("M_Oak_Canopy_Sunlit")
    set_mat(mats["oak_canopy_sunlit"], color=(0.42, 0.68, 0.16, 1.0), roughness=0.72)

    mats["sakura_pink"] = bpy.data.materials.new("M_Sakura_Pink")
    set_mat(mats["sakura_pink"], color=(0.95, 0.36, 0.62, 1.0), roughness=0.80)

    mats["sakura_pink_soft"] = bpy.data.materials.new("M_Sakura_Pink_Soft")
    set_mat(mats["sakura_pink_soft"], color=(0.98, 0.58, 0.76, 1.0), roughness=0.78)

    mats["golden_autumn"] = bpy.data.materials.new("M_Golden_Autumn")
    set_mat(mats["golden_autumn"], color=(0.96, 0.62, 0.08, 1.0), roughness=0.80)

    mats["golden_autumn_amber"] = bpy.data.materials.new("M_Golden_Autumn_Amber")
    set_mat(mats["golden_autumn_amber"], color=(0.94, 0.48, 0.06, 1.0), roughness=0.78)'''

code = code.replace(old_foliage_block, new_foliage_block)

# -----------------------------------------------------------------------------
# 3. EXPAND FOREST GROVE REGIONS ACROSS THE ENTIRE ISLAND (NO BALD SPOTS)
# -----------------------------------------------------------------------------
old_grove_regions = '''    # 135 Natural Forest Grove Centers across the island zones
    grove_regions = [
        # Region, min_x, max_x, min_y, max_y, num_groves, primary_tree, understory_flower
        ("Alpine_North", -370.0, 370.0, 130.0, 350.0, 48, [pine_mesh, pine_mesh, birch_mesh], False),
        ("West_Woodland", -450.0, -140.0, -140.0, 170.0, 36, [oak_mesh, pine_mesh, oak_mesh, birch_mesh], False),
        ("East_Sakura_Grove", 130.0, 450.0, -350.0, -40.0, 36, [sakura_mesh, sakura_mesh, sakura_mesh, birch_mesh], True),
        ("SW_River_Valley", -320.0, -40.0, -420.0, -110.0, 18, [oak_mesh, pine_mesh], False),
        ("SE_River_Valley", 40.0, 320.0, -420.0, -110.0, 18, [oak_mesh, sakura_mesh], True),
        ("Avenue_West_Boulevard", -42.0, -22.0, -470.0, -130.0, 8, [oak_mesh], False),
        ("Avenue_East_Boulevard", 22.0, 42.0, -470.0, -130.0, 8, [oak_mesh], False),
    ]'''

new_grove_regions = '''    # 220 Natural Forest Grove Centers covering entire continent (No bald lawns!)
    grove_regions = [
        # Region, min_x, max_x, min_y, max_y, num_groves, primary_tree, understory_flower
        ("Alpine_North", -400.0, 400.0, 120.0, 380.0, 60, [pine_mesh, pine_mesh, birch_mesh], False),
        ("West_Woodland", -460.0, -120.0, -140.0, 180.0, 45, [oak_mesh, pine_mesh, oak_mesh, birch_mesh], False),
        ("East_Sakura_Grove", 120.0, 460.0, -350.0, -20.0, 45, [sakura_mesh, sakura_mesh, sakura_mesh, birch_mesh], True),
        ("SW_River_Valley", -360.0, -40.0, -440.0, -100.0, 26, [oak_mesh, pine_mesh, birch_mesh], False),
        ("SE_River_Valley", 40.0, 360.0, -440.0, -100.0, 26, [oak_mesh, sakura_mesh, birch_mesh], True),
        ("Central_North_Slope", -150.0, 150.0, -10.0, 120.0, 24, [oak_mesh, birch_mesh, pine_mesh], False),
        ("Mid_East_Plateau", 70.0, 200.0, -40.0, 120.0, 20, [sakura_mesh, oak_mesh], True),
        ("Mid_West_Plateau", -200.0, -70.0, -40.0, 120.0, 20, [oak_mesh, pine_mesh], False),
        ("Avenue_West_Boulevard", -48.0, -18.0, -500.0, -110.0, 12, [oak_mesh, pine_mesh], False),
        ("Avenue_East_Boulevard", 18.0, 48.0, -500.0, -110.0, 12, [oak_mesh, sakura_mesh], True),
        ("Outer_Cliff_Rim_West", -520.0, -380.0, -250.0, 100.0, 16, [pine_mesh, oak_mesh], False),
        ("Outer_Cliff_Rim_East", 380.0, 520.0, -250.0, 100.0, 16, [pine_mesh, sakura_mesh], True),
    ]'''

code = code.replace(old_grove_regions, new_grove_regions)

# -----------------------------------------------------------------------------
# 4. LIGHTING & COLOR MANAGEMENT TUNING (NO WASHED-OUT PALE LOOK)
# -----------------------------------------------------------------------------
old_lighting = '''    # Warm Golden Hour Sunlight
    sun_data = bpy.data.lights.new("Sun_Golden_Hour", type='SUN')
    sun_data.energy = 6.8
    sun_data.color = (1.0, 0.90, 0.76)
    sun_obj = bpy.data.objects.new("Sun_Golden_Hour", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.location = Vector((-200, -300, 500))
    sun_obj.rotation_euler = Euler((math.radians(48), math.radians(18), math.radians(-32)))

    # Atmospheric Blue Sky Fill
    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 2.8
    fill_data.color = (0.65, 0.85, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    cols["Lighting"].objects.link(fill_obj)
    fill_obj.location = Vector((200, 300, 500))
    fill_obj.rotation_euler = Euler((math.radians(115), 0, math.radians(45)))

    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World_Astra_Clouds")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = (0.72, 0.84, 0.96, 1.0)
        bg_node.inputs["Strength"].default_value = 1.3'''

new_lighting = '''    # Golden Sunrise Sunlight (Rich warm lighting with deep natural shadows)
    sun_data = bpy.data.lights.new("Sun_Golden_Hour", type='SUN')
    sun_data.energy = 4.8
    sun_data.color = (1.0, 0.82, 0.58)
    sun_obj = bpy.data.objects.new("Sun_Golden_Hour", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.location = Vector((-220, -320, 480))
    sun_obj.rotation_euler = Euler((math.radians(44), math.radians(20), math.radians(-36)))

    # Atmospheric Sky Ambient Fill
    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 1.4
    fill_data.color = (0.52, 0.68, 0.92)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    cols["Lighting"].objects.link(fill_obj)
    fill_obj.location = Vector((220, 320, 480))
    fill_obj.rotation_euler = Euler((math.radians(120), 0, math.radians(45)))

    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World_Astra_Clouds")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = (0.42, 0.60, 0.84, 1.0)
        bg_node.inputs["Strength"].default_value = 0.55

    # Color Management: High Contrast for vibrant fantasy pop
    bpy.context.scene.view_settings.view_transform = 'AgX'
    bpy.context.scene.view_settings.look = 'High Contrast' '''

code = code.replace(old_lighting, new_lighting)

# -----------------------------------------------------------------------------
# 5. REPOSITION FOREST CAMERA TO A CINEMATIC PERSPECTIVE
# -----------------------------------------------------------------------------
old_cam_forest = '''        {
            "name": "Forest_River_Low_Angle_Sunrise",
            "pos": Vector((-75.0, -215.0, 62.5)),
            "target": Vector((-120.0, -170.0, 65.0)),
            "path": r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_forest_detail.png"
        },'''

new_cam_forest = '''        {
            "name": "Forest_River_Low_Angle_Sunrise",
            "pos": Vector((-45.0, -320.0, 56.0)),
            "target": Vector((-90.0, -180.0, 64.0)),
            "path": r"c:\\Users\\admin\\Documents\\ASTRA FEST\\public\\models\\astra_concept_forest_detail.png"
        },'''

code = code.replace(old_cam_forest, new_cam_forest)

with open(r"scripts\build_exact_astra_concept_world.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Vibrant Nature & Lighting patch applied successfully.")
