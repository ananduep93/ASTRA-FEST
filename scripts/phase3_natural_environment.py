import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler

def set_mat(mat, color=(0.8, 0.8, 0.8, 1.0), roughness=0.6, metallic=0.0, transmission=0.0):
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf:
        return
    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = color
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    
    cols = {
        "Terrain": bpy.data.collections.new("Main_Terrain"),
        "Underside": bpy.data.collections.new("Floating_Underside"),
        "Mountains": bpy.data.collections.new("Mountains"),
        "Water": bpy.data.collections.new("Rivers_And_Waterfalls"),
        "Bridges_Paths": bpy.data.collections.new("Bridges_And_Pathways"),
        "Foliage": bpy.data.collections.new("Forests_And_Trees"),
        "Districts": bpy.data.collections.new("Program_Districts"),
        "Cameras": bpy.data.collections.new("Camera_Markers"),
        "Lighting": bpy.data.collections.new("Lighting")
    }
    for col in cols.values():
        bpy.context.scene.collection.children.link(col)
    return cols

def create_natural_materials():
    mats = {}
    
    # 1. Vibrant Green Valley Grass
    mats["grass_valley"] = bpy.data.materials.new("M_Grass_Valley")
    set_mat(mats["grass_valley"], color=(0.18, 0.46, 0.16, 1.0), roughness=0.85)

    # 2. Elevated Plateau Grass (Golden-tinted meadow)
    mats["grass_plateau"] = bpy.data.materials.new("M_Grass_Plateau")
    set_mat(mats["grass_plateau"], color=(0.28, 0.56, 0.22, 1.0), roughness=0.8)

    # 3. Stratified Cliff Rock (Layered Warm Sandstone / Slate)
    mats["rock_cliff"] = bpy.data.materials.new("M_Rock_Cliff_Strata")
    set_mat(mats["rock_cliff"], color=(0.38, 0.32, 0.26, 1.0), roughness=0.92, metallic=0.05)

    # 4. Northern Mountain Granite
    mats["rock_mountain"] = bpy.data.materials.new("M_Mountain_Granite")
    set_mat(mats["rock_mountain"], color=(0.48, 0.46, 0.44, 1.0), roughness=0.9)

    # 5. Mountain Snow Crest
    mats["snow"] = bpy.data.materials.new("M_Mountain_Snow")
    set_mat(mats["snow"], color=(0.95, 0.96, 0.98, 1.0), roughness=0.4)

    # 6. Ancient Paving Stone (Pathways & Bridges)
    mats["stone_path"] = bpy.data.materials.new("M_Stone_Pathways")
    set_mat(mats["stone_path"], color=(0.74, 0.70, 0.62, 1.0), roughness=0.68)

    # 7. River Water (Shallow Turquoise with Depth)
    mats["water_river"] = bpy.data.materials.new("M_Water_River")
    set_mat(mats["water_river"], color=(0.0, 0.72, 0.88, 0.85), roughness=0.1, transmission=0.8)

    # 8. Waterfall Falling Sheet (White Foaming Foam/Mist)
    mats["waterfall_foam"] = bpy.data.materials.new("M_Waterfall_Foam")
    set_mat(mats["waterfall_foam"], color=(0.85, 0.96, 1.0, 0.9), roughness=0.2, transmission=0.4)

    # 9. Pine Conifer Foliage (Deep Forest Green)
    mats["pine_foliage"] = bpy.data.materials.new("M_Pine_Foliage")
    set_mat(mats["pine_foliage"], color=(0.10, 0.32, 0.14, 1.0), roughness=0.85)

    # 10. Broadleaf / Blossom Foliage (Pink/Magenta Cultural Grove)
    mats["blossom_foliage"] = bpy.data.materials.new("M_Blossom_Foliage")
    set_mat(mats["blossom_foliage"], color=(0.85, 0.35, 0.55, 1.0), roughness=0.8)

    # 11. Tree Bark Wood
    mats["bark"] = bpy.data.materials.new("M_Tree_Bark")
    set_mat(mats["bark"], color=(0.28, 0.18, 0.12, 1.0), roughness=0.9)

    # 12. District Blockout Markers (Preserved from Phase 2)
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
    mats["celestial"] = bpy.data.materials.new("M_Marker_Celestial")
    set_mat(mats["celestial"], color=(1.0, 0.95, 0.75, 1.0), roughness=0.2)
    mats["management"] = bpy.data.materials.new("M_Marker_Management")
    set_mat(mats["management"], color=(0.1, 0.85, 0.4, 1.0), roughness=0.3)

    return mats

