import bpy
import bmesh
import math
import random
from mathutils import Vector

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Clear orphan data
    for block in bpy.data.meshes:
        bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        bpy.data.materials.remove(block)

def create_materials():
    # 1. Grass / Meadow Material (Top plateau)
    mat_grass = bpy.data.materials.new(name="M_Island_Grass")
    mat_grass.use_nodes = True
    bsdf_grass = mat_grass.node_tree.nodes.get("Principled BSDF")
    if bsdf_grass:
        bsdf_grass.inputs["Base Color"].default_value = (0.18, 0.45, 0.16, 1.0) # Vibrant fantasy green
        bsdf_grass.inputs["Roughness"].default_value = 0.75

    # 2. Rock / Cliff Underbelly Material
    mat_rock = bpy.data.materials.new(name="M_Island_Rock")
    mat_rock.use_nodes = True
    bsdf_rock = mat_rock.node_tree.nodes.get("Principled BSDF")
    if bsdf_rock:
        bsdf_rock.inputs["Base Color"].default_value = (0.35, 0.30, 0.25, 1.0) # Warm sedimentary rock
        bsdf_rock.inputs["Roughness"].default_value = 0.9

    # 3. Upper Plateau Stone / Terraces
    mat_stone = bpy.data.materials.new(name="M_Island_Stone")
    mat_stone.use_nodes = True
    bsdf_stone = mat_stone.node_tree.nodes.get("Principled BSDF")
    if bsdf_stone:
        bsdf_stone.inputs["Base Color"].default_value = (0.65, 0.62, 0.55, 1.0) # Ancient sunlit stone
        bsdf_stone.inputs["Roughness"].default_value = 0.6

    # 4. River Water Material
    mat_water = bpy.data.materials.new(name="M_Island_Water")
    mat_water.use_nodes = True
    bsdf_water = mat_water.node_tree.nodes.get("Principled BSDF")
    if bsdf_water:
        bsdf_water.inputs["Base Color"].default_value = (0.12, 0.65, 0.85, 0.8) # Azure turquoise
        bsdf_water.inputs["Roughness"].default_value = 0.1
        if "Transmission Weight" in bsdf_water.inputs:
            bsdf_water.inputs["Transmission Weight"].default_value = 0.6
        elif "Transmission" in bsdf_water.inputs:
            bsdf_water.inputs["Transmission"].default_value = 0.6

    return mat_grass, mat_rock, mat_stone, mat_water

