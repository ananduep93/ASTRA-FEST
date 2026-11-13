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
    # Clear collections
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    
    # Create structured collections as requested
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
    
    # Terrain & Geography
    mats["terrain"] = bpy.data.materials.new("M_Terrain_Blockout")
    set_mat(mats["terrain"], color=(0.22, 0.48, 0.20, 1.0), roughness=0.8) # Meadow green

    mats["plateau"] = bpy.data.materials.new("M_Plateau_Blockout")
    set_mat(mats["plateau"], color=(0.30, 0.58, 0.26, 1.0), roughness=0.75) # Elevated plateau

    mats["rock"] = bpy.data.materials.new("M_Rock_Underside")
    set_mat(mats["rock"], color=(0.36, 0.31, 0.26, 1.0), roughness=0.95) # Sedimentary cliff

    mats["mountain"] = bpy.data.materials.new("M_Mountain_Peak")
    set_mat(mats["mountain"], color=(0.50, 0.48, 0.46, 1.0), roughness=0.9) # Granite heights

    mats["water"] = bpy.data.materials.new("M_Water_Blockout")
    set_mat(mats["water"], color=(0.0, 0.65, 0.82, 0.8), roughness=0.15) # Turquoise river

    # District Color Coding
    mats["tech"] = bpy.data.materials.new("M_District_Tech")
    set_mat(mats["tech"], color=(0.0, 0.85, 1.0, 1.0), roughness=0.3) # Cyan

    mats["gaming"] = bpy.data.materials.new("M_District_Gaming")
    set_mat(mats["gaming"], color=(0.25, 0.35, 1.0, 1.0), roughness=0.3) # Royal Blue

    mats["dance"] = bpy.data.materials.new("M_District_Dance")
    set_mat(mats["dance"], color=(0.85, 0.15, 0.85, 1.0), roughness=0.3) # Purple/Magenta

    mats["music"] = bpy.data.materials.new("M_District_Music")
    set_mat(mats["music"], color=(1.0, 0.45, 0.05, 1.0), roughness=0.3) # Warm Orange

    mats["arts"] = bpy.data.materials.new("M_District_Arts")
    set_mat(mats["arts"], color=(0.95, 0.75, 0.10, 1.0), roughness=0.3) # Amber Yellow

    mats["management"] = bpy.data.materials.new("M_District_Management")
    set_mat(mats["management"], color=(0.10, 0.80, 0.40, 1.0), roughness=0.3) # Emerald

    mats["celestial"] = bpy.data.materials.new("M_District_Celestial")
    set_mat(mats["celestial"], color=(1.0, 0.95, 0.70, 1.0), roughness=0.2) # Golden White

    return mats

