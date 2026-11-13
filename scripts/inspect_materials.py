import bpy

print("=== ARCH OBJECTS & MATERIALS ===")
for o in bpy.data.objects:
    if any(k.lower() in o.name.lower() for k in ['entrance', 'gateway', 'arch', 'portal', 'light']):
        mats = [m.name for m in o.data.materials if m] if hasattr(o, "data") and hasattr(o.data, "materials") else []
        print(f"OBJ: {o.name} | parent: {o.parent.name if o.parent else 'None'} | mats: {mats}")

print("\n=== EMISSIVE MATERIALS ===")
for m in bpy.data.materials:
    if m.use_nodes:
        for node in m.node_tree.nodes:
            if node.type == 'EMISSION':
                strength = node.inputs['Strength'].default_value if 'Strength' in node.inputs else 0
                print(f"MAT (Emission Node): {m.name} strength={strength}")
            elif node.type == 'BSDF_PRINCIPLED':
                em_strength = node.inputs['Emission Strength'].default_value if 'Emission Strength' in node.inputs else 0
                em_color = node.inputs['Emission Color'].default_value[:] if 'Emission Color' in node.inputs else ()
                if em_strength > 0:
                    print(f"MAT (Principled BSDF): {m.name} em_strength={em_strength} em_color={em_color[:3]}")
