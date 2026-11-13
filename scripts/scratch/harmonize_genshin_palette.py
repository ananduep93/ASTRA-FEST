import bpy

print(">>> HARMONIZING TO VIBRANT GENSHIN PALETTE <<<")

# Vibrant anime meadow green
genshin_grass_color = (0.34, 0.78, 0.19, 1.0) # Radiant fresh meadow green
genshin_sakura_grass = (0.42, 0.76, 0.28, 1.0) # Slightly warmer under sakura

for mat_name in ['M_PBR_Grass', 'M_Grass_Plateau']:
    mat = bpy.data.materials.get(mat_name)
    if mat and mat.node_tree:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs['Base Color'].default_value = genshin_grass_color
            bsdf.inputs['Roughness'].default_value = 0.55

mat_sakura_g = bpy.data.materials.get("M_Grass_Sakura_Grove")
if mat_sakura_g and mat_sakura_g.node_tree:
    bsdf = mat_sakura_g.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = genshin_sakura_grass

# Tree foliage: vibrant anime tones
foliage_colors = {
    'M_Oak_Canopy': (0.28, 0.74, 0.16, 1.0),
    'M_Oak_Canopy_Sunlit': (0.45, 0.84, 0.22, 1.0),
    'M_Oak_Canopy_Warm': (0.38, 0.78, 0.18, 1.0),
    'M_Pine_Foliage': (0.16, 0.58, 0.22, 1.0), # Rich anime cedar green
    'M_Pine_Emerald': (0.18, 0.65, 0.26, 1.0),
    'M_Pine_Sunlit': (0.25, 0.72, 0.30, 1.0),
    'M_Golden_Autumn': (0.96, 0.72, 0.10, 1.0), # Radiant autumn ginkgo
    'M_Golden_Autumn_Amber': (0.98, 0.58, 0.08, 1.0),
    'M_Sakura_Pink': (0.96, 0.48, 0.72, 1.0), # Bright cherry blossom
    'M_Sakura_Pink_Soft': (0.98, 0.68, 0.85, 1.0),
    'M_Shrub_Emerald': (0.30, 0.76, 0.18, 1.0),
    'M_Shrub_Warm': (0.42, 0.80, 0.22, 1.0),
}

for m_name, col in foliage_colors.items():
    mat = bpy.data.materials.get(m_name)
    if mat and mat.node_tree:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs['Base Color'].default_value = col
            bsdf.inputs['Roughness'].default_value = 0.6

# Water: crystal clear turquoise
mat_w = bpy.data.materials.get("M_Water_Turquoise")
if mat_w and mat_w.node_tree:
    bsdf = mat_w.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.04, 0.72, 0.88, 0.8)

# Pavement: warm sunny cobblestone
mat_p = bpy.data.materials.get("M_Stone_Paving_Sunburst")
if mat_p and mat_p.node_tree:
    bsdf = mat_p.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.84, 0.78, 0.68, 1.0)

# Save master files
bpy.ops.wm.save_mainfile(filepath="public/models/astra_floating_world.blend")
bpy.ops.wm.save_as_mainfile(filepath="public/models/astra_concept_master.blend")
print(">>> PALETTE HARMONIZATION SAVED <<<")