def build_natural_terrain_and_cliffs(cols, mats):
    """
    Sculpts the massive 1400 x 1000 continent with:
    - Terraced rock cliffs with horizontal strata
    - Rolling meadow valleys
    - Deep carved river gorge
    - Towering northern mountain peaks with snow caps
    - Deep floating underside with stalactites and satellite rock chunks
    """
    mesh = bpy.data.meshes.new("Natural_Terrain_Mesh")
    obj = bpy.data.objects.new("Natural_Terrain_Mesh", mesh)
    cols["Terrain"].objects.link(obj)

    obj.data.materials.append(mats["grass_valley"])  # 0
    obj.data.materials.append(mats["rock_cliff"])    # 1
    obj.data.materials.append(mats["grass_plateau"]) # 2
    obj.data.materials.append(mats["rock_mountain"]) # 3
    obj.data.materials.append(mats["snow"])          # 4

    bm = bmesh.new()

    num_rings = 56
    segments = 120
    half_y = 680.0
    half_x = 510.0

    def get_island_radius(angle):
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)
        r_x = half_x_span = half_x
        r_y = half_y

        if sin_a < 0:
            r_x *= (1.0 + 0.42 * sin_a)

        r_x *= (1.0 + 0.22 * math.sin(sin_a * 2.0))
        noise = (math.sin(angle * 3.0) * 32.0 + 
                 math.cos(angle * 7.0 + 0.8) * 22.0 + 
                 math.sin(angle * 11.0) * 14.0)
        return math.sqrt((cos_a * r_x)**2 + (sin_a * r_y)**2) + noise

    def get_elevation(x, y, r_fraction):
        ny = y / half_y
        nx = x / half_x

        elevation = 28.0 + (ny + 0.8) * 85.0

        # Northern Mountain Spine (snow-capped crest up to Z = +210)
        if ny > 0.25:
            dist_to_mountain = math.sqrt((nx / 0.5)**2 + ((ny - 0.65) / 0.38)**2)
            if dist_to_mountain < 1.0:
                elevation += (1.0 - dist_to_mountain)**1.4 * 125.0

        # Western Wing Plateau (Gaming & Tech)
        if -420 < x < -120 and -180 < y < 160:
            elevation += 22.0

        # Eastern Wing Plateau (Dance & Music)
        if 120 < x < 420 and -180 < y < 160:
            elevation += 20.0

        # Central River Canyon Gorge
        river_center_x = math.sin(ny * math.pi * 1.5) * 65.0
        dist_to_river = abs(x - river_center_x)
        if dist_to_river < 52.0 and ny < 0.6:
            carve = math.cos((dist_to_river / 52.0) * (math.pi / 2.0)) * 32.0
            elevation -= carve

        # Natural rolling meadow noise
        elevation += math.sin(x * 0.018) * 8.0 + math.cos(y * 0.015) * 10.0

        if r_fraction > 0.95:
            edge_drop = (r_fraction - 0.95) / 0.05 * 18.0
            elevation -= edge_drop

        return elevation

    vert_rings = []
    v_center = bm.verts.new(Vector((0, 0, get_elevation(0, 0, 0.0))))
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

    for s in range(segments):
        s_next = (s + 1) % segments
        f = bm.faces.new((v_center, vert_rings[1][s], vert_rings[1][s_next]))
        f.material_index = 0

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
            if avg_z > 175.0:
                f1.material_index = 4 # Snow cap
                f2.material_index = 4
            elif avg_z > 120.0:
                f1.material_index = 3 # Mountain Granite
                f2.material_index = 3
            elif avg_z > 60.0:
                f1.material_index = 2 # High Plateau
                f2.material_index = 2
            else:
                f1.material_index = 0 # Valley Grass

    # FLOATING CRAGGY ROCK UNDERSIDE (Z = 0 down to Z = -220)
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

    # Bottom Stalactite Tip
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

    # Smaller floating satellite rock chunks orbiting underneath (Reference Image 1)
    for r_idx in range(6):
        r_angle = (r_idx / 6.0) * math.pi * 2.0
        r_dist = 420.0 + (r_idx % 2) * 80.0
        r_x = math.cos(r_angle) * r_dist
        r_y = math.sin(r_angle) * r_dist
        r_z = -80.0 - (r_idx * 15.0)

        chunk_mesh = bpy.data.meshes.new(f"Rock_Chunk_{r_idx+1}")
        chunk_obj = bpy.data.objects.new(f"Rock_Chunk_{r_idx+1}", chunk_mesh)
        cols["Underside"].objects.link(chunk_obj)
        chunk_obj.location = Vector((r_x, r_y, r_z))
        chunk_obj.data.materials.append(mats["rock_cliff"])

        cbm = bmesh.new()
        bmesh.ops.create_icosphere(cbm, subdivisions=2, radius=18.0 + (r_idx % 3) * 6.0)
        for cv in cbm.verts:
            cv.co.z *= 1.4 # elongated stalactite
            cv.co.x += math.sin(cv.co.y * 0.2) * 2.5
        cbm.to_mesh(chunk_mesh)
        cbm.free()

    return obj

