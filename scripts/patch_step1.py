# Python helper to update scripts/build_exact_astra_concept_world.py with Phase 6 rich forest, cloudscape, and enhanced architecture
import re

with open(r"scripts\build_exact_astra_concept_world.py", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add "Clouds" collection in reset_scene
content = content.replace(
    '"Cameras": bpy.data.collections.new("Camera_Markers"),',
    '"Clouds": bpy.data.collections.new("Atmospheric_Clouds"),\n        "Cameras": bpy.data.collections.new("Camera_Markers"),'
)

# 2. Add new materials in create_materials
mat_additions = '''
    # Atmospheric Clouds & Understory Foliage
    mats["cloud_puff"] = bpy.data.materials.new("M_Cloud_Puff_Atmosphere")
    set_mat(mats["cloud_puff"], color=(0.98, 0.95, 0.92, 1.0), roughness=0.95, metallic=0.0)

    mats["shrub_foliage"] = bpy.data.materials.new("M_Shrub_Foliage")
    set_mat(mats["shrub_foliage"], color=(0.18, 0.48, 0.16, 1.0), roughness=0.80)

    mats["shrub_emerald"] = bpy.data.materials.new("M_Shrub_Emerald")
    set_mat(mats["shrub_emerald"], color=(0.28, 0.62, 0.20, 1.0), roughness=0.75)

    mats["flower_lavender"] = bpy.data.materials.new("M_Flower_Lavender")
    set_mat(mats["flower_lavender"], color=(0.82, 0.65, 0.95, 1.0), roughness=0.60)
'''
content = content.replace('return mats\n\n# =============================================================================\n# CONTINENTAL TOPOGRAPHY', mat_additions + '\n    return mats\n\n# =============================================================================\n# CONTINENTAL TOPOGRAPHY')

with open(r"scripts\build_exact_astra_concept_world.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Updated materials and collections in script.")
