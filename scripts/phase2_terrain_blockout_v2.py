import bpy
import bmesh
import math
from mathutils import Vector, Matrix, Euler

def set_mat(mat, color=(0.8, 0.8, 0.8, 1.0), roughness=0.6, metallic=0.0):
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = color
    if bsdf and "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if bsdf and "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    
    cols = {
        "Terrain": bpy.data.collections.new("Terrain_Blockout"),
        "Underside": bpy.data.collections.new("Floating_Underside"),
        "Mountains": bpy.data.collections.new("Mountains_Blockout"),
        "Water": bpy.data.collections.new("Rivers_And_Waterfalls"),
        "Districts": bpy.data.collections.new("Program_Districts"),
        "Cameras": bpy.data.collections.new("Camera_Markers"),
        "Lighting": bpy.data.collections.new("Lighting")
    }
    for col in cols.values():
        bpy.context.scene.collection.children.link(col)
    return cols

def create_blockout_materials():
    mats = {}
    mats["terrain"] = bpy.data.materials.new("M_Terrain_Blockout")
    set_mat(mats["terrain"], color=(0.20, 0.48, 0.18, 1.0), roughness=0.85)

    mats["plateau"] = bpy.data.materials.new("M_Plateau_Blockout")
    set_mat(mats["plateau"], color=(0.28, 0.58, 0.24, 1.0), roughness=0.75)

    mats["stone"] = bpy.data.materials.new("M_Stone_Plaza")
    set_mat(mats["stone"], color=(0.72, 0.68, 0.60, 1.0), roughness=0.7)

    mats["rock"] = bpy.data.materials.new("M_Rock_Underside")
    set_mat(mats["rock"], color=(0.35, 0.30, 0.24, 1.0), roughness=0.95)

    mats["mountain"] = bpy.data.materials.new("M_Mountain_Heights")
    set_mat(mats["mountain"], color=(0.48, 0.46, 0.44, 1.0), roughness=0.9)

    mats["water"] = bpy.data.materials.new("M_Water_Blockout")
    set_mat(mats["water"], color=(0.0, 0.70, 0.88, 0.8), roughness=0.1)

    mats["tech"] = bpy.data.materials.new("M_Marker_Tech")
    set_mat(mats["tech"], color=(0.0, 0.9, 1.0, 1.0), roughness=0.3)

    mats["gaming"] = bpy.data.materials.new("M_Marker_Gaming")
    set_mat(mats["gaming"], color=(0.2, 0.4, 1.0, 1.0), roughness=0.3)

    mats["dance"] = bpy.data.materials.new("M_Marker_Dance")
    set_mat(mats["dance"], color=(0.85, 0.15, 0.85, 1.0), roughness=0.3)

    mats["music"] = bpy.data.materials.new("M_Marker_Music")
    set_mat(mats["music"], color=(1.0, 0.5, 0.05, 1.0), roughness=0.3)

    mats["arts"] = bpy.data.materials.new("M_Marker_Arts")
    set_mat(mats["arts"], color=(0.95, 0.75, 0.1, 1.0), roughness=0.3)

    mats["management"] = bpy.data.materials.new("M_Marker_Management")
    set_mat(mats["management"], color=(0.1, 0.85, 0.4, 1.0), roughness=0.3)

    mats["celestial"] = bpy.data.materials.new("M_Marker_Celestial")
    set_mat(mats["celestial"], color=(1.0, 0.95, 0.75, 1.0), roughness=0.2)

    return mats