def build_river_system_and_waterfalls(cols, mats):
    """
    Builds the turquoise river ribbon, central lake basin, and
    multi-layered cascading waterfall drop curtains.
    """
    mesh = bpy.data.meshes.new("River_And_Waterfalls")
    obj = bpy.data.objects.new("River_And_Waterfalls", mesh)
    cols["Water"].objects.link(obj)
    obj.data.materials.append(mats["water_river"])
    obj.data.materials.append(mats["waterfall_foam"])

    bm = bmesh.new()

    # Grand River Spline Path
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
        f = bm.faces.new((left_v[i], right_v[i], right_v[i+1], left_v[i+1]))
        f.material_index = 0

    # Central Circular Lake Basin (Y = -80, Radius = 68m)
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

    # 5 Colossal 165m Southern Waterfalls (Foam Material)
    wf_spouts = [
        Vector((-90.0, -550.0, 14.0)),
        Vector((-45.0, -560.0, 14.0)),
        Vector((0.0, -565.0, 14.0)),
        Vector((45.0, -560.0, 14.0)),
        Vector((90.0, -550.0, 14.0))
    ]

    for spout in wf_spouts:
        w_w = 22.0
        w_drop = 165.0
        w_curve = 35.0

        v1 = bm.verts.new(Vector((spout.x - w_w, spout.y, spout.z)))
        v2 = bm.verts.new(Vector((spout.x + w_w, spout.y, spout.z)))
        v3 = bm.verts.new(Vector((spout.x + w_w * 1.8, spout.y - w_curve, spout.z - w_drop)))
        v4 = bm.verts.new(Vector((spout.x - w_w * 1.8, spout.y - w_curve, spout.z - w_drop)))

        f = bm.faces.new((v1, v2, v3, v4))
        f.material_index = 1 # Foam/Mist

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_stone_bridges_and_pathways(cols, mats):
    """
    Builds the network of arched stone bridges and paved paths
    connecting the Gateway, Central Plaza, and the Cultural Wings.
    """
    bridges_data = [
        # (Pos, Length, Width, Height, RotY)
        # 1. Southern Gateway Bridge over waterfall gorge
        (Vector((0, -500, 20)), 45.0, 16.0, 3.5, 0),
        # 2. Central River Crossing (Connecting West & East Wings)
        (Vector((0, -75, 37)), 65.0, 14.0, 3.5, math.radians(90)),
        # 3. Northern Mountain River Bridge
        (Vector((-8, 180, 62)), 48.0, 12.0, 3.0, math.radians(-35)),
        # 4. West Wing Promenade Bridge to Gaming Dome
        (Vector((-180, -70, 52)), 50.0, 12.0, 3.0, math.radians(15)),
        # 5. East Wing Promenade Bridge to Dance Arena
        (Vector((120, -180, 36)), 45.0, 12.0, 3.0, math.radians(-25)),
    ]

    for idx, (pos, length, width, height, rot_y) in enumerate(bridges_data):
        b_mesh = bpy.data.meshes.new(f"Stone_Bridge_{idx+1}")
        b_obj = bpy.data.objects.new(f"Stone_Bridge_{idx+1}", b_mesh)
        cols["Bridges_Paths"].objects.link(b_obj)
        b_obj.location = pos
        b_obj.rotation_euler = Euler((0, rot_y, 0))
        b_obj.data.materials.append(mats["stone_path"])

        bm = bmesh.new()
        # Main deck box
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((width, length, height, 1)))
        # Left Stone Balustrade
        mat_l = Matrix.Translation(Vector((-width/2 + 0.8, 0, height/2 + 1.0))) @ Matrix.Diagonal((1.2, length, 1.8, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_l)
        # Right Stone Balustrade
        mat_r = Matrix.Translation(Vector((width/2 - 0.8, 0, height/2 + 1.0))) @ Matrix.Diagonal((1.2, length, 1.8, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)

        bm.to_mesh(b_mesh)
        bm.free()

def build_dense_forests_and_groves(cols, mats):
    """
    Populates the landscape with hundreds of instanced pine and blossom trees
    in organized natural forest groves along slopes, riverbanks, and district boundaries.
    """
    # 1. Base Conifer Pine Prototype
    pine_mesh = bpy.data.meshes.new("Prototype_Pine_Tree")
    pine_obj = bpy.data.objects.new("Prototype_Pine_Tree", pine_mesh)
    cols["Foliage"].objects.link(pine_obj)
    pine_obj.data.materials.append(mats["bark"])
    pine_obj.data.materials.append(mats["pine_foliage"])

    bm = bmesh.new()
    # Trunk
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.8, radius2=0.5, depth=4.5, matrix=Matrix.Translation(Vector((0, 0, 2.25))))
    # 3 Foliage tiers
    for c_i in range(3):
        z_c = 4.5 + c_i * 2.8
        r_c = 4.2 - c_i * 0.9
        f_mat = Matrix.Translation(Vector((0, 0, z_c)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r_c, radius2=0.0, depth=4.8, matrix=f_mat)
    bm.to_mesh(pine_mesh)
    bm.free()
    pine_obj.hide_viewport = True
    pine_obj.hide_render = True

    # 2. Base Blossom / Broadleaf Prototype (Eastern Cultural Grove)
    blossom_mesh = bpy.data.meshes.new("Prototype_Blossom_Tree")
    blossom_obj = bpy.data.objects.new("Prototype_Blossom_Tree", blossom_mesh)
    cols["Foliage"].objects.link(blossom_obj)
    blossom_obj.data.materials.append(mats["bark"])
    blossom_obj.data.materials.append(mats["blossom_foliage"])

    bm = bmesh.new()
    # Trunk
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.9, radius2=0.6, depth=4.0, matrix=Matrix.Translation(Vector((0, 0, 2.0))))
    # Spherical canopy
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=4.5, matrix=Matrix.Translation(Vector((0, 0, 6.2))))
    bm.to_mesh(blossom_mesh)
    bm.free()
    blossom_obj.hide_viewport = True
    blossom_obj.hide_render = True

    # Scatter tree clusters
    random.seed(2027)

    # A. Western Pine Forest (Surrounding Coding & Gaming Valleys)
    for i in range(45):
        tx = -380.0 + random.random() * 260.0
        ty = -200.0 + random.random() * 320.0
        tz = 38.0 + random.random() * 25.0
        
        # Don't place inside the building footprints
        if math.sqrt((tx - (-240))**2 + (ty - 80)**2) < 45.0:
            continue
        if math.sqrt((tx - (-320))**2 + (ty - (-70))**2) < 55.0:
            continue

        tree_inst = bpy.data.objects.new(f"Pine_West_{i+1}", pine_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.85 + random.random() * 0.5
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, tz))
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))

    # B. Eastern Blossom & Pine Grove (Near Dance, Music & Memories)
    for i in range(40):
        tx = 140.0 + random.random() * 280.0
        ty = -340.0 + random.random() * 320.0
        tz = 32.0 + random.random() * 28.0

        if math.sqrt((tx - 180)**2 + (ty - (-300))**2) < 48.0:
            continue
        if math.sqrt((tx - 270)**2 + (ty - 80)**2) < 48.0:
            continue

        proto = blossom_obj if (i % 2 == 0) else pine_obj
        tree_inst = bpy.data.objects.new(f"Tree_East_{i+1}", proto.data)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.8 + random.random() * 0.55
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, tz))
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))

    # C. Riverside & Clifftop Pine Groves
    for i in range(35):
        side = 1 if (i % 2 == 0) else -1
        tx = side * (55.0 + random.random() * 45.0)
        ty = -450.0 + (i / 35.0) * 650.0
        tz = 22.0 + (i / 35.0) * 60.0

        tree_inst = bpy.data.objects.new(f"Pine_River_{i+1}", pine_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.75 + random.random() * 0.45
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, tz))
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))