def build_continent_mass(cols, mats):
    """
    Builds the ~900 x 600 continent blockout surface with elevation tiers:
    - South Entrance: Z = +15
    - Central Plaza: Z = +28
    - West/East Wings: Z = +35 to +55
    - North Ridge: Z = +70 to +140
    - Craggy Underside: Z = 0 down to -180
    """
    mesh = bpy.data.meshes.new("Continent_Terrain_Mesh")
    obj = bpy.data.objects.new("Continent_Terrain_Mesh", mesh)
    cols["Terrain"].objects.link(obj)

    obj.data.materials.append(mats["terrain"])
    obj.data.materials.append(mats["rock"])
    obj.data.materials.append(mats["plateau"])

    bm = bmesh.new()

    # Grid specifications: 900 units long (Y from -450 to +450), 600 units wide (X from -300 to +300)
    grid_res_x = 48
    grid_res_y = 64
    x_span = 620.0
    y_span = 920.0

    def get_elevation_and_mask(x, y):
        # Normalized coordinates (-1 to +1)
        nx = x / 300.0
        ny = y / 450.0

        # Continental silhouette: Organic crescent / winged falcon shape
        # Wider at the wings (ny = -0.2 to +0.3), tapered at south gateway (ny = -0.85)
        allowed_half_width = 280.0 * (1.0 - 0.3 * (ny - 0.1)**2)
        if ny < -0.6:
            # Taper toward south entrance
            allowed_half_width *= (1.0 + (ny + 0.6) * 1.5)
            allowed_half_width = max(allowed_half_width, 45.0) # Gateway bridgehead width

        dist_from_center_x = abs(x)
        is_outside = dist_from_center_x > allowed_half_width

        # Base elevation: Rises steadily from South (Y = -400, Z ~ +15) to North (Y = +300, Z ~ +90)
        base_z = 20.0 + (ny + 0.8) * 45.0

        # Northern Mountain Peak elevation
        if ny > 0.3:
            dist_to_peak = math.sqrt((x / 140.0)**2 + ((y - 260.0) / 120.0)**2)
            if dist_to_peak < 1.0:
                base_z += (1.0 - dist_to_peak)**1.8 * 85.0 # Peaks up to Z = +140

        # Western Wing Plateau (Coding & Gaming)
        if -260 < x < -80 and -120 < y < 100:
            base_z += 16.0 # Elevated terrace

        # Eastern Wing Plateau (Dance & Music)
        if 80 < x < 260 and -120 < y < 100:
            base_z += 14.0 # Elevated terrace

        # Carve central river canyon through center (X ~ 0)
        # S-curve river route
        river_center_x = math.sin(ny * math.pi * 1.5) * 45.0
        dist_to_river = abs(x - river_center_x)
        if dist_to_river < 32.0 and ny < 0.6:
            carve = math.cos((dist_to_river / 32.0) * (math.pi / 2.0)) * 18.0
            base_z -= carve

        # Natural rolling terrain variation
        noise = math.sin(x * 0.025) * 6.0 + math.cos(y * 0.02) * 8.0
        base_z += noise

        return base_z, is_outside

    # Generate top terrain surface vertices
    grid_verts = []
    for iy in range(grid_res_y + 1):
        row = []
        y = -460.0 + (iy / grid_res_y) * y_span
        for ix in range(grid_res_x + 1):
            x = -310.0 + (ix / grid_res_x) * x_span
            z, is_outside = get_elevation_and_mask(x, y)
            
            # If outside silhouette, flag for edge dropping
            v = bm.verts.new(Vector((x, y, z)))
            v.tag = 1 if is_outside else 0
            row.append(v)
        grid_verts.append(row)

    # Build top faces
    top_faces = []
    for iy in range(grid_res_y):
        for ix in range(grid_res_x):
            v1 = grid_verts[iy][ix]
            v2 = grid_verts[iy][ix+1]
            v3 = grid_verts[iy+1][ix+1]
            v4 = grid_verts[iy+1][ix]

            # Only create face if at least 2 vertices are inside the continent
            inside_count = (1 - v1.tag) + (1 - v2.tag) + (1 - v3.tag) + (1 - v4.tag)
            if inside_count >= 2:
                f1 = bm.faces.new((v1, v2, v3))
                f2 = bm.faces.new((v1, v3, v4))
                # Material selection
                if v1.co.z > 65.0:
                    f1.material_index = 2 # High plateau
                    f2.material_index = 2
                else:
                    f1.material_index = 0 # Main meadow
                top_faces.extend([f1, f2])

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # B. FLOATING CRAGGY UNDERSIDE (Descending down to Z = -180)
    # Find boundary edges of top surface
    boundary_edges = [e for e in bm.edges if len(e.link_faces) == 1]
    
    # Build layered rock underside tapering down into central stalactite keel
    boundary_verts = list({v for e in boundary_edges for v in e.verts})
    
    # Create 3 descending craggy cliff rings
    underside_layers = [
        (-40.0, 0.82),
        (-95.0, 0.55),
        (-150.0, 0.28)
    ]
    
    prev_boundary_verts = boundary_verts
    for z_depth, scale_factor in underside_layers:
        next_ring_verts = []
        vert_map = {}
        for bv in prev_boundary_verts:
            angle = math.atan2(bv.co.y, bv.co.x)
            noise_crag = math.sin(angle * 7.0) * 15.0 + math.cos(angle * 11.0) * 10.0
            nx = bv.co.x * scale_factor + math.cos(angle) * noise_crag
            ny = bv.co.y * scale_factor + math.sin(angle) * noise_crag
            nz = z_depth + math.sin(bv.co.x * 0.05) * 8.0
            
            nv = bm.verts.new(Vector((nx, ny, nz)))
            vert_map[bv] = nv
            next_ring_verts.append(nv)

        # Bridge boundary edges to this layer
        for e in boundary_edges:
            v_a = e.verts[0]
            v_b = e.verts[1]
            if v_a in vert_map and v_b in vert_map:
                v_na = vert_map[v_a]
                v_nb = vert_map[v_b]
                try:
                    f1 = bm.faces.new((v_a, v_b, v_nb))
                    f2 = bm.faces.new((v_a, v_nb, v_na))
                    f1.material_index = 1 # Rock
                    f2.material_index = 1
                except ValueError:
                    pass

        prev_boundary_verts = next_ring_verts

    # Final Keel Rock Apex (Bottom root tip at Z = -180)
    v_bottom_tip = bm.verts.new(Vector((0.0, 20.0, -180.0)))
    for i in range(len(prev_boundary_verts)):
        i_next = (i + 1) % len(prev_boundary_verts)
        try:
            f = bm.faces.new((prev_boundary_verts[i], v_bottom_tip, prev_boundary_verts[i_next]))
            f.material_index = 1
        except ValueError:
            pass

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_water_routes_and_waterfalls(cols, mats):
    """
    Central River Canyon, Lake Plaza, and 3 sheer 120m southern waterfalls.
    """
    mesh = bpy.data.meshes.new("Water_Network_Mesh")
    obj = bpy.data.objects.new("Water_Network_Mesh", mesh)
    cols["Water"].objects.link(obj)
    obj.data.materials.append(mats["water"])

    bm = bmesh.new()

    # River Spline from Northern Mountain Springs to Southern Cliff
    river_points = [
        Vector((0, 240, 72)),
        Vector((-25, 150, 48)),
        Vector((15, 60, 36)),
        Vector((0, -60, 24)),     # Passes Central Plaza Lake
        Vector((-15, -180, 18)),
        Vector((0, -320, 14)),    # Approaches Southern Gateway
        Vector((0, -390, 10))     # Waterfall Lip (Southern cliff edge)
    ]

    # Create river ribbon mesh (28m wide)
    width = 16.0
    ribbon_l = []
    ribbon_r = []
    for pt in river_points:
        vl = bm.verts.new(Vector((pt.x - width, pt.y, pt.z)))
        vr = bm.verts.new(Vector((pt.x + width, pt.y, pt.z)))
        ribbon_l.append(vl)
        ribbon_r.append(vr)

    for i in range(len(river_points) - 1):
        bm.faces.new((ribbon_l[i], ribbon_r[i], ribbon_r[i+1], ribbon_l[i+1]))

    # Central Plaza Circular Lake Basin (at Y = -60, Radius 45m)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=24,
        radius1=42.0,
        radius2=42.0,
        depth=1.5,
        matrix=Matrix.Translation(Vector((0, -60, 24.2)))
    )

    # 3 Monumental Waterfall Drop Sheets plunging off Southern Cliff (from Z=+10 down to Z=-120)
    waterfall_spouts = [
        Vector((-45.0, -385.0, 10.0)),
        Vector((0.0, -395.0, 10.0)),
        Vector((45.0, -385.0, 10.0))
    ]

    for spout in waterfall_spouts:
        w_width = 14.0
        w_drop = 135.0
        w_curve = 22.0

        v1 = bm.verts.new(Vector((spout.x - w_width, spout.y, spout.z)))
        v2 = bm.verts.new(Vector((spout.x + w_width, spout.y, spout.z)))
        v3 = bm.verts.new(Vector((spout.x + w_width * 1.6, spout.y - w_curve, spout.z - w_drop)))
        v4 = bm.verts.new(Vector((spout.x - w_width * 1.6, spout.y - w_curve, spout.z - w_drop)))

        bm.faces.new((v1, v2, v3, v4))

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_district_markers(cols, mats):
    """
    Creates clear, colored 3D blockout bounding volumes for all 16+ program destinations
    matching the approved Phase 1 layout.
    """
    districts_config = [
        # Name, Pos(X,Y,Z), Radius, Height, MaterialKey
        ("01_Southern_Gateway", (0, -380, 16), 18, 28, "celestial"),
        ("02_Central_Plaza", (0, -60, 25), 32, 10, "celestial"),
        ("03_Coding_Pavilion", (-160, 40, 52), 24, 18, "tech"),
        ("04_Gaming_Arena", (-220, -60, 48), 28, 22, "gaming"),
        ("05_Photography_Terrace", (-210, -200, 32), 20, 16, "arts"),
        ("06_Art_Culture_Studio", (-90, -220, 24), 22, 14, "arts"),
        ("07_Dance_Arena", (120, -210, 30), 26, 20, "dance"),
        ("08_Music_Zone", (180, 50, 50), 26, 16, "music"),
        ("09_Theatre_Hall", (240, -40, 54), 22, 20, "dance"),
        ("10_ASTRA_Memories", (230, -220, 26), 18, 24, "celestial"),
        ("11_Festival_Experiences", (290, -280, 20), 16, 20, "celestial"),
        ("12_Best_Manager_Crucible", (-90, 180, 75), 20, 16, "management"),
        ("13_Business_Quiz_Forum", (90, 180, 75), 20, 16, "management"),
        ("14_Scavenger_Hunt_Camp", (-40, 100, 45), 18, 12, "management"),
        ("15_Reel_Media_Studio", (160, -130, 38), 18, 14, "arts"),
        ("16_Celestial_Main_Stage", (0, 260, 120), 30, 45, "celestial"),
    ]

    for name, pos, radius, height, mat_key in districts_config:
        mesh = bpy.data.meshes.new(f"Blockout_{name}")
        obj = bpy.data.objects.new(f"Blockout_{name}", mesh)
        cols["Districts"].objects.link(obj)
        obj.data.materials.append(mats[mat_key])

        bm = bmesh.new()
        # Create blockout cylinder volume
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=16,
            radius1=radius,
            radius2=radius * 0.85,
            depth=height,
            matrix=Matrix.Translation(Vector((0, 0, height / 2.0)))
        )
        bm.to_mesh(mesh)
        bm.free()

        obj.location = Vector(pos)

