import bpy

for mat_name in ['M_Stone_Carved_White', 'M_Roof_Slate_Blue', 'M_Gold_Ceremonial', 'M_Celestial_Crystal_Blue']:
    m = bpy.data.materials.get(mat_name)
    if m:
        print(f"\n--- Material: {m.name} ---")
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                base_color = n.inputs['Base Color'].default_value[:]
                em_strength = n.inputs['Emission Strength'].default_value if 'Emission Strength' in n.inputs else 0
                em_color = n.inputs['Emission Color'].default_value[:] if 'Emission Color' in n.inputs else ()
                roughness = n.inputs['Roughness'].default_value if 'Roughness' in n.inputs else 0
                metalness = n.inputs['Metallic'].default_value if 'Metallic' in n.inputs else 0
                print(f"  Base Color: {base_color}")
                print(f"  Roughness: {roughness}, Metalness: {metalness}")
                print(f"  Emission Strength: {em_strength}, Emission Color: {em_color}")