def build_organic_continent(cols, mats):
    """
    Builds the 900 x 600 continent using concentric topological rings
    guaranteeing a smooth, organic curved perimeter with NO stairstepping!
    """
    mesh = bpy.data.meshes.new("Continent_Terrain")
    obj = bpy.data.objects.new("Continent_Terrain", mesh)
    cols["Terrain"].objects.link(obj)

    obj.data.materials.append(mats["terrain"])  # 0
    obj.data.materials.append(mats["rock"])     # 1
    obj.data.materials.append(mats["plateau"])  # 2
    obj.data.materials.append(mats["mountain"]) # 3

    bm = bmesh.new()

    num_rings = 42
    segments = 96
    
    # 900 units long (Y), 600 units wide (X)
    half_y_span = 440.0
    half_x_span = 290.0

    def get_island_radius(angle):
        # Organic winged falcon silhouette
        # angle = 0 is East (+X), pi/2 is North (+Y), pi is West (-X), -pi/2 is South (-Y)
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)

        # Base elliptical radius
        r_x = half_x_span
        r_y = half_y_span
        
        # Asymmetrical taper at south (-pi/2) for grand gateway bridgehead
        if sin_a < 0:
            south_factor = 1.0 + 0.35 * sin_a # narrower at south
            r_x *= south_factor

        # Asymmetrical wing flare at East/West (cos_a)
        wing_flare = 1.0 + 0.15 * math.sin(sin_a * 2.0)
        r_x *= wing_flare

        # Organic coast noise
        noise = (math.sin(angle * 3.0) * 18.0 + 
                 math.cos(angle * 7.0 + 0.5) * 12.0 + 
                 math.sin(angle * 11.0) * 8.0)
        
        # Combine into 2D polar vector
        dx = cos_a * r_x
        dy = sin_a * r_y
        dist = math.sqrt(dx*dx + dy*dy) + noise
        return dist

    def get_elevation(x, y, r_fraction):
        # Base elevation rises from South (-400, Z ~ +15) to North (+300, Z ~ +90)
        ny = y / half_y_span # -1 to +1
        nx = x / half_x_span

        elevation = 22.0 + (ny + 0.75) * 55.0

        # Northern Mountain Ridge (Y > 150)
        if ny > 0.35:
            dist_to_mountain = math.sqrt((nx / 0.55)**2 + ((ny - 0.65) / 0.35)**2)
            if dist_to_mountain < 1.0:
                elevation += (1.0 - dist_to_mountain)**1.5 * 85.0 # Peaks up to Z = +140

        # Western Tech Wing Plateau (X: -240 to -80, Y: -100 to +100)
        if -250 < x < -70 and -110 < y < 110:
            elevation += 16.0

        # Eastern Performance Wing Plateau (X: +70 to +250, Y: -110 to +110)
        if 70 < x < 250 and -110 < y < 110:
            elevation += 15.0

        # Central River Canyon Carve (X ~ 0)
        river_center_x = math.sin(ny * math.pi * 1.5) * 45.0
        dist_to_river = abs(x - river_center_x)
        if dist_to_river < 32.0 and ny < 0.65:
            carve = math.cos((dist_to_river / 32.0) * (math.pi / 2.0)) * 22.0
            elevation -= carve

        # Natural rolling terrain hills
        elevation += math.sin(x * 0.03) * 5.0 + math.cos(y * 0.025) * 7.0

        # Cliff edge drop at perimeter (last 5% of radius)
        if r_fraction > 0.95:
            edge_drop = (r_fraction - 0.95) / 0.05 * 12.0
            elevation -= edge_drop

        return elevation

    # Build concentric rings from center to perimeter
    vert_rings = []
    
    # Center vertex
    center_z = get_elevation(0, 0, 0.0)
    v_center = bm.verts.new(Vector((0, 0, center_z)))
    vert_rings.append([v_center])

    for r_idx in range(1, num_rings + 1):
        r_frac = r_idx / num_rings
        current_ring = []
        for s in range(segments):
            angle = (s / segments) * 2.0 * math.pi
            max_r = get_island_radius(angle)
            cur_r = r_frac * max_r

            # Stretch along Y/X based on angle
            x = math.cos(angle) * cur_r
            y = math.sin(angle) * cur_r
            z = get_elevation(x, y, r_frac)

            v = bm.verts.new(Vector((x, y, z)))
            current_ring.append(v)
        vert_rings.append(current_ring)

    # Faces for center ring
    for s in range(segments):
        s_next = (s + 1) % segments
        f = bm.faces.new((v_center, vert_rings[1][s], vert_rings[1][s_next]))
        f.material_index = 0

    # Faces for concentric top rings
    for r_idx in range(1, num_rings):
        inner = vert_rings[r_idx]
        outer = vert_rings[r_idx + 1]
        for s in range(segments):
            s_next = (s + 1) % segments
            v1 = inner[s]
            v2 = outer[s]
            v3 = outer[s_next]
            v4 = inner[s_next]

            f1 = bm.faces.new((v1, v2, v3))
            f2 = bm.faces.new((v1, v3, v4))

            avg_z = (v1.co.z + v2.co.z + v3.co.z) / 3.0
            if avg_z > 85.0:
                f1.material_index = 3 # Mountain
                f2.material_index = 3
            elif avg_z > 45.0:
                f1.material_index = 2 # Plateau
                f2.material_index = 2
            else:
                f1.material_index = 0 # Meadow

    # FLOATING CRAGGY UNDERSIDE (Descending from perimeter down to Z = -180)
    perimeter_ring = vert_rings[-1]
    underside_layers = [
        (-40.0, 0.85),
        (-90.0, 0.60),
        (-140.0, 0.32),
        (-170.0, 0.12)
    ]

    prev_ring = perimeter_ring
    for layer_idx, (z_depth, scale) in enumerate(underside_layers):
        current_layer = []
        for s, p_vert in enumerate(perimeter_ring):
            angle = (s / segments) * 2.0 * math.pi
            crag_noise = (math.sin(angle * 7.0 + layer_idx) * 18.0 + 
                          math.cos(angle * 13.0) * 12.0)
            
            x = p_vert.co.x * scale + math.cos(angle) * crag_noise
            y = p_vert.co.y * scale + math.sin(angle) * crag_noise + (layer_idx * 10.0)
            z = z_depth + math.sin(s * 0.4) * 8.0
            v = bm.verts.new(Vector((x, y, z)))
            current_layer.append(v)

        for s in range(segments):
            s_next = (s + 1) % segments
            f1 = bm.faces.new((prev_ring[s], current_layer[s], current_layer[s_next]))
            f2 = bm.faces.new((prev_ring[s], current_layer[s_next], prev_ring[s_next]))
            f1.material_index = 1 # Rock
            f2.material_index = 1
        prev_ring = current_layer

    # Final Stalactite Root Tip
    v_tip = bm.verts.new(Vector((0.0, 40.0, -185.0)))
    for s in range(segments):
        s_next = (s + 1) % segments
        f = bm.faces.new((prev_ring[s], v_tip, prev_ring[s_next]))
        f.material_index = 1

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_river_and_waterfalls(cols, mats):
    mesh = bpy.data.meshes.new("River_And_Waterfalls")
    obj = bpy.data.objects.new("River_And_Waterfalls", mesh)
    cols["Water"].objects.link(obj)
    obj.data.materials.append(mats["water"])

    bm = bmesh.new()

    # River Spline points
    river_path = [
        Vector((0, 240, 75)),
        Vector((-25, 160, 52)),
        Vector((18, 70, 38)),
        Vector((0, -60, 26)),     # Central Lake
        Vector((-16, -180, 20)),
        Vector((0, -320, 15)),
        Vector((0, -395, 11))     # Waterfall cliff lip
    ]

    width = 18.0
    left_v = []
    right_v = []
    for pt in river_path:
        left_v.append(bm.verts.new(Vector((pt.x - width, pt.y, pt.z))))
        right_v.append(bm.verts.new(Vector((pt.x + width, pt.y, pt.z))))

    for i in range(len(river_path) - 1):
        bm.faces.new((left_v[i], right_v[i], right_v[i+1], left_v[i+1]))

    # Central Plaza Circular Lake Basin (Y = -60, Radius = 48)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=28,
        radius1=48.0,
        radius2=48.0,
        depth=1.8,
        matrix=Matrix.Translation(Vector((0, -60, 26.2)))
    )

    # 3 Monumental 130m Southern Waterfalls plunging into clouds
    wf_spouts = [
        Vector((-48.0, -390.0, 11.0)),
        Vector((0.0, -400.0, 11.0)),
        Vector((48.0, -390.0, 11.0))
    ]

    for spout in wf_spouts:
        w_w = 16.0
        w_drop = 135.0
        w_curve = 25.0

        v1 = bm.verts.new(Vector((spout.x - w_w, spout.y, spout.z)))
        v2 = bm.verts.new(Vector((spout.x + w_w, spout.y, spout.z)))
        v3 = bm.verts.new(Vector((spout.x + w_w * 1.8, spout.y - w_curve, spout.z - w_drop)))
        v4 = bm.verts.new(Vector((spout.x - w_w * 1.8, spout.y - w_curve, spout.z - w_drop)))

        bm.faces.new((v1, v2, v3, v4))

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_district_architecture_blockouts(cols, mats):
    """
    Creates recognizable architectural silhouettes for each district:
    - Gateway: Twin stone towers with portal
    - Coding: Curved cyber pavilion with arches
    - Gaming: Geodesic dome stadium
    - Dance: Stepped circular amphitheater
    - Music: Classical semicircular colonnade
    - Photography: Camera pavilion
    - Celestial Spire: Tall soaring crystal citadel
    """
    
    # 1. Southern Gateway (Twin Towers + Portal Arch)
    gw_mesh = bpy.data.meshes.new("Blockout_Southern_Gateway")
    gw_obj = bpy.data.objects.new("Blockout_Southern_Gateway", gw_mesh)
    cols["Districts"].objects.link(gw_obj)
    gw_obj.location = Vector((0, -380, 15))
    gw_obj.data.materials.append(mats["stone"])
    bm = bmesh.new()
    # Left Tower
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((-14, 0, 18))) @ Matrix.Diagonal((8, 8, 36, 1)))
    # Right Tower
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((14, 0, 18))) @ Matrix.Diagonal((8, 8, 36, 1)))
    # Arch Portal Crossbar
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, 0, 26))) @ Matrix.Diagonal((24, 6, 8, 1)))
    bm.to_mesh(gw_mesh)
    bm.free()

    # 2. Central Plaza Promenade & Fountain
    pl_mesh = bpy.data.meshes.new("Blockout_Central_Plaza")
    pl_obj = bpy.data.objects.new("Blockout_Central_Plaza", pl_mesh)
    cols["Districts"].objects.link(pl_obj)
    pl_obj.location = Vector((0, -60, 27))
    pl_obj.data.materials.append(mats["stone"])
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=36, radius2=36, depth=3.0)
    # Center Monument
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=6, radius2=2, depth=22, matrix=Matrix.Translation(Vector((0, 0, 12))))
    bm.to_mesh(pl_mesh)
    bm.free()

    # 3. Coding Pavilion (West Wing, (-160, 40, 52))
    cp_mesh = bpy.data.meshes.new("Blockout_Coding_Pavilion")
    cp_obj = bpy.data.objects.new("Blockout_Coding_Pavilion", cp_mesh)
    cols["Districts"].objects.link(cp_obj)
    cp_obj.location = Vector((-160, 40, 52))
    cp_obj.data.materials.append(mats["tech"])
    bm = bmesh.new()
    # Oval cyber structure
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((45, 32, 16, 1)))
    # Sweeping roof arch
    bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=20, radius2=20, depth=30, matrix=Matrix.Translation(Vector((0, 0, 12))) @ Matrix.Rotation(math.pi/2, 4, 'Y'))
    bm.to_mesh(cp_mesh)
    bm.free()

    # 4. Gaming Arena Dome (West Wing, (-220, -60, 48))
    ga_mesh = bpy.data.meshes.new("Blockout_Gaming_Arena")
    ga_obj = bpy.data.objects.new("Blockout_Gaming_Arena", ga_mesh)
    cols["Districts"].objects.link(ga_obj)
    ga_obj.location = Vector((-220, -60, 48))
    ga_obj.data.materials.append(mats["gaming"])
    bm = bmesh.new()
    # Base plaza
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=38, radius2=38, depth=4.0)
    # Geodesic Dome
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=26, matrix=Matrix.Translation(Vector((0, 0, 14))))
    bm.to_mesh(ga_mesh)
    bm.free()

    # 5. Dance Arena (East Wing, (120, -210, 30))
    da_mesh = bpy.data.meshes.new("Blockout_Dance_Arena")
    da_obj = bpy.data.objects.new("Blockout_Dance_Arena", da_mesh)
    cols["Districts"].objects.link(da_obj)
    da_obj.location = Vector((120, -210, 30))
    da_obj.data.materials.append(mats["dance"])
    bm = bmesh.new()
    # Tiered circular steps
    for tier in range(3):
        r = 32 - tier * 6
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=r, radius2=r, depth=3.0, matrix=Matrix.Translation(Vector((0, 0, tier * 3.0))))
    bm.to_mesh(da_mesh)
    bm.free()

    # 6. Music Zone Amphitheatre (East Wing, (180, 50, 50))
    mz_mesh = bpy.data.meshes.new("Blockout_Music_Zone")
    mz_obj = bpy.data.objects.new("Blockout_Music_Zone", mz_mesh)
    cols["Districts"].objects.link(mz_obj)
    mz_obj.location = Vector((180, 50, 50))
    mz_obj.data.materials.append(mats["music"])
    bm = bmesh.new()
    # Semicircular acoustic shell
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=32, radius2=32, depth=6.0)
    bm.to_mesh(mz_mesh)
    bm.free()

    # 7. Photography Terrace (West Wing, (-210, -200, 32))
    ph_mesh = bpy.data.meshes.new("Blockout_Photography_Terrace")
    ph_obj = bpy.data.objects.new("Blockout_Photography_Terrace", ph_mesh)
    cols["Districts"].objects.link(ph_obj)
    ph_obj.location = Vector((-210, -200, 32))
    ph_obj.data.materials.append(mats["arts"])
    bm = bmesh.new()
    # Camera body blockout
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, 0, 8))) @ Matrix.Diagonal((28, 16, 16, 1)))
    # Lens cylinder
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=8, radius2=8, depth=10, matrix=Matrix.Translation(Vector((0, 10, 8))) @ Matrix.Rotation(math.pi/2, 4, 'X'))
    bm.to_mesh(ph_mesh)
    bm.free()

    # 8. Celestial Main Stage / Mountain Spire (North Summit, (0, 260, 120))
    cs_mesh = bpy.data.meshes.new("Blockout_Celestial_Spire")
    cs_obj = bpy.data.objects.new("Blockout_Celestial_Spire", cs_mesh)
    cols["Districts"].objects.link(cs_obj)
    cs_obj.location = Vector((0, 260, 120))
    cs_obj.data.materials.append(mats["celestial"])
    bm = bmesh.new()
    # Towering cathedral citadel
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, 0, 20))) @ Matrix.Diagonal((36, 36, 40, 1)))
    # Soaring Spire needle reaching Z = +190
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=10, radius2=0.5, depth=55, matrix=Matrix.Translation(Vector((0, 0, 65))))
    bm.to_mesh(cs_mesh)
    bm.free()