def setup_cameras_and_render_views(cols):
    """
    Renders 3 distinct cinematic viewpoints demonstrating the massive 900x600 scale:
    View 1: High-altitude world overview (Stage 1)
    View 2: Southern waterfall approach & gateway verticality (Stage 2 & 3)
    View 3: Mid-altitude district tour (Stage 4 & 5)
    """
    # 1. Sun & Sky
    sun_data = bpy.data.lights.new("Sun_Sunrise", type='SUN')
    sun_data.energy = 4.5
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new("Sun_Sunrise", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(45), math.radians(20), math.radians(-45)))

    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 1.8
    fill_data.color = (0.65, 0.85, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    cols["Lighting"].objects.link(fill_obj)
    fill_obj.rotation_euler = Euler((math.radians(110), 0, math.radians(45)))

    # Camera Views Configuration
    views = [
        {
            "name": "Stage1_Overview",
            "pos": Vector((0, -820, 360)),
            "rot": Euler((math.radians(65), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view1_overview.png"
        },
        {
            "name": "Stage2_Waterfall_Cliffs",
            "pos": Vector((0, -580, 75)),
            "rot": Euler((math.radians(78), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view2_waterfall_cliffs.png"
        },
        {
            "name": "Stage4_West_Tech_District",
            "pos": Vector((-260, -180, 120)),
            "rot": Euler((math.radians(60), 0, math.radians(-35))),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase2_view3_tech_gaming.png"
        }
    ]

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720

    cam_data = bpy.data.cameras.new("Render_Camera")
    cam_data.lens = 32
    cam_obj = bpy.data.objects.new("Render_Camera", cam_data)
    cols["Cameras"].objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    for v in views:
        cam_obj.location = v["pos"]
        cam_obj.rotation_euler = v["rot"]
        bpy.context.scene.render.filepath = v["path"]
        try:
            bpy.ops.render.render(write_still=True)
            print(f"Rendered view: {v['path']}")
        except Exception as e:
            print(f"Error rendering {v['name']}: {e}")

def main():
    print("=== Executing Phase 2: Large-Scale Terrain Blockout (900x600) ===")
    cols = reset_scene()
    mats = create_blockout_materials()

    # 1. Continent Base & Underside
    build_continent_mass(cols, mats)
    print("1. Continent mass and underside generated.")

    # 2. Water Network & Waterfalls
    build_water_routes_and_waterfalls(cols, mats)
    print("2. Water network and southern waterfalls generated.")

    # 3. 16+ District Bounding Markers
    build_district_markers(cols, mats)
    print("3. District markers generated.")

    # 4. Cameras & Previews
    setup_cameras_and_render_views(cols)

    # 5. Save Native Blender File (.blend)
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