def build_floating_island(mat_grass, mat_rock, mat_stone):
    mesh = bpy.data.meshes.new(name="MainIsland_Terrain")
    obj = bpy.data.objects.new(name="MainIsland_Terrain", object_data=mesh)
    bpy.context.collection.objects.link(obj)

    obj.data.materials.append(mat_grass) # Index 0
    obj.data.materials.append(mat_rock)  # Index 1
    obj.data.materials.append(mat_stone) # Index 2

    bm = bmesh.new()

    # Island Base Dimensions:
    # Outer radius ~60m (Diameter ~120m)
    # Layers in Z from +12m (upper plateau), 0m (main terrain), down to -45m (keel / rock point)
    
    num_rings = 24
    segments_per_ring = 64
    max_radius = 58.0 # meters

    grid_verts = []

    # Helper noise for organic perimeter
    random.seed(42)

    def river_depth_at(x, y):
        # River path curves from (X=-10, Y=35) through center (X=5, Y=0) to cliff drop at (X=15, Y=-55)
        # Approximate river spline distance:
        t = (y + 55.0) / 90.0 # 0 at south cliff (Y=-55), 1 at north (Y=35)
        t = max(0.0, min(1.0, t))
        river_center_x = 15.0 - 25.0 * t + 8.0 * math.sin(t * math.pi * 2.5)
        dist_to_river = abs(x - river_center_x)
        
        river_width = 7.0 + 3.0 * (1.0 - t) # Wider at the waterfall cliff
        if dist_to_river < river_width:
            factor = math.cos((dist_to_river / river_width) * (math.pi / 2.0))
            return 3.5 * factor # Carve down up to 3.5m
        return 0.0

    def upper_plateau_elevation(x, y):
        # Stepped upper plateau located in North-West quadrant (X: -45 to -5, Y: 5 to 45)
        dx = (x - (-22.0)) / 22.0
        dy = (y - 25.0) / 20.0
        d = math.sqrt(dx*dx + dy*dy)
        if d < 1.0:
            # Smooth stepped plateau with a terrace step
            elev = (1.0 - d) * 11.0
            if elev > 5.0:
                elev = math.floor(elev / 3.0) * 3.0 + 3.0 # Stepped stone terraces
            return elev
        return 0.0

    # Build top surface rings (from center r=0 to r=max_radius)
    ring_radii = [0.0]
    for r_idx in range(1, num_rings + 1):
        ring_radii.append((r_idx / num_rings) * max_radius)

    vert_layers = []

    # Center vertex
    center_z = 1.5 + upper_plateau_elevation(0, 0) - river_depth_at(0, 0)
    v_center = bm.verts.new(Vector((0, 0, center_z)))
    vert_layers.append([v_center])

    for r_idx in range(1, len(ring_radii)):
        base_r = ring_radii[r_idx]
        current_ring = []
        is_perimeter = (r_idx == len(ring_radii) - 1)

        for s in range(segments_per_ring):
            angle = (s / segments_per_ring) * 2.0 * math.pi
            # Irregularity per angle
            noise_r = (math.sin(angle * 3.0) * 3.5 + 
                       math.sin(angle * 7.0 + 1.2) * 2.0 + 
                       math.cos(angle * 5.0) * 2.8)
            
            # Widen cliff drop zone at south (Y < -40)
            cur_r = base_r + (noise_r * (base_r / max_radius))
            x = math.cos(angle) * cur_r
            y = math.sin(angle) * cur_r

            # Calculate terrain elevation
            elevation = (math.sin(x * 0.08) * 1.5 + math.cos(y * 0.07) * 1.8)
            elevation += upper_plateau_elevation(x, y)
            
            # Carve river channel
            carve = river_depth_at(x, y)
            elevation -= carve

            # Slope slightly toward river and cliff edge
            if is_perimeter:
                elevation -= 1.0 # subtle cliff rim drop

            v = bm.verts.new(Vector((x, y, elevation)))
            current_ring.append(v)

        vert_layers.append(current_ring)

    # Face generation for center ring
    for s in range(segments_per_ring):
        s_next = (s + 1) % segments_per_ring
        f = bm.faces.new((v_center, vert_layers[1][s], vert_layers[1][s_next]))
        f.material_index = 0 # Grass

    # Face generation for outer concentric rings
    for r_idx in range(1, num_rings):
        inner = vert_layers[r_idx]
        outer = vert_layers[r_idx + 1]
        for s in range(segments_per_ring):
            s_next = (s + 1) % segments_per_ring
            v1 = inner[s]
            v2 = outer[s]
            v3 = outer[s_next]
            v4 = inner[s_next]
            f1 = bm.faces.new((v1, v2, v3))
            f2 = bm.faces.new((v1, v3, v4))
            
            # Check if part of the stepped plateau for stone material
            avg_x = (v1.co.x + v2.co.x + v3.co.x) / 3.0
            avg_y = (v1.co.y + v2.co.y + v3.co.y) / 3.0
            if upper_plateau_elevation(avg_x, avg_y) > 4.0:
                f1.material_index = 2 # Stone plateau
                f2.material_index = 2
            else:
                f1.material_index = 0 # Grass meadow

    # UNDERBELLY & JAGGED FLOATING CLIFFS
    # From perimeter ring (Z ~ 0) down to keel tips (Z ~ -45m)
    perimeter_verts = vert_layers[-1]
    
    underbelly_depths = [-8.0, -18.0, -30.0, -42.0]
    underbelly_scale_factors = [0.88, 0.65, 0.38, 0.12]

    prev_ring = perimeter_verts
    for layer_idx, (depth, scale) in enumerate(zip(underbelly_depths, underbelly_scale_factors)):
        layer_verts = []
        for s, p_vert in enumerate(perimeter_verts):
            angle = (s / segments_per_ring) * 2.0 * math.pi
            # Jagged crags noise
            crag_noise = (math.sin(angle * 9.0 + layer_idx) * 2.8 + 
                          math.cos(angle * 13.0) * 1.9)
            
            x = p_vert.co.x * scale + (math.cos(angle) * crag_noise)
            # Offset keel slightly toward the center-north to create asymmetrical dramatic balance
            y = p_vert.co.y * scale + (math.sin(angle) * crag_noise) + (layer_idx * 2.2)
            z = depth + (math.sin(s * 0.8) * 2.0)
            
            v = bm.verts.new(Vector((x, y, z)))
            layer_verts.append(v)

        # Bridge faces
        for s in range(segments_per_ring):
            s_next = (s + 1) % segments_per_ring
            v1 = prev_ring[s]
            v2 = layer_verts[s]
            v3 = layer_verts[s_next]
            v4 = prev_ring[s_next]
            f1 = bm.faces.new((v1, v2, v3))
            f2 = bm.faces.new((v1, v3, v4))
            f1.material_index = 1 # Rock
            f2.material_index = 1

        prev_ring = layer_verts

    # Final Keel Rock Tip (bottom tip)
    v_bottom_tip = bm.verts.new(Vector((2.0, 8.0, -46.0)))
    for s in range(segments_per_ring):
        s_next = (s + 1) % segments_per_ring
        f = bm.faces.new((prev_ring[s], v_bottom_tip, prev_ring[s_next]))
        f.material_index = 1 # Rock

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_river_and_waterfall(mat_water):
    mesh = bpy.data.meshes.new(name="River_Water")
    obj = bpy.data.objects.new(name="River_Water", object_data=mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_water)

    bm = bmesh.new()

    # River ribbons along the channel
    steps = 36
    width = 4.5

    river_path = []
    for i in range(steps + 1):
        t = i / steps
        # Matches river_depth_at spline
        y = 35.0 - (90.0 * t) # from +35 down to -55
        interp_t = (y + 55.0) / 90.0
        river_center_x = 15.0 - 25.0 * interp_t + 8.0 * math.sin(interp_t * math.pi * 2.5)
        # Z height along the river (starting elevated on upper terrain, sloping to cliff edge)
        z = 6.0 * interp_t - 1.2
        river_path.append(Vector((river_center_x, y, z)))

    left_verts = []
    right_verts = []

    for pt in river_path:
        vl = bm.verts.new(Vector((pt.x - width, pt.y, pt.z)))
        vr = bm.verts.new(Vector((pt.x + width, pt.y, pt.z)))
        left_verts.append(vl)
        right_verts.append(vr)

    for i in range(steps):
        v1 = left_verts[i]
        v2 = right_verts[i]
        v3 = right_verts[i+1]
        v4 = left_verts[i+1]
        bm.faces.new((v1, v2, v3, v4))

    # Waterfall drop sheet falling off southern cliff (from Y=-55 to Y=-58, Z=-1.2 down to Z=-38m into clouds)
    cliff_end_left = left_verts[-1]
    cliff_end_right = right_verts[-1]
    
    fall_steps = 12
    prev_fl = cliff_end_left
    prev_fr = cliff_end_right
    for j in range(1, fall_steps + 1):
        fall_t = j / fall_steps
        fall_z = cliff_end_left.co.z - (fall_t * 36.0)
        # Sways and widens into mist as it drops
        fall_y = cliff_end_left.co.y - (fall_t * 5.0)
        fall_w = width * (1.0 + fall_t * 1.5)
        center_x = (cliff_end_left.co.x + cliff_end_right.co.x) / 2.0
        
        fl = bm.verts.new(Vector((center_x - fall_w, fall_y, fall_z)))
        fr = bm.verts.new(Vector((center_x + fall_w, fall_y, fall_z)))
        bm.faces.new((prev_fl, prev_fr, fr, fl))
        prev_fl = fl
        prev_fr = fr

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_satellite_islands(mat_grass, mat_rock):
    # Satellite Island 2 (Memories / Gallery): Southwest
    mesh2 = bpy.data.meshes.new(name="Island2_Memories")
    obj2 = bpy.data.objects.new(name="Island2_Memories", object_data=mesh2)
    bpy.context.collection.objects.link(obj2)
    obj2.data.materials.append(mat_grass)
    obj2.data.materials.append(mat_rock)

    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=18.0, radius2=2.0, depth=22.0)
    # Invert cone so base is top plateau
    for v in bm.verts:
        v.co.z = -v.co.z
        if v.co.z > 0:
            v.co.z = v.co.z * 0.15 # Flat top meadow
    bm.to_mesh(mesh2)
    bm.free()
    obj2.location = Vector((-85.0, -45.0, -12.0))

    # Satellite Island 3 (Experiences / Ceremonies): Northeast
    mesh3 = bpy.data.meshes.new(name="Island3_Experiences")
    obj3 = bpy.data.objects.new(name="Island3_Experiences", object_data=mesh3)
    bpy.context.collection.objects.link(obj3)
    obj3.data.materials.append(mat_grass)
    obj3.data.materials.append(mat_rock)

    bm3 = bmesh.new()
    bmesh.ops.create_cone(bm3, cap_ends=True, cap_tris=False, segments=24, radius1=14.0, radius2=1.5, depth=18.0)
    for v in bm3.verts:
        v.co.z = -v.co.z
        if v.co.z > 0:
            v.co.z = v.co.z * 0.2
    bm3.to_mesh(mesh3)
    bm3.free()
    obj3.location = Vector((80.0, 50.0, -8.0))

