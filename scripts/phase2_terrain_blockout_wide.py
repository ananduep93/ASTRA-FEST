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
    set_mat(mats["terrain"], color=(0.18, 0.46, 0.16, 1.0), roughness=0.85)

    mats["plateau"] = bpy.data.materials.new("M_Plateau_Blockout")
    set_mat(mats["plateau"], color=(0.26, 0.55, 0.22, 1.0), roughness=0.75)

    mats["stone"] = bpy.data.materials.new("M_Stone_Plaza")
    set_mat(mats["stone"], color=(0.72, 0.68, 0.60, 1.0), roughness=0.7)

    mats["rock"] = bpy.data.materials.new("M_Rock_Underside")
    set_mat(mats["rock"], color=(0.35, 0.30, 0.24, 1.0), roughness=0.95)

    mats["mountain"] = bpy.data.materials.new("M_Mountain_Heights")
    set_mat(mats["mountain"], color=(0.46, 0.44, 0.42, 1.0), roughness=0.9)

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

def build_massive_organic_continent(cols, mats):
    """
    Builds the MASSIVE ~1400 x 1000 continent (Length Y ~ 1360, Width X ~ 1020)
    with wide winged bays, deep central river canyon, elevated highland plateaus,
    and colossal floating underside keel down to Z = -220.
    """
    mesh = bpy.data.meshes.new("Massive_Continent_Terrain")
    obj = bpy.data.objects.new("Massive_Continent_Terrain", mesh)
    cols["Terrain"].objects.link(obj)

    obj.data.materials.append(mats["terrain"])  # 0
    obj.data.materials.append(mats["rock"])     # 1
    obj.data.materials.append(mats["plateau"])  # 2
    obj.data.materials.append(mats["mountain"]) # 3

    bm = bmesh.new()

    num_rings = 48
    segments = 112
    
    # 1400 units long (Y), 1020 units wide (X)
    half_y_span = 680.0
    half_x_span = 510.0

    def get_island_radius(angle):
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)

        r_x = half_x_span
        r_y = half_y_span
        
        # Southern Gateway Bridgehead (-pi/2)
        if sin_a < 0:
            south_taper = 1.0 + 0.42 * sin_a
            r_x *= south_taper

        # Wide Wing Flare East/West (cos_a)
        wing_flare = 1.0 + 0.22 * math.sin(sin_a * 2.0)
        r_x *= wing_flare

        # Coastline Fjord & Promontory Noise
        noise = (math.sin(angle * 3.0) * 32.0 + 
                 math.cos(angle * 7.0 + 0.8) * 22.0 + 
                 math.sin(angle * 11.0) * 14.0)
        
        dx = cos_a * r_x
        dy = sin_a * r_y
        dist = math.sqrt(dx*dx + dy*dy) + noise
        return dist

    def get_elevation(x, y, r_fraction):
        ny = y / half_y_span
        nx = x / half_x_span

        # Base elevation slopes up toward the north
        elevation = 28.0 + (ny + 0.8) * 85.0

        # Northern Mountain Spine (Y > 200, ny > 0.3)
        if ny > 0.25:
            dist_to_mountain = math.sqrt((nx / 0.5)**2 + ((ny - 0.65) / 0.38)**2)
            if dist_to_mountain < 1.0:
                elevation += (1.0 - dist_to_mountain)**1.4 * 125.0 # Mountain crest up to Z = +210

        # Western Wing Plateau (Gaming & Tech District)
        if -420 < x < -120 and -180 < y < 160:
            elevation += 22.0

        # Eastern Wing Plateau (Dance & Music District)
        if 120 < x < 420 and -180 < y < 160:
            elevation += 20.0

        # Central River Canyon (Broad winding gorge)
        river_center_x = math.sin(ny * math.pi * 1.5) * 65.0
        dist_to_river = abs(x - river_center_x)
        if dist_to_river < 52.0 and ny < 0.6:
            carve = math.cos((dist_to_river / 52.0) * (math.pi / 2.0)) * 32.0
            elevation -= carve

        # Natural rolling meadows & hills
        elevation += math.sin(x * 0.018) * 8.0 + math.cos(y * 0.015) * 10.0

        # Perimeter cliff edge drop
        if r_fraction > 0.95:
            edge_drop = (r_fraction - 0.95) / 0.05 * 16.0
            elevation -= edge_drop

        return elevation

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

    # Faces for top rings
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
            if avg_z > 120.0:
                f1.material_index = 3 # Mountain Peak
                f2.material_index = 3
            elif avg_z > 60.0:
                f1.material_index = 2 # Elevated Plateau
                f2.material_index = 2
            else:
                f1.material_index = 0 # Lush Meadow

    # FLOATING UNDERBELLY KEEL (Deep stalactites down to Z = -220)
    perimeter_ring = vert_rings[-1]
    underside_layers = [
        (-55.0, 0.85),
        (-120.0, 0.60),
        (-180.0, 0.35),
        (-210.0, 0.14)
    ]

    prev_ring = perimeter_ring
    for layer_idx, (z_depth, scale) in enumerate(underside_layers):
        current_layer = []
        for s, p_vert in enumerate(perimeter_ring):
            angle = (s / segments) * 2.0 * math.pi
            crag_noise = (math.sin(angle * 7.0 + layer_idx) * 28.0 + 
                          math.cos(angle * 13.0) * 18.0)
            
            x = p_vert.co.x * scale + math.cos(angle) * crag_noise
            y = p_vert.co.y * scale + math.sin(angle) * crag_noise + (layer_idx * 15.0)
            z = z_depth + math.sin(s * 0.35) * 12.0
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
    v_tip = bm.verts.new(Vector((0.0, 60.0, -225.0)))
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