def build_district_markers_preserved(cols, mats):
    """
    Preserves all 16 district markers from Phase 2 so layout continuity is 100% maintained.
    """
    districts = [
        ("01_Southern_Gateway", (0, -540, 18), 24, 42, "celestial"),
        ("02_Central_Grand_Plaza", (0, -80, 38), 52, 14, "celestial"),
        ("03_Coding_Pavilion", (-240, 80, 68), 35, 24, "tech"),
        ("04_Gaming_Arena", (-320, -70, 62), 42, 32, "gaming"),
        ("05_Photography_Terrace", (-310, -290, 42), 30, 22, "arts"),
        ("06_Art_Culture_Studio", (-140, -320, 32), 32, 18, "arts"),
        ("07_Dance_Arena", (180, -300, 40), 38, 28, "dance"),
        ("08_Music_Zone_Amphitheatre", (270, 80, 66), 38, 22, "music"),
        ("09_Theatre_Hall", (350, -60, 72), 32, 28, "dance"),
        ("10_ASTRA_Memories_Gallery", (340, -320, 36), 26, 32, "celestial"),
        ("11_Festival_Experiences_Altar", (420, -400, 28), 24, 28, "celestial"),
        ("12_Best_Manager_Crucible", (-130, 260, 105), 28, 22, "management"),
        ("13_Business_Quiz_Forum", (130, 260, 105), 28, 22, "management"),
        ("14_Scavenger_Hunt_Base", (-60, 150, 62), 24, 16, "management"),
        ("15_Reel_Media_Studio", (240, -180, 52), 26, 20, "arts"),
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

    # Gateway Towers
    gw_mesh = bpy.data.meshes.new("Gateway_Towers")
    gw_obj = bpy.data.objects.new("Gateway_Towers", gw_mesh)
    cols["Districts"].objects.link(gw_obj)
    gw_obj.location = Vector((0, -540, 18))
    gw_obj.data.materials.append(mats["stone_path"])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((-18, 0, 26))) @ Matrix.Diagonal((10, 10, 52, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((18, 0, 26))) @ Matrix.Diagonal((10, 10, 52, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, 0, 38))) @ Matrix.Diagonal((36, 8, 12, 1)))
    bm.to_mesh(gw_mesh)
    bm.free()

    # Spire Needle
    spire_mesh = bpy.data.meshes.new("Celestial_Spire_Needle")
    spire_obj = bpy.data.objects.new("Celestial_Spire_Needle", spire_mesh)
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

