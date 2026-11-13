import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

def set_mat(mat, color=(0.8, 0.8, 0.8, 1.0), roughness=0.6, metallic=0.0, emission=None, emission_strength=1.0, transmission=0.0):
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
    if emission:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    
    cols = {
        "Terrain": bpy.data.collections.new("Main_Terrain"),
        "Underside": bpy.data.collections.new("Floating_Underside"),
        "Water": bpy.data.collections.new("Rivers_And_Waterfalls"),
        "Bridges_Paths": bpy.data.collections.new("Bridges_And_Pathways"),
        "Foliage": bpy.data.collections.new("Forests_And_Trees"),
        "Main_Architecture": bpy.data.collections.new("Main_Architecture"),
        "Districts": bpy.data.collections.new("Program_Districts"),
        "Cameras": bpy.data.collections.new("Camera_Markers"),
        "Lighting": bpy.data.collections.new("Lighting")
    }
    for col in cols.values():
        bpy.context.scene.collection.children.link(col)
    return cols

def create_materials():
    mats = {}
    
    # Terrain & Nature
    mats["grass_valley"] = bpy.data.materials.new("M_Grass_Valley")
    set_mat(mats["grass_valley"], color=(0.18, 0.48, 0.16, 1.0), roughness=0.85)

    mats["grass_plateau"] = bpy.data.materials.new("M_Grass_Plateau")
    set_mat(mats["grass_plateau"], color=(0.28, 0.58, 0.22, 1.0), roughness=0.8)

    mats["rock_cliff"] = bpy.data.materials.new("M_Rock_Cliff")
    set_mat(mats["rock_cliff"], color=(0.38, 0.32, 0.26, 1.0), roughness=0.92, metallic=0.05)

    mats["rock_mountain"] = bpy.data.materials.new("M_Mountain_Granite")
    set_mat(mats["rock_mountain"], color=(0.48, 0.46, 0.44, 1.0), roughness=0.9)

    mats["snow"] = bpy.data.materials.new("M_Mountain_Snow")
    set_mat(mats["snow"], color=(0.95, 0.96, 0.98, 1.0), roughness=0.4)

    mats["water_river"] = bpy.data.materials.new("M_Water_River")
    set_mat(mats["water_river"], color=(0.0, 0.72, 0.88, 0.85), roughness=0.1, transmission=0.8)

    mats["waterfall_foam"] = bpy.data.materials.new("M_Waterfall_Foam")
    set_mat(mats["waterfall_foam"], color=(0.85, 0.96, 1.0, 0.9), roughness=0.2, transmission=0.4)

    mats["pine_foliage"] = bpy.data.materials.new("M_Pine_Foliage")
    set_mat(mats["pine_foliage"], color=(0.10, 0.32, 0.14, 1.0), roughness=0.85)

    mats["blossom_foliage"] = bpy.data.materials.new("M_Blossom_Foliage")
    set_mat(mats["blossom_foliage"], color=(0.88, 0.38, 0.58, 1.0), roughness=0.8)

    mats["bark"] = bpy.data.materials.new("M_Tree_Bark")
    set_mat(mats["bark"], color=(0.28, 0.18, 0.12, 1.0), roughness=0.9)

    # Architectural Materials (Refined Fantasy Classical)
    mats["stone_carved"] = bpy.data.materials.new("M_Stone_Carved_White")
    set_mat(mats["stone_carved"], color=(0.85, 0.83, 0.78, 1.0), roughness=0.55, metallic=0.05)

    mats["stone_paving"] = bpy.data.materials.new("M_Stone_Paving_Sunburst")
    set_mat(mats["stone_paving"], color=(0.72, 0.68, 0.60, 1.0), roughness=0.65)

    mats["roof_slate"] = bpy.data.materials.new("M_Roof_Slate_Blue")
    set_mat(mats["roof_slate"], color=(0.18, 0.24, 0.36, 1.0), roughness=0.4, metallic=0.2)

    mats["gold_ceremonial"] = bpy.data.materials.new("M_Gold_Ceremonial")
    set_mat(mats["gold_ceremonial"], color=(0.96, 0.80, 0.26, 1.0), roughness=0.25, metallic=0.85)

    mats["crystal_glow"] = bpy.data.materials.new("M_Celestial_Crystal_Blue")
    set_mat(mats["crystal_glow"], color=(0.0, 0.88, 1.0, 1.0), roughness=0.15,
            emission=(0.0, 0.88, 1.0, 1.0), emission_strength=5.0)

    mats["halo_gold"] = bpy.data.materials.new("M_Celestial_Halo_Gold")
    set_mat(mats["halo_gold"], color=(1.0, 0.90, 0.40, 1.0), roughness=0.2,
            emission=(1.0, 0.90, 0.40, 1.0), emission_strength=4.5)

    # District Markers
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