def build_grand_river_and_waterfalls(cols, mats):
    """
    Expansive river system, large central lake, and 5 monumental 160m southern waterfalls.
    """
    mesh = bpy.data.meshes.new("Grand_River_System")
    obj = bpy.data.objects.new("Grand_River_System", mesh)
    cols["Water"].objects.link(obj)
    obj.data.materials.append(mats["water"])

    bm = bmesh.new()

    # Grand River Path from Mountain Springs to Southern Falls
    river_path = [
        Vector((0, 360, 110)),
        Vector((-35, 240, 75)),
        Vector((25, 120, 52)),
        Vector((0, -80, 35)),       # Central Lake Plaza
        Vector((-25, -260, 26)),
        Vector((0, -460, 20)),      # Approaching Gateway
        Vector((0, -560, 14))       # Southern Waterfall Lip
    ]

    width = 28.0
    left_v = []
    right_v = []
    for pt in river_path:
        left_v.append(bm.verts.new(Vector((pt.x - width, pt.y, pt.z))))
        right_v.append(bm.verts.new(Vector((pt.x + width, pt.y, pt.z))))

    for i in range(len(river_path) - 1):
        bm.faces.new((left_v[i], right_v[i], right_v[i+1], left_v[i+1]))

    # Expansive Central Lake Basin (Y = -80, Radius = 70m)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=32,
        radius1=68.0,
        radius2=68.0,
        depth=2.2,
        matrix=Matrix.Translation(Vector((0, -80, 35.5)))
    )

    # 5 Colossal 160m Southern Waterfalls
    wf_spouts = [
        Vector((-90.0, -550.0, 14.0)),
        Vector((-45.0, -560.0, 14.0)),
        Vector((0.0, -565.0, 14.0)),
        Vector((45.0, -560.0, 14.0)),
        Vector((90.0, -550.0, 14.0))
    ]

    for spout in wf_spouts:
        w_w = 20.0
        w_drop = 165.0
        w_curve = 32.0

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