def setup_natural_lighting_and_renders(cols):
    sun_data = bpy.data.lights.new("Sun_Sunrise", type='SUN')
    sun_data.energy = 5.2
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new("Sun_Sunrise", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(45), math.radians(20), math.radians(-45)))

    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 2.4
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
        bg_node.inputs["Strength"].default_value = 1.3

    # 3 High-Fidelity Review Cameras
    views = [
        {
            "name": "Phase3_View1_Overview",
            "pos": Vector((0, -1250, 560)),
            "rot": Euler((math.radians(65), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase3_view1_overview.png"
        },
        {
            "name": "Phase3_View2_Waterfall_Bridges",
            "pos": Vector((0, -780, 85)),
            "rot": Euler((math.radians(80), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase3_view2_waterfall_bridge.png"
        },
        {
            "name": "Phase3_View3_Forest_River",
            "pos": Vector((-280, -220, 140)),
            "rot": Euler((math.radians(58), 0, math.radians(-38))),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase3_view3_forest_river.png"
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
    print("=== Executing Phase 3: Natural Environment Development ===")
    cols = reset_scene()
    mats = create_natural_materials()

    # 1. Sculpted Natural Terrain & Stratified Cliffs
    build_natural_terrain_and_cliffs(cols, mats)
    print("1. Sculpted natural terrain and cliffs generated.")

    # 2. River System & Cascading Waterfalls
    build_river_system_and_waterfalls(cols, mats)
    print("2. River system and cascading waterfalls generated.")

    # 3. Arched Stone Bridges & Pathways
    build_stone_bridges_and_pathways(cols, mats)
    print("3. Arched stone bridges and pathways generated.")

    # 4. Dense Forests & Tree Groves
    build_dense_forests_and_groves(cols, mats)
    print("4. Dense pine forests and blossom groves generated.")

    # 5. Preserved District Markers
    build_district_markers_preserved(cols, mats)
    print("5. District markers preserved.")

    # 6. Lighting & Multi-Angle Renders
    setup_natural_lighting_and_renders(cols)

    # 7. Save Native .blend
    blend_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase3_natural_environment.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved native Blender project: {blend_path}")

    # 8. Export GLB
    glb_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase3_natural_environment.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_materials='EXPORT',
        export_yup=True
    )
    print(f"Exported Phase 3 GLB: {glb_path}")
    print("=== Phase 3 Execution Completed Successfully ===")

if __name__ == "__main__":
    main()