def setup_lighting_and_renders(cols):
    # Sun & Atmosphere
    sun_data = bpy.data.lights.new("Sun_Sunrise", type='SUN')
    sun_data.energy = 4.8
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new("Sun_Sunrise", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(45), math.radians(20), math.radians(-45)))

    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 2.0
    fill_data.color = (0.65, 0.85, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    cols["Lighting"].objects.link(fill_obj)
    fill_obj.rotation_euler = Euler((math.radians(110), 0, math.radians(45)))

    # Set world background color (warm daylight horizon)
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World_Daylight")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = (0.62, 0.82, 0.98, 1.0)
        bg_node.inputs["Strength"].default_value = 1.2

    # Render Camera Views
    views = [
        {
            "name": "Phase2_View1_Overview",
            "pos": Vector((0, -840, 380)),
            "rot": Euler((math.radians(64), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view1_overview.png"
        },
        {
            "name": "Phase2_View2_Waterfall_Cliffs",
            "pos": Vector((0, -560, 45)),
            "rot": Euler((math.radians(82), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view2_waterfall_cliffs.png"
        },
        {
            "name": "Phase2_View3_West_Tech_District",
            "pos": Vector((-260, -220, 130)),
            "rot": Euler((math.radians(58), 0, math.radians(-38))),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view3_tech_gaming.png"
        }
    ]

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720

    cam_data = bpy.data.cameras.new("Render_Camera")
    cam_data.lens = 30
    cam_obj = bpy.data.objects.new("Render_Camera", cam_data)
    cols["Cameras"].objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    for v in views:
        cam_obj.location = v["pos"]
        cam_obj.rotation_euler = v["rot"]
        bpy.context.scene.render.filepath = v["path"]
        try:
            bpy.ops.render.render(write_still=True)
            print(f"Rendered: {v['path']}")
        except Exception as e:
            print(f"Error rendering {v['name']}: {e}")

def main():
    print("=== Executing Phase 2: Enhanced Large-Scale Terrain Blockout ===")
    cols = reset_scene()
    mats = create_blockout_materials()

    # 1. Smooth Organic Continent Mass (900 x 600)
    build_organic_continent(cols, mats)
    print("1. Organic continent mass generated.")

    # 2. Rivers & 130m Waterfalls
    build_river_and_waterfalls(cols, mats)
    print("2. River network and waterfalls generated.")

    # 3. Architectural District Silhouettes
    build_district_architecture_blockouts(cols, mats)
    print("3. Architectural district blockouts generated.")

    # 4. Lighting & Multi-Angle Renders
    setup_lighting_and_renders(cols)

    # 5. Save Native .blend
    blend_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_blockout.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved native Blender project: {blend_path}")

    # 6. Export GLB
    glb_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_blockout.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_materials='EXPORT',
        export_yup=True
    )
    print(f"Exported Phase 2 Blockout GLB: {glb_path}")
    print("=== Phase 2 Execution Completed Successfully ===")

if __name__ == "__main__":
    main()