def build_spacious_district_markers(cols, mats):
    """
    Distributes the 16+ program venues across the 1400x1000 landmass with
    generous spacing, ensuring room for forests, bridges, and cinematic flight.
    """
    districts = [
        # (Name, Pos(X,Y,Z), Radius, Height, MatKey)
        # --- Southern Entrance & Gateway ---
        ("01_Southern_Gateway", (0, -540, 18), 24, 42, "celestial"),
        
        # --- Central Plaza & Hub ---
        ("02_Central_Grand_Plaza", (0, -80, 38), 52, 14, "celestial"),

        # --- West Wing: Tech, Gaming & Visual Arts (Spacious Bay) ---
        ("03_Coding_Pavilion", (-240, 80, 68), 35, 24, "tech"),
        ("04_Gaming_Arena", (-320, -70, 62), 42, 32, "gaming"),
        ("05_Photography_Terrace", (-310, -290, 42), 30, 22, "arts"),
        ("06_Art_Culture_Studio", (-140, -320, 32), 32, 18, "arts"),

        # --- East Wing: Performance, Music & Drama (Spacious Bay) ---
        ("07_Dance_Arena", (180, -300, 40), 38, 28, "dance"),
        ("08_Music_Zone_Amphitheatre", (270, 80, 66), 38, 22, "music"),
        ("09_Theatre_Hall", (350, -60, 72), 32, 28, "dance"),
        ("10_ASTRA_Memories_Gallery", (340, -320, 36), 26, 32, "celestial"),
        ("11_Festival_Experiences_Altar", (420, -400, 28), 24, 28, "celestial"),

        # --- North Highlands: Executive Management & Summit ---
        ("12_Best_Manager_Crucible", (-130, 260, 105), 28, 22, "management"),
        ("13_Business_Quiz_Forum", (130, 260, 105), 28, 22, "management"),
        ("14_Scavenger_Hunt_Base", (-60, 150, 62), 24, 16, "management"),
        ("15_Reel_Media_Studio", (240, -180, 52), 26, 20, "arts"),

        # --- The Crown Summit ---
        ("16_Celestial_Main_Stage_Spire", (0, 380, 160), 45, 65, "celestial"),
    ]

    for name, pos, radius, height, mat_key in districts:
        mesh = bpy.data.meshes.new(f"Blockout_{name}")
        obj = bpy.data.objects.new(f"Blockout_{name}", mesh)
        cols["Districts"].objects.link(obj)
        obj.data.materials.append(mats[mat_key])

        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=20,
            radius1=radius,
            radius2=radius * 0.88,
            depth=height,
            matrix=Matrix.Translation(Vector((0, 0, height / 2.0)))
        )
        bm.to_mesh(mesh)
        bm.free()

        obj.location = Vector(pos)

    # Architectural Landmark Blockouts (Identifiable Shapes)
    # Southern Gateway Twin Towers
    gw_mesh = bpy.data.meshes.new("Arches_Southern_Gateway")
    gw_obj = bpy.data.objects.new("Arches_Southern_Gateway", gw_mesh)
    cols["Districts"].objects.link(gw_obj)
    gw_obj.location = Vector((0, -540, 18))
    gw_obj.data.materials.append(mats["stone"])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((-18, 0, 26))) @ Matrix.Diagonal((10, 10, 52, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((18, 0, 26))) @ Matrix.Diagonal((10, 10, 52, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, 0, 38))) @ Matrix.Diagonal((36, 8, 12, 1)))
    bm.to_mesh(gw_mesh)
    bm.free()

    # Celestial Summit Needle Spire (Reaches Z = +230)
    spire_mesh = bpy.data.meshes.new("Summit_Spire_Needle")
    spire_obj = bpy.data.objects.new("Summit_Spire_Needle", spire_mesh)
    cols["Districts"].objects.link(spire_obj)
    spire_obj.location = Vector((0, 380, 160))
    spire_obj.data.materials.append(mats["celestial"])
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=16,
        radius1=12.0,
        radius2=0.5,
        depth=70.0,
        matrix=Matrix.Translation(Vector((0, 0, 75.0)))
    )
    bm.to_mesh(spire_mesh)
    bm.free()

def setup_wide_lighting_and_renders(cols):
    sun_data = bpy.data.lights.new("Sun_Sunrise", type='SUN')
    sun_data.energy = 5.0
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new("Sun_Sunrise", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(45), math.radians(20), math.radians(-45)))

    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 2.2
    fill_data.color = (0.65, 0.85, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    cols["Lighting"].objects.link(fill_obj)
    fill_obj.rotation_euler = Euler((math.radians(110), 0, math.radians(45)))

    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World_Daylight")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = (0.64, 0.84, 0.98, 1.0)
        bg_node.inputs["Strength"].default_value = 1.25

    # 3 Updated Wide Camera Angles
    views = [
        {
            "name": "View1_Wide_Overview",
            "pos": Vector((0, -1250, 560)),
            "rot": Euler((math.radians(65), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view1_overview.png"
        },
        {
            "name": "View2_Waterfall_Approach",
            "pos": Vector((0, -820, 65)),
            "rot": Euler((math.radians(82), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view2_waterfall_cliffs.png"
        },
        {
            "name": "View3_West_Wing_Flight",
            "pos": Vector((-380, -320, 180)),
            "rot": Euler((math.radians(58), 0, math.radians(-38))),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view3_tech_gaming.png"
        }
    ]

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720

    cam_data = bpy.data.cameras.new("Render_Camera")
    cam_data.lens = 28
    cam_data.clip_end = 5000.0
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
    print("=== Executing Phase 2: Massive 1400x1000 Wide World Blockout ===")
    cols = reset_scene()
    mats = create_blockout_materials()

    # 1. Massive Winged Continent (1400 x 1000)
    build_massive_organic_continent(cols, mats)
    print("1. Massive 1400x1000 continent mass generated.")

    # 2. Grand River & 5 Massive Waterfalls
    build_grand_river_and_waterfalls(cols, mats)
    print("2. Grand river network and 5 monumental waterfalls generated.")

    # 3. Spacious 16+ District Placements
    build_spacious_district_markers(cols, mats)
    print("3. Spacious district placement volumes generated.")

    # 4. Lighting & Wide Renders
    setup_wide_lighting_and_renders(cols)

    # 5. Save Native .blend
    blend_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_blockout.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved native Blender project: {blend_path}")

    # 6. Export Master GLB
    glb_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_blockout.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_materials='EXPORT',
        export_yup=True
    )
    print(f"Exported Phase 2 Blockout GLB: {glb_path}")
    print("=== Phase 2 Massive 1400x1000 Blockout Completed Successfully ===")

if __name__ == "__main__":
    main()