def setup_lighting_and_render(output_png):
    # Add Sun Light (Golden sunrise)
    sun_data = bpy.data.lights.new(name="Sun_Sunrise", type='SUN')
    sun_data.energy = 4.0
    sun_data.color = (1.0, 0.92, 0.82) # Warm morning gold
    sun_obj = bpy.data.objects.new(name="Sun_Sunrise", object_data=sun_data)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(48), math.radians(25), math.radians(-55))

    # Add Sky Fill Light
    sky_data = bpy.data.lights.new(name="Sky_Fill", type='SUN')
    sky_data.energy = 1.5
    sky_data.color = (0.7, 0.85, 1.0) # Azure sky bounce
    sky_obj = bpy.data.objects.new(name="Sky_Fill", object_data=sky_data)
    bpy.context.collection.objects.link(sky_obj)
    sky_obj.rotation_euler = (math.radians(120), 0, math.radians(45))

    # Add Camera framing the 120m island
    cam_data = bpy.data.cameras.new(name="Overview_Camera")
    cam_obj = bpy.data.objects.new(name="Overview_Camera", object_data=cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector((95.0, -115.0, 68.0))
    cam_obj.rotation_euler = (math.radians(62), 0, math.radians(38))
    bpy.context.scene.camera = cam_obj

    # Render settings
    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = output_png

    try:
        bpy.ops.render.render(write_still=True)
        print(f"Render saved to: {output_png}")
    except Exception as e:
        print(f"Render note: {e}")

def main():
    print("=== Generating ASTRA 'World Above The Clouds' 3D Islands ===")
    reset_scene()
    
    mat_grass, mat_rock, mat_stone, mat_water = create_materials()
    
    # 1. Main Island (~120m wide base with stepped plateau & carved river channel)
    island_obj = build_floating_island(mat_grass, mat_rock, mat_stone)
    print("Main Island base geometry generated.")

    # 2. Central River & Cliffside Waterfall Drop
    river_obj = build_river_and_waterfall(mat_water)
    print("River and waterfall drop sheet generated.")

    # 3. Satellite Islands (Memories & Experiences)
    build_satellite_islands(mat_grass, mat_rock)
    print("Satellite islands generated.")

    # 4. Render Preview
    output_png = r"c:\Users\admin\Documents\ASTRA FEST\public\models\island_preview.png"
    setup_lighting_and_render(output_png)

    # 5. Export Optimized GLB
    output_glb = r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_floating_world.glb"
    bpy.ops.export_scene.gltf(
        filepath=output_glb,
        export_format='GLB',
        use_selection=False,
        export_materials='EXPORT',
        export_colors=True,
        export_yup=True
    )
    print(f"SUCCESS: Exported GLB to: {output_glb}")

if __name__ == "__main__":
    main()