def build_natural_terrain(cols, mats):
    """
    Builds the massive 1400x1000 continent with dedicated architectural plateaus:
    - Central Grand Plaza Terrace at (0, -80) [Z = 68m]
    - Southern Gateway Threshold at (0, -540) [Z = 22m]
    - Mountain Citadel Crest at (0, 380) [Z = 215m]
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

    num_rings = 58
    segments = 120
    half_y = 680.0
    half_x = 510.0

    def get_island_radius(angle):
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)
        r_x = half_x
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

        # Northern Mountain Chain
        if ny > 0.25:
            dist_to_mountain = math.sqrt((nx / 0.5)**2 + ((ny - 0.65) / 0.38)**2)
            if dist_to_mountain < 1.0:
                elevation += (1.0 - dist_to_mountain)**1.4 * 125.0

        # Lateral High Plateaus (East & West)
        if -420 < x < -120 and -180 < y < 160:
            elevation += 22.0
        if 120 < x < 420 and -180 < y < 160:
            elevation += 20.0

        # Central River Canyon carving
        river_center_x = math.sin(ny * math.pi * 1.5) * 65.0
        dist_to_river = abs(x - river_center_x)
        if dist_to_river < 52.0 and ny < 0.6:
            # Don't carve through the Central Plaza plateau
            dist_to_plaza = math.sqrt(x**2 + (y - (-80.0))**2)
            if dist_to_plaza > 65.0:
                carve = math.cos((dist_to_river / 52.0) * (math.pi / 2.0)) * 28.0
                elevation -= carve

        # Natural rolling noise
        elevation += math.sin(x * 0.018) * 8.0 + math.cos(y * 0.015) * 10.0

        # Architectural Terrace Plateau 1: Central Grand Plaza
        dist_plaza = math.sqrt(x**2 + (y - (-80.0))**2)
        if dist_plaza < 72.0:
            target_plaza_z = 68.0
            blend = min(1.0, max(0.0, (dist_plaza - 54.0) / 18.0))
            elevation = target_plaza_z * (1.0 - blend) + elevation * blend

        # Architectural Terrace Plateau 2: Southern Gateway
        dist_gate = math.sqrt(x**2 + (y - (-540.0))**2)
        if dist_gate < 52.0:
            target_gate_z = 22.0
            blend = min(1.0, max(0.0, (dist_gate - 34.0) / 18.0))
            elevation = target_gate_z * (1.0 - blend) + elevation * blend

        # Architectural Terrace Plateau 3: Mountain Citadel Crest
        dist_citadel = math.sqrt(x**2 + (y - 380.0)**2)
        if dist_citadel < 65.0:
            target_citadel_z = 215.0
            blend = min(1.0, max(0.0, (dist_citadel - 44.0) / 21.0))
            elevation = target_citadel_z * (1.0 - blend) + elevation * blend

        # Outer continental perimeter drop to sheer cliffs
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
                f1.material_index = 4
                f2.material_index = 4
            elif avg_z > 120.0:
                f1.material_index = 3
                f2.material_index = 3
            elif avg_z > 60.0:
                f1.material_index = 2
                f2.material_index = 2
            else:
                f1.material_index = 0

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
            f1.material_index = 1
            f2.material_index = 1
        prev_ring = current_layer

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

    # Floating Satellite Rocks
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
            cv.co.z *= 1.4
            cv.co.x += math.sin(cv.co.y * 0.2) * 2.5
        cbm.to_mesh(chunk_mesh)
        cbm.free()

    # Build BVHTree on the terrain upper surface for physically accurate grounding
    bm_bvh = bmesh.new()
    bm_bvh.from_mesh(mesh)
    bvh = BVHTree.FromBMesh(bm_bvh)
    bm_bvh.free()

    return obj, bvh

def get_ground_z(bvh, x, y, default_z=0.0):
    """
    Raycasts downward from +1000m to find the exact top surface of the terrain mesh.
    """
    loc, norm, idx, dist = bvh.ray_cast(Vector((x, y, 1000.0)), Vector((0, 0, -1.0)))
    if loc is not None:
        return loc.z
    return default_z

def build_river_system_and_waterfalls(cols, mats, bvh):
    """
    Builds river water surface and cascading edge waterfalls grounded to the terrain.
    """
    mesh = bpy.data.meshes.new("River_And_Waterfalls")
    obj = bpy.data.objects.new("River_And_Waterfalls", mesh)
    cols["Water"].objects.link(obj)
    obj.data.materials.append(mats["water_river"])
    obj.data.materials.append(mats["waterfall_foam"])

    bm = bmesh.new()

    river_waypoints_2d = [
        (0.0, 310.0),
        (-30.0, 210.0),
        (25.0, 110.0),
        (35.0, 0.0),
        (30.0, -80.0),
        (18.0, -170.0),
        (-22.0, -270.0),
        (0.0, -420.0),
        (0.0, -545.0)
    ]

    width = 24.0
    left_v = []
    right_v = []
    for rx, ry in river_waypoints_2d:
        gz = get_ground_z(bvh, rx, ry, default_z=20.0)
        # Position water 0.6m above the carved terrain channel
        left_v.append(bm.verts.new(Vector((rx - width, ry, gz + 0.6))))
        right_v.append(bm.verts.new(Vector((rx + width, ry, gz + 0.6))))

    for i in range(len(river_waypoints_2d) - 1):
        f = bm.faces.new((left_v[i], right_v[i], right_v[i+1], left_v[i+1]))
        f.material_index = 0

    # 5 Sheer Cliff Waterfalls at Southern Rim
    wf_x_offsets = [-90.0, -45.0, 0.0, 45.0, 90.0]
    for wx in wf_x_offsets:
        wy = -555.0 - abs(wx) * 0.1
        w_top_z = get_ground_z(bvh, wx, wy, default_z=18.0)
        w_w = 20.0
        w_drop = 165.0
        w_curve = 35.0

        v1 = bm.verts.new(Vector((wx - w_w, wy, w_top_z + 0.2)))
        v2 = bm.verts.new(Vector((wx + w_w, wy, w_top_z + 0.2)))
        v3 = bm.verts.new(Vector((wx + w_w * 1.8, wy - w_curve, w_top_z - w_drop)))
        v4 = bm.verts.new(Vector((wx - w_w * 1.8, wy - w_curve, w_top_z - w_drop)))

        f = bm.faces.new((v1, v2, v3, v4))
        f.material_index = 1

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_stone_bridges_and_pathways(cols, mats, bvh):
    """
    Arched stone bridges spanning river channels, anchored firmly on both riverbanks.
    """
    bridges_data = [
        # (center_x, center_y, length, width, height, rot_deg)
        (0.0, -495.0, 52.0, 16.0, 3.8, 0.0),    # Southern Gateway Approach Bridge
        (-55.0, -80.0, 42.0, 14.0, 3.5, 90.0),  # West Plaza Flank Bridge
        (55.0, -80.0, 42.0, 14.0, 3.5, 90.0),   # East Plaza Flank Bridge
        (0.0, 160.0, 48.0, 12.0, 3.2, -25.0),   # Northern Valley Crossing Bridge
        (22.0, -220.0, 46.0, 13.0, 3.4, 30.0),  # Central Meander Bridge
    ]

    for idx, (bx, by, length, width, height, rot_deg) in enumerate(bridges_data):
        b_mesh = bpy.data.meshes.new(f"Stone_Bridge_{idx+1}")
        b_obj = bpy.data.objects.new(f"Stone_Bridge_{idx+1}", b_mesh)
        cols["Bridges_Paths"].objects.link(b_obj)

        gz = get_ground_z(bvh, bx, by, default_z=30.0)
        # Bridge deck placed flush with banks
        b_obj.location = Vector((bx, by, gz + 1.2))
        b_obj.rotation_euler = Euler((0, 0, math.radians(rot_deg)))
        b_obj.data.materials.append(mats["stone_paving"])

        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((width, length, height, 1)))
        # Parapets (Left & Right railings)
        mat_l = Matrix.Translation(Vector((-width/2 + 0.8, 0, height/2 + 1.0))) @ Matrix.Diagonal((1.2, length, 1.8, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_l)
        mat_r = Matrix.Translation(Vector((width/2 - 0.8, 0, height/2 + 1.0))) @ Matrix.Diagonal((1.2, length, 1.8, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)
        bm.to_mesh(b_mesh)
        bm.free()

def build_dense_forests(cols, mats, bvh):
    """
    Forests and tree groves placed strictly ON TOP of the terrain surface using BVHTree.
    """
    pine_mesh = bpy.data.meshes.new("Prototype_Pine_Tree")
    pine_obj = bpy.data.objects.new("Prototype_Pine_Tree", pine_mesh)
    cols["Foliage"].objects.link(pine_obj)
    pine_obj.data.materials.append(mats["bark"])
    pine_obj.data.materials.append(mats["pine_foliage"])

    bm = bmesh.new()
    # Trunk
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.8, radius2=0.5, depth=4.5, matrix=Matrix.Translation(Vector((0, 0, 2.25))))
    # Tiered Foliage Cones
    for c_i in range(3):
        z_c = 4.5 + c_i * 2.8
        r_c = 4.2 - c_i * 0.9
        f_mat = Matrix.Translation(Vector((0, 0, z_c)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r_c, radius2=0.0, depth=4.8, matrix=f_mat)
    
    for f in bm.faces:
        center = f.calc_center_median()
        f.material_index = 0 if center.z < 3.5 else 1
    bm.to_mesh(pine_mesh)
    bm.free()
    pine_obj.hide_viewport = True
    pine_obj.hide_render = True

    blossom_mesh = bpy.data.meshes.new("Prototype_Blossom_Tree")
    blossom_obj = bpy.data.objects.new("Prototype_Blossom_Tree", blossom_mesh)
    cols["Foliage"].objects.link(blossom_obj)
    blossom_obj.data.materials.append(mats["bark"])
    blossom_obj.data.materials.append(mats["blossom_foliage"])

    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.9, radius2=0.6, depth=4.0, matrix=Matrix.Translation(Vector((0, 0, 2.0))))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=4.5, matrix=Matrix.Translation(Vector((0, 0, 6.2))))
    for f in bm.faces:
        center = f.calc_center_median()
        f.material_index = 0 if center.z < 3.2 else 1
    bm.to_mesh(blossom_mesh)
    bm.free()
    blossom_obj.hide_viewport = True
    blossom_obj.hide_render = True

    random.seed(2027)

    # 1. West Pine Forest
    placed_west = 0
    attempts = 0
    while placed_west < 45 and attempts < 150:
        attempts += 1
        tx = -400.0 + random.random() * 260.0
        ty = -220.0 + random.random() * 340.0
        # Exclude Central Plaza, Gateway, and Citadel
        if math.sqrt(tx**2 + (ty - (-80))**2) < 78.0:
            continue
        if math.sqrt((tx - (-240))**2 + (ty - 80)**2) < 42.0:
            continue
        if math.sqrt((tx - (-320))**2 + (ty - (-70))**2) < 48.0:
            continue
        gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
        if gz < 25.0: # Exclude void or steep perimeter cliffs
            continue

        tree_inst = bpy.data.objects.new(f"Pine_West_{placed_west+1}", pine_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.85 + random.random() * 0.5
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, gz)) # Sits directly ON ground!
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        placed_west += 1

    # 2. East Blossom Grove
    placed_east = 0
    attempts = 0
    while placed_east < 40 and attempts < 150:
        attempts += 1
        tx = 130.0 + random.random() * 280.0
        ty = -340.0 + random.random() * 320.0
        if math.sqrt(tx**2 + (ty - (-80))**2) < 78.0:
            continue
        if math.sqrt((tx - 180)**2 + (ty - (-300))**2) < 45.0:
            continue
        if math.sqrt((tx - 270)**2 + (ty - 80)**2) < 45.0:
            continue
        gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
        if gz < 25.0:
            continue

        proto = blossom_obj if (placed_east % 2 == 0) else pine_obj
        tree_inst = bpy.data.objects.new(f"Tree_East_{placed_east+1}", proto.data)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.8 + random.random() * 0.55
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, gz)) # Sits directly ON ground!
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        placed_east += 1

    # 3. Riverside Lines
    placed_river = 0
    for i in range(35):
        side = 1 if (i % 2 == 0) else -1
        tx = side * (52.0 + random.random() * 40.0)
        ty = -450.0 + (i / 35.0) * 650.0
        if math.sqrt(tx**2 + (ty - (-80))**2) < 78.0:
            continue
        gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
        if gz < 15.0:
            continue

        tree_inst = bpy.data.objects.new(f"Pine_River_{placed_river+1}", pine_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.75 + random.random() * 0.45
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, gz)) # Sits directly ON ground!
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        placed_river += 1

# =============================================================================
# PHASE 4: DETAILED MAIN ARCHITECTURE & CENTRAL PLAZA (Grounded)
# =============================================================================

def build_main_entrance_gateway(cols, mats, bvh):
    """
    The Grand Ceremonial Portal ('START YOUR JOURNEY'):
    - Twin soaring Gothic/Romanesque stone sentinel towers (Height 65m)
    - Grand entrance archway portal with glowing blue celestial rune crystal
    - Wide stone promenade stairway connecting down to the southern waterfall bridge
    """
    pos_x, pos_y = 0.0, -540.0
    ground_z = get_ground_z(bvh, pos_x, pos_y, default_z=22.0)

    gw_group = bpy.data.objects.new("Arch_Main_Entrance_Gateway", None)
    cols["Main_Architecture"].objects.link(gw_group)
    gw_group.location = Vector((pos_x, pos_y, ground_z))

    mesh = bpy.data.meshes.new("Entrance_Gateway_Geometry")
    obj = bpy.data.objects.new("Entrance_Gateway_Geometry", mesh)
    cols["Main_Architecture"].objects.link(obj)
    obj.parent = gw_group

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["roof_slate"])       # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2
    obj.data.materials.append(mats["crystal_glow"])     # 3

    bm = bmesh.new()

    # Twin Sentinel Towers (Left: X=-24, Right: X=+24)
    tower_x_offsets = [-24.0, 24.0]
    for tx in tower_x_offsets:
        # Base Plinth starting from local z = 0 (flush with ground)
        mat_base = Matrix.Translation(Vector((tx, 0, 8.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_base @ Matrix.Diagonal((16, 16, 16, 1)))
        
        # Tower Shaft (octagonal)
        mat_shaft = Matrix.Translation(Vector((tx, 0, 32.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=7.0, radius2=6.0, depth=34.0, matrix=mat_shaft)
        
        # Cornice / Balcony
        mat_cornice = Matrix.Translation(Vector((tx, 0, 50.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=8.5, radius2=7.2, depth=3.0, matrix=mat_cornice)
        
        # Conical Roof Spire (Material: Roof Slate)
        mat_roof = Matrix.Translation(Vector((tx, 0, 62.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=7.0, radius2=0.5, depth=22.0, matrix=mat_roof)
        
        # Golden Finial Orb
        mat_finial = Matrix.Translation(Vector((tx, 0, 74.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.6, matrix=mat_finial)

    # Central Grand Archway Wall
    mat_arch_wall = Matrix.Translation(Vector((0, 0, 24.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_arch_wall @ Matrix.Diagonal((34, 10, 48, 1)))

    # Central Portal Arch Keystone Trim
    mat_keystone = Matrix.Translation(Vector((0, 0, 38.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_keystone @ Matrix.Diagonal((18, 12, 6, 1)))

    # Glowing Cyan Celestial Rune Gem embedded in Arch center
    mat_gem = Matrix.Translation(Vector((0, 5.5, 38.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=3.2, matrix=mat_gem)

    # Grand Stone Stairway (Cascading down to the bridge approach)
    for step in range(12):
        s_y = -6.0 - step * 3.5
        s_z = 1.0 - step * 1.2
        s_w = 28.0 + step * 1.2
        mat_step = Matrix.Translation(Vector((0, s_y, s_z)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_step @ Matrix.Diagonal((s_w, 3.8, 1.8, 1)))

    # Assign materials across faces
    for f in bm.faces:
        center = f.calc_center_median()
        if center.z > 51.0 and center.z < 73.0:
            f.material_index = 1 # Slate roof
        elif center.z >= 73.0:
            f.material_index = 2 # Gold finial
        elif center.z > 35.0 and abs(center.x) < 4.0 and center.y > 4.0:
            f.material_index = 3 # Glowing crystal
        else:
            f.material_index = 0 # Carved stone

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_central_grand_plaza_and_fountain(cols, mats, bvh):
    """
    The Central Grand Plaza & Monumental Fountain (Nexus of ASTRA):
    - Multi-tiered circular sunburst stone promenade (Diameter 110m)
    - Colonnade of classical stone pillars framing the northern edge
    - Centerpiece: Monumental Celestial Fountain with crystal obelisk and water cascades
    """
    pos_x, pos_y = 0.0, -80.0
    ground_z = get_ground_z(bvh, pos_x, pos_y, default_z=68.0)

    plaza_group = bpy.data.objects.new("Arch_Central_Grand_Plaza", None)
    cols["Main_Architecture"].objects.link(plaza_group)
    # Grounded cleanly at the terrace elevation + 0.2m offset to avoid z-fighting
    plaza_group.location = Vector((pos_x, pos_y, ground_z + 0.2))

    mesh = bpy.data.meshes.new("Plaza_And_Fountain_Geometry")
    obj = bpy.data.objects.new("Plaza_And_Fountain_Geometry", mesh)
    cols["Main_Architecture"].objects.link(obj)
    obj.parent = plaza_group

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["stone_paving"])     # 1
    obj.data.materials.append(mats["water_river"])      # 2
    obj.data.materials.append(mats["crystal_glow"])     # 3
    obj.data.materials.append(mats["gold_ceremonial"])   # 4

    bm = bmesh.new()

    # 1. Multi-Tiered Circular Sunburst Promenade
    for p_tier in range(3):
        p_rad = 54.0 - p_tier * 8.0
        p_depth = 2.0
        mat_p = Matrix.Translation(Vector((0, 0, p_tier * 1.5 + 1.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=p_rad, radius2=p_rad, depth=p_depth, matrix=mat_p)

    # 2. Grand Colonnade Pillars framing Northern Plaza perimeter
    col_radius = 48.0
    for c_i in range(14):
        col_angle = math.radians(20 + c_i * 11)
        cx = math.cos(col_angle) * col_radius
        cy = math.sin(col_angle) * col_radius
        mat_col = Matrix.Translation(Vector((cx, cy, 11.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=1.4, radius2=1.2, depth=16.0, matrix=mat_col)
        # Column Capital
        mat_cap = Matrix.Translation(Vector((cx, cy, 19.5)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_cap @ Matrix.Diagonal((3.4, 3.4, 1.4, 1)))

    # Colonnade Architrave beam linking column tops
    mat_architrave = Matrix.Translation(Vector((0, 35, 20.5)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_architrave @ Matrix.Diagonal((85, 8, 1.8, 1)))

    # 3. Centerpiece: Monumental Celestial Water Fountain
    # Lower Fountain Basin
    mat_basin1 = Matrix.Translation(Vector((0, 0, 5.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=20.0, radius2=18.0, depth=3.0, matrix=mat_basin1)
    
    # Upper Fountain Tier
    mat_basin2 = Matrix.Translation(Vector((0, 0, 9.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=12.0, radius2=10.5, depth=2.5, matrix=mat_basin2)

    # Central Obelisk Pedestal
    mat_pedestal = Matrix.Translation(Vector((0, 0, 14.5)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_pedestal @ Matrix.Diagonal((7.0, 7.0, 8.0, 1)))

    # Glowing Cyan Celestial Crystal Core (Hovering at Center)
    mat_core = Matrix.Translation(Vector((0, 0, 24.5)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=4.5, matrix=mat_core)

    # Crystal Needle Spire Spirelet atop the core
    mat_spirelet = Matrix.Translation(Vector((0, 0, 32.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=2.5, radius2=0.2, depth=14.0, matrix=mat_spirelet)

    # Material assignments
    for f in bm.faces:
        center = f.calc_center_median()
        if center.z > 21.0 and center.z < 28.0 and abs(center.x) < 5.0:
            f.material_index = 3 # Glowing crystal core
        elif center.z >= 28.0 and abs(center.x) < 3.0:
            f.material_index = 4 # Gold spirelet
        elif center.z < 4.0:
            f.material_index = 1 # Paving
        else:
            f.material_index = 0 # Carved stone

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_celestial_summit_citadel(cols, mats, bvh):
    """
    The Crown Summit: Celestial Citadel & Mountain Spire (Grounded at Z = 215m):
    - Massive mountain fortress anchors into the crest at Y = +380
    - Classical cathedral buttresses and arched wings
    - Needle Spire rising to Z = +330 with hovering golden celestial halo rings
    """
    pos_x, pos_y = 0.0, 380.0
    ground_z = get_ground_z(bvh, pos_x, pos_y, default_z=215.0)

    citadel_group = bpy.data.objects.new("Arch_Celestial_Summit_Citadel", None)
    cols["Main_Architecture"].objects.link(citadel_group)
    citadel_group.location = Vector((pos_x, pos_y, ground_z))

    mesh = bpy.data.meshes.new("Summit_Citadel_Geometry")
    obj = bpy.data.objects.new("Summit_Citadel_Geometry", mesh)
    cols["Main_Architecture"].objects.link(obj)
    obj.parent = citadel_group

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["roof_slate"])       # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2
    obj.data.materials.append(mats["crystal_glow"])     # 3
    obj.data.materials.append(mats["halo_gold"])        # 4

    bm = bmesh.new()

    # 1. Main Citadel Keep Block
    mat_keep = Matrix.Translation(Vector((0, 0, 18.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_keep @ Matrix.Diagonal((46, 38, 36, 1)))

    # 2. Flanking Cathedral Towers (Left: X=-28, Right: X=+28)
    for tx in [-28.0, 28.0]:
        mat_tow = Matrix.Translation(Vector((tx, 0, 26.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_tow @ Matrix.Diagonal((16, 16, 52, 1)))
        # Tower Spire Roof
        mat_tspire = Matrix.Translation(Vector((tx, 0, 60.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=9.0, radius2=0.5, depth=22.0, matrix=mat_tspire)

    # 3. Soaring Celestial Needle Spire (Reaching 110m above citadel base!)
    mat_main_spire = Matrix.Translation(Vector((0, 0, 65.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=12.0, radius2=0.4, depth=75.0, matrix=mat_main_spire)

    # Glowing Crystal Core embedded inside Spire Base
    mat_spire_gem = Matrix.Translation(Vector((0, 0, 52.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=6.5, matrix=mat_spire_gem)

    # 4. Hovering Golden Celestial Halo Rings (Signature Halo Rings from Reference Images)
    halo_heights = [68.0, 84.0]
    halo_radii = [24.0, 16.0]
    for h_z, h_r in zip(halo_heights, halo_radii):
        mat_halo = Matrix.Translation(Vector((0, 0, h_z)))
        bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=h_r, radius2=h_r, depth=2.0, matrix=mat_halo)

    # Material assignments
    for f in bm.faces:
        center = f.calc_center_median()
        if center.z > 52.0 and abs(center.x) > 18.0:
            f.material_index = 1 # Slate roof
        elif center.z > 60.0 and math.sqrt(center.x**2 + center.y**2) > 13.0:
            f.material_index = 4 # Golden celestial halo
        elif center.z > 45.0 and center.z < 58.0 and abs(center.x) < 7.0:
            f.material_index = 3 # Glowing crystal
        elif center.z > 78.0:
            f.material_index = 2 # Gold spire tip
        else:
            f.material_index = 0 # Carved stone

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def preserve_district_markers(cols, mats, bvh):
    """
    Preserves all 16 program district markers, grounded strictly to terrain height.
    """
    districts = [
        ("01_Southern_Gateway", (0, -540), 24, 42, "celestial"),
        ("02_Central_Grand_Plaza", (0, -80), 52, 14, "celestial"),
        ("03_Coding_Pavilion", (-240, 80), 35, 24, "tech"),
        ("04_Gaming_Arena", (-320, -70), 42, 32, "gaming"),
        ("05_Photography_Terrace", (-310, -290), 30, 22, "arts"),
        ("06_Art_Culture_Studio", (-140, -320), 32, 18, "arts"),
        ("07_Dance_Arena", (180, -300), 38, 28, "dance"),
        ("08_Music_Zone_Amphitheatre", (270, 80), 38, 22, "music"),
        ("09_Theatre_Hall", (350, -60), 32, 28, "dance"),
        ("10_ASTRA_Memories_Gallery", (340, -320), 26, 32, "celestial"),
        ("11_Festival_Experiences_Altar", (420, -400), 24, 28, "celestial"),
        ("12_Best_Manager_Crucible", (-130, 260), 28, 22, "management"),
        ("13_Business_Quiz_Forum", (130, 260), 28, 22, "management"),
        ("14_Scavenger_Hunt_Base", (-60, 150), 24, 16, "management"),
        ("15_Reel_Media_Studio", (240, -180), 26, 20, "arts"),
        ("16_Celestial_Main_Stage_Spire", (0, 380), 45, 65, "celestial"),
    ]

    for name, (px, py), radius, height, mat_key in districts:
        gz = get_ground_z(bvh, px, py, default_z=30.0)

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
        # Placed with bottom base sitting on top of terrain
        obj.location = Vector((px, py, gz))

def setup_lighting_and_renders(cols):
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

    views = [
        {
            "name": "Phase4_View1_Overview",
            "pos": Vector((0, -1100, 620)),
            "rot": Euler((math.radians(60), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_view1_overview.png"
        },
        {
            "name": "Phase4_View2_Entrance_Portal",
            "pos": Vector((0, -660, 48)),
            "rot": Euler((math.radians(82), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_view2_entrance.png"
        },
        {
            "name": "Phase4_View3_Central_Plaza",
            "pos": Vector((0, -180, 92)),
            "rot": Euler((math.radians(76), 0, 0)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_view3_central_plaza.png"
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
    print("=== Executing Phase 4 Grounded Elevation Architecture Fix ===")
    cols = reset_scene()
    mats = create_materials()

    # 1. Base Natural Environment & BVH Tree
    terrain_obj, bvh = build_natural_terrain(cols, mats)
    print("Terrain generated and BVHTree computed.")

    build_river_system_and_waterfalls(cols, mats, bvh)
    print("Rivers and waterfalls grounded.")

    build_stone_bridges_and_pathways(cols, mats, bvh)
    print("Bridges anchored to riverbanks.")

    build_dense_forests(cols, mats, bvh)
    print("Forests placed on terrain surface.")

    preserve_district_markers(cols, mats, bvh)
    print("District markers grounded to terrain.")

    # 2. Main Entrance Gateway (Twin Sentinel Towers & Ceremonial Arch)
    build_main_entrance_gateway(cols, mats, bvh)
    print("Main Entrance Gateway grounded and generated.")

    # 3. Central Grand Plaza & Monumental Fountain
    build_central_grand_plaza_and_fountain(cols, mats, bvh)
    print("Central Grand Plaza and Fountain grounded and generated.")

    # 4. Celestial Summit Citadel & Halo Needle Spire
    build_celestial_summit_citadel(cols, mats, bvh)
    print("Celestial Summit Citadel and Halo Spire grounded and generated.")

    # 5. Renders
    setup_lighting_and_renders(cols)

    # 6. Save Native .blend
    blend_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_main_architecture.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved native Blender project: {blend_path}")

    # 7. Export GLB
    glb_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_main_architecture.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_materials='EXPORT',
        export_yup=True
    )
    print(f"Exported Phase 4 GLB: {glb_path}")
    print("=== Phase 4 Execution Completed Successfully ===")

if __name__ == "__main__":
    main()
