import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

def set_mat(mat, color=(0.8, 0.8, 0.8, 1.0), roughness=0.6, metallic=0.0, emission=None, emission_strength=1.0, backface_culling=True):
    mat.use_nodes = True
    mat.use_backface_culling = backface_culling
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
        bsdf.inputs["Transmission Weight"].default_value = 0.0
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 0.0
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
        "Program_Districts": bpy.data.collections.new("Program_Districts"),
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
    set_mat(mats["grass_valley"], color=(0.20, 0.50, 0.18, 1.0), roughness=0.85)

    mats["grass_plateau"] = bpy.data.materials.new("M_Grass_Plateau")
    set_mat(mats["grass_plateau"], color=(0.30, 0.60, 0.24, 1.0), roughness=0.8)

    mats["rock_cliff"] = bpy.data.materials.new("M_Rock_Cliff")
    set_mat(mats["rock_cliff"], color=(0.40, 0.34, 0.28, 1.0), roughness=0.92, metallic=0.05)

    mats["rock_mountain"] = bpy.data.materials.new("M_Mountain_Granite")
    set_mat(mats["rock_mountain"], color=(0.50, 0.48, 0.46, 1.0), roughness=0.9)

    mats["snow"] = bpy.data.materials.new("M_Mountain_Snow")
    set_mat(mats["snow"], color=(0.95, 0.96, 0.98, 1.0), roughness=0.4)

    # Water & Foam
    mats["water_river"] = bpy.data.materials.new("M_Water_River")
    set_mat(mats["water_river"], color=(0.06, 0.70, 0.88, 1.0), roughness=0.12, metallic=0.05)

    mats["waterfall_foam"] = bpy.data.materials.new("M_Waterfall_Foam")
    set_mat(mats["waterfall_foam"], color=(0.92, 0.97, 1.0, 1.0), roughness=0.25,
            emission=(0.88, 0.96, 1.0, 1.0), emission_strength=1.5)

    # Foliage & Bark
    mats["pine_foliage"] = bpy.data.materials.new("M_Pine_Foliage")
    set_mat(mats["pine_foliage"], color=(0.10, 0.34, 0.15, 1.0), roughness=0.85)

    mats["blossom_foliage"] = bpy.data.materials.new("M_Blossom_Foliage")
    set_mat(mats["blossom_foliage"], color=(0.90, 0.40, 0.60, 1.0), roughness=0.8)

    mats["bark"] = bpy.data.materials.new("M_Tree_Bark")
    set_mat(mats["bark"], color=(0.28, 0.18, 0.12, 1.0), roughness=0.9)

    # Architecture
    mats["stone_carved"] = bpy.data.materials.new("M_Stone_Carved_White")
    set_mat(mats["stone_carved"], color=(0.86, 0.84, 0.80, 1.0), roughness=0.55, metallic=0.05)

    mats["stone_paving"] = bpy.data.materials.new("M_Stone_Paving_Sunburst")
    set_mat(mats["stone_paving"], color=(0.74, 0.70, 0.62, 1.0), roughness=0.65)

    mats["roof_slate"] = bpy.data.materials.new("M_Roof_Slate_Blue")
    set_mat(mats["roof_slate"], color=(0.18, 0.24, 0.38, 1.0), roughness=0.4, metallic=0.2)

    mats["gold_ceremonial"] = bpy.data.materials.new("M_Gold_Ceremonial")
    set_mat(mats["gold_ceremonial"], color=(0.96, 0.80, 0.26, 1.0), roughness=0.25, metallic=0.85)

    mats["crystal_glow"] = bpy.data.materials.new("M_Celestial_Crystal_Blue")
    set_mat(mats["crystal_glow"], color=(0.0, 0.90, 1.0, 1.0), roughness=0.15,
            emission=(0.0, 0.90, 1.0, 1.0), emission_strength=5.5)

    mats["halo_gold"] = bpy.data.materials.new("M_Celestial_Halo_Gold")
    set_mat(mats["halo_gold"], color=(1.0, 0.92, 0.42, 1.0), roughness=0.2,
            emission=(1.0, 0.92, 0.42, 1.0), emission_strength=4.5)

    # Tech & Coding
    mats["tech_neon_cyan"] = bpy.data.materials.new("M_Tech_Neon_Cyan")
    set_mat(mats["tech_neon_cyan"], color=(0.0, 0.95, 1.0, 1.0), roughness=0.1,
            emission=(0.0, 0.95, 1.0, 1.0), emission_strength=5.5)

    mats["tech_dark_alloy"] = bpy.data.materials.new("M_Tech_Dark_Alloy")
    set_mat(mats["tech_dark_alloy"], color=(0.12, 0.15, 0.20, 1.0), roughness=0.3, metallic=0.8)

    mats["tech_glass_blue"] = bpy.data.materials.new("M_Tech_Glass_Blue")
    set_mat(mats["tech_glass_blue"], color=(0.15, 0.45, 0.65, 1.0), roughness=0.15, metallic=0.2)

    # Gaming Arena
    mats["gaming_neon_purple"] = bpy.data.materials.new("M_Gaming_Neon_Purple")
    set_mat(mats["gaming_neon_purple"], color=(0.88, 0.12, 0.92, 1.0), roughness=0.1,
            emission=(0.88, 0.12, 0.92, 1.0), emission_strength=5.5)

    mats["gaming_neon_blue"] = bpy.data.materials.new("M_Gaming_Neon_Blue")
    set_mat(mats["gaming_neon_blue"], color=(0.12, 0.40, 1.0, 1.0), roughness=0.1,
            emission=(0.12, 0.40, 1.0, 1.0), emission_strength=5.0)

    mats["gaming_obsidian"] = bpy.data.materials.new("M_Gaming_Obsidian")
    set_mat(mats["gaming_obsidian"], color=(0.14, 0.13, 0.16, 1.0), roughness=0.45, metallic=0.15)

    # Photography Terrace
    mats["vintage_brass"] = bpy.data.materials.new("M_Vintage_Brass")
    set_mat(mats["vintage_brass"], color=(0.85, 0.68, 0.32, 1.0), roughness=0.25, metallic=0.88)

    # Art & Culture Studio
    mats["art_canvas_white"] = bpy.data.materials.new("M_Art_Canvas_White")
    set_mat(mats["art_canvas_white"], color=(0.95, 0.94, 0.90, 1.0), roughness=0.6, metallic=0.0)

    mats["art_palette_amber"] = bpy.data.materials.new("M_Art_Palette_Amber")
    set_mat(mats["art_palette_amber"], color=(0.95, 0.55, 0.15, 1.0), roughness=0.35, metallic=0.1)

    mats["art_palette_coral"] = bpy.data.materials.new("M_Art_Palette_Coral")
    set_mat(mats["art_palette_coral"], color=(0.92, 0.28, 0.35, 1.0), roughness=0.35, metallic=0.1)

    # Dance Arena
    mats["dance_neon_magenta"] = bpy.data.materials.new("M_Dance_Neon_Magenta")
    set_mat(mats["dance_neon_magenta"], color=(0.95, 0.10, 0.75, 1.0), roughness=0.1,
            emission=(0.95, 0.10, 0.75, 1.0), emission_strength=5.5)

    mats["dance_stage_black"] = bpy.data.materials.new("M_Dance_Stage_Black")
    set_mat(mats["dance_stage_black"], color=(0.10, 0.10, 0.12, 1.0), roughness=0.25, metallic=0.4)

    # District Placeholders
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
    Massive 1400x1000 continent with GENEROUS, LEVEL ARCHITECTURAL CLEARINGS:
    - Central Grand Plaza: 100m flat clearing at Z = 68.0m (NO HILL CAN TOUCH THE COLONNADE)
    - All districts have 75m+ wide leveled platforms so architecture is 100% in the open air.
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

    num_rings = 60
    segments = 128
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
        dist_plaza = math.sqrt(x**2 + (y - (-80.0))**2)
        dist_to_plaza = dist_plaza

        if dist_to_river < 48.0 and ny < 0.6:
            # Don't carve through the flat plaza courtyard
            if dist_to_plaza > 95.0:
                carve = math.cos((dist_to_river / 48.0) * (math.pi / 2.0)) * 26.0
                elevation -= carve

        # Natural rolling noise
        elevation += math.sin(x * 0.018) * 8.0 + math.cos(y * 0.015) * 10.0

        # =========================================================================
        # GENEROUS ARCHITECTURAL TERRACE CLEARINGS (Flat Level Ground)
        # =========================================================================
        
        # 1. Central Grand Plaza: 95m wide flat courtyard, blends out to 150m
        if dist_plaza < 150.0:
            target_plaza_z = 68.0
            blend = min(1.0, max(0.0, (dist_plaza - 95.0) / 55.0))
            elevation = target_plaza_z * (1.0 - blend) + elevation * blend

        # 2. Southern Gateway Threshold
        dist_gate = math.sqrt(x**2 + (y - (-540.0))**2)
        if dist_gate < 110.0:
            target_gate_z = 22.0
            blend = min(1.0, max(0.0, (dist_gate - 75.0) / 35.0))
            elevation = target_gate_z * (1.0 - blend) + elevation * blend

        # 3. Mountain Citadel Crest
        dist_citadel = math.sqrt(x**2 + (y - 380.0)**2)
        if dist_citadel < 115.0:
            target_citadel_z = 215.0
            blend = min(1.0, max(0.0, (dist_citadel - 75.0) / 40.0))
            elevation = target_citadel_z * (1.0 - blend) + elevation * blend

        # 4. Coding Pavilion Plateau at (-240, 80)
        dist_coding = math.sqrt((x - (-240.0))**2 + (y - 80.0)**2)
        if dist_coding < 110.0:
            target_coding_z = 138.0
            blend = min(1.0, max(0.0, (dist_coding - 75.0) / 35.0))
            elevation = target_coding_z * (1.0 - blend) + elevation * blend

        # 5. Gaming Arena Sunken Basin at (-320, -70)
        dist_gaming = math.sqrt((x - (-320.0))**2 + (y - (-70.0))**2)
        if dist_gaming < 120.0:
            target_gaming_z = 116.0
            blend = min(1.0, max(0.0, (dist_gaming - 80.0) / 40.0))
            elevation = target_gaming_z * (1.0 - blend) + elevation * blend

        # 6. Photography Terrace Plateau at (-310, -290)
        dist_photo = math.sqrt((x - (-310.0))**2 + (y - (-290.0))**2)
        if dist_photo < 110.0:
            target_photo_z = 62.0
            blend = min(1.0, max(0.0, (dist_photo - 75.0) / 35.0))
            elevation = target_photo_z * (1.0 - blend) + elevation * blend

        # 7. Art & Culture Studio Plateau at (-140, -320)
        dist_art = math.sqrt((x - (-140.0))**2 + (y - (-320.0))**2)
        if dist_art < 110.0:
            target_art_z = 52.0
            blend = min(1.0, max(0.0, (dist_art - 75.0) / 35.0))
            elevation = target_art_z * (1.0 - blend) + elevation * blend

        # 8. Dance Arena Plateau at (180, -300)
        dist_dance = math.sqrt((x - 180.0)**2 + (y - (-300.0))**2)
        if dist_dance < 110.0:
            target_dance_z = 58.0
            blend = min(1.0, max(0.0, (dist_dance - 75.0) / 35.0))
            elevation = target_dance_z * (1.0 - blend) + elevation * blend

        # 9. Music Zone Amphitheatre at (270, 80)
        dist_music = math.sqrt((x - 270.0)**2 + (y - 80.0)**2)
        if dist_music < 100.0:
            target_music_z = 122.0
            blend = min(1.0, max(0.0, (dist_music - 65.0) / 35.0))
            elevation = target_music_z * (1.0 - blend) + elevation * blend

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
        r_dist = 520.0 + (r_idx % 2) * 80.0
        r_x = math.cos(r_angle) * r_dist
        r_y = math.sin(r_angle) * r_dist
        r_z = -60.0 - (r_idx * 15.0)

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

    # Build BVHTree on the terrain surface
    bm_bvh = bmesh.new()
    bm_bvh.from_mesh(mesh)
    bvh = BVHTree.FromBMesh(bm_bvh)
    bm_bvh.free()

    return obj, bvh

def get_ground_z(bvh, x, y, default_z=0.0):
    loc, norm, idx, dist = bvh.ray_cast(Vector((x, y, 1000.0)), Vector((0, 0, -1.0)))
    if loc is not None:
        return loc.z
    return default_z

def is_in_cleared_terrace(x, y):
    """
    Prevents trees from spawning inside any architectural plaza or district clearing.
    """
    if math.sqrt(x**2 + (y - (-80.0))**2) < 95.0: return True       # Plaza
    if math.sqrt(x**2 + (y - (-540.0))**2) < 75.0: return True      # Gateway
    if math.sqrt((x - (-240.0))**2 + (y - 80.0)**2) < 75.0: return True  # Coding
    if math.sqrt((x - (-320.0))**2 + (y - (-70.0))**2) < 80.0: return True # Gaming
    if math.sqrt(x**2 + (y - 380.0)**2) < 75.0: return True        # Citadel
    if math.sqrt((x - (-310.0))**2 + (y - (-290.0))**2) < 75.0: return True # Photo
    if math.sqrt((x - (-140.0))**2 + (y - (-320.0))**2) < 75.0: return True # Art
    if math.sqrt((x - 180.0)**2 + (y - (-300.0))**2) < 75.0: return True    # Dance
    if math.sqrt((x - 270.0)**2 + (y - 80.0)**2) < 65.0: return True  # Music
    return False

def build_river_system_and_waterfalls(cols, mats, bvh):
    ref_origin = Vector((0.0, -80.0, 68.8))

    mesh = bpy.data.meshes.new("River_And_Waterfalls")
    obj = bpy.data.objects.new("River_And_Waterfalls", mesh)
    cols["Water"].objects.link(obj)
    obj.location = ref_origin
    obj.data.materials.append(mats["water_river"])
    obj.data.materials.append(mats["waterfall_foam"])

    bm = bmesh.new()

    river_waypoints_2d = [
        (0.0, 310.0),
        (-30.0, 210.0),
        (25.0, 110.0),
        (20.0, 10.0),
        (0.0, -15.0),    # Northern canal basin behind colonnade
        (0.0, -150.0),   # South promenade river outlet
        (12.0, -270.0),
        (0.0, -420.0),
        (0.0, -545.0)
    ]

    width = 24.0
    left_v = []
    right_v = []
    for rx, ry in river_waypoints_2d:
        gz = get_ground_z(bvh, rx, ry, default_z=20.0)
        loc_left = Vector((rx - width - ref_origin.x, ry - ref_origin.y, gz + 0.8 - ref_origin.z))
        loc_right = Vector((rx + width - ref_origin.x, ry - ref_origin.y, gz + 0.8 - ref_origin.z))
        left_v.append(bm.verts.new(loc_left))
        right_v.append(bm.verts.new(loc_right))

    for i in range(len(river_waypoints_2d) - 1):
        f = bm.faces.new((left_v[i], right_v[i], right_v[i+1], left_v[i+1]))
        f.material_index = 0

    # 5 Waterfalls at Southern Rim
    wf_x_offsets = [-90.0, -45.0, 0.0, 45.0, 90.0]
    for wx in wf_x_offsets:
        wy = -555.0 - abs(wx) * 0.1
        w_top_z = get_ground_z(bvh, wx, wy, default_z=18.0)
        w_w = 20.0
        w_drop = 165.0
        w_curve = 35.0

        v1 = bm.verts.new(Vector((wx - w_w - ref_origin.x, wy - ref_origin.y, w_top_z + 0.4 - ref_origin.z)))
        v2 = bm.verts.new(Vector((wx + w_w - ref_origin.x, wy - ref_origin.y, w_top_z + 0.4 - ref_origin.z)))
        v3 = bm.verts.new(Vector((wx + w_w * 1.8 - ref_origin.x, wy - w_curve - ref_origin.y, w_top_z - w_drop - ref_origin.z)))
        v4 = bm.verts.new(Vector((wx - w_w * 1.8 - ref_origin.x, wy - w_curve - ref_origin.y, w_top_z - w_drop - ref_origin.z)))

        f = bm.faces.new((v1, v2, v3, v4))
        f.material_index = 1

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_stone_bridges_and_pathways(cols, mats, bvh):
    bridges_data = [
        (0.0, -495.0, 52.0, 16.0, 3.8, 0.0),
        (-65.0, -80.0, 48.0, 14.0, 3.5, 90.0), # West Plaza Bridge
        (65.0, -80.0, 48.0, 14.0, 3.5, 90.0),  # East Plaza Bridge
        (0.0, 160.0, 48.0, 12.0, 3.2, -25.0),
        (22.0, -220.0, 46.0, 13.0, 3.4, 30.0),
    ]

    for idx, (bx, by, length, width, height, rot_deg) in enumerate(bridges_data):
        b_mesh = bpy.data.meshes.new(f"Stone_Bridge_{idx+1}")
        b_obj = bpy.data.objects.new(f"Stone_Bridge_{idx+1}", b_mesh)
        cols["Bridges_Paths"].objects.link(b_obj)

        gz = get_ground_z(bvh, bx, by, default_z=30.0)
        b_obj.location = Vector((bx, by, gz + 1.2))
        b_obj.rotation_euler = Euler((0, 0, math.radians(rot_deg)))
        b_obj.data.materials.append(mats["stone_paving"])

        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((width, length, height, 1)))
        mat_l = Matrix.Translation(Vector((-width/2 + 0.8, 0, height/2 + 1.0))) @ Matrix.Diagonal((1.2, length, 1.8, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_l)
        mat_r = Matrix.Translation(Vector((width/2 - 0.8, 0, height/2 + 1.0))) @ Matrix.Diagonal((1.2, length, 1.8, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)
        bm.to_mesh(b_mesh)
        bm.free()

def build_dense_forests(cols, mats, bvh):
    pine_mesh = bpy.data.meshes.new("Mesh_Pine_Tree")
    pine_mesh.materials.append(mats["bark"])
    pine_mesh.materials.append(mats["pine_foliage"])

    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.8, radius2=0.5, depth=4.5, matrix=Matrix.Translation(Vector((0, 0, 2.25))))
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

    blossom_mesh = bpy.data.meshes.new("Mesh_Blossom_Tree")
    blossom_mesh.materials.append(mats["bark"])
    blossom_mesh.materials.append(mats["blossom_foliage"])

    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.9, radius2=0.6, depth=4.0, matrix=Matrix.Translation(Vector((0, 0, 2.0))))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=4.5, matrix=Matrix.Translation(Vector((0, 0, 6.2))))
    for f in bm.faces:
        center = f.calc_center_median()
        f.material_index = 0 if center.z < 3.2 else 1
    bm.to_mesh(blossom_mesh)
    bm.free()

    random.seed(2027)

    # 1. West Pine Forest
    placed_west = 0
    attempts = 0
    while placed_west < 45 and attempts < 180:
        attempts += 1
        tx = -400.0 + random.random() * 260.0
        ty = -220.0 + random.random() * 340.0
        if is_in_cleared_terrace(tx, ty):
            continue
        gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
        if gz < 25.0:
            continue

        tree_inst = bpy.data.objects.new(f"Pine_West_{placed_west+1}", pine_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.9 + random.random() * 0.45
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, gz + 0.4))
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        placed_west += 1

    # 2. East Blossom Grove
    placed_east = 0
    attempts = 0
    while placed_east < 40 and attempts < 180:
        attempts += 1
        tx = 130.0 + random.random() * 280.0
        ty = -340.0 + random.random() * 320.0
        if is_in_cleared_terrace(tx, ty):
            continue
        gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
        if gz < 25.0:
            continue

        proto_mesh = blossom_mesh if (placed_east % 2 == 0) else pine_mesh
        tree_inst = bpy.data.objects.new(f"Tree_East_{placed_east+1}", proto_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.85 + random.random() * 0.5
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, gz + 0.4))
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        placed_east += 1

    # 3. Riverside Lines
    placed_river = 0
    for i in range(35):
        side = 1 if (i % 2 == 0) else -1
        tx = side * (55.0 + random.random() * 40.0)
        ty = -450.0 + (i / 35.0) * 650.0
        if is_in_cleared_terrace(tx, ty):
            continue
        gz = get_ground_z(bvh, tx, ty, default_z=-999.0)
        if gz < 15.0:
            continue

        tree_inst = bpy.data.objects.new(f"Pine_River_{placed_river+1}", pine_mesh)
        cols["Foliage"].objects.link(tree_inst)
        s = 0.8 + random.random() * 0.4
        tree_inst.scale = Vector((s, s, s))
        tree_inst.location = Vector((tx, ty, gz + 0.4))
        tree_inst.rotation_euler = Euler((0, 0, random.random() * math.pi * 2))
        placed_river += 1

# =============================================================================
# MAIN ARCHITECTURE LANDMARKS
# =============================================================================

def build_main_entrance_gateway(cols, mats, bvh):
    pos_x, pos_y = 0.0, -540.0
    ground_z = get_ground_z(bvh, pos_x, pos_y, default_z=22.0)

    mesh = bpy.data.meshes.new("Arch_Main_Entrance_Gateway")
    obj = bpy.data.objects.new("Arch_Main_Entrance_Gateway", mesh)
    cols["Main_Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["roof_slate"])       # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2
    obj.data.materials.append(mats["crystal_glow"])     # 3

    bm = bmesh.new()

    for tx in [-24.0, 24.0]:
        mat_base = Matrix.Translation(Vector((tx, 0, 8.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_base @ Matrix.Diagonal((16, 16, 16, 1)))
        
        mat_shaft = Matrix.Translation(Vector((tx, 0, 32.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=7.0, radius2=6.0, depth=34.0, matrix=mat_shaft)
        
        mat_cornice = Matrix.Translation(Vector((tx, 0, 50.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=8.5, radius2=7.2, depth=3.0, matrix=mat_cornice)
        
        mat_roof = Matrix.Translation(Vector((tx, 0, 62.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=7.0, radius2=0.5, depth=22.0, matrix=mat_roof)
        
        mat_finial = Matrix.Translation(Vector((tx, 0, 74.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.6, matrix=mat_finial)

    mat_arch_wall = Matrix.Translation(Vector((0, 0, 24.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_arch_wall @ Matrix.Diagonal((34, 10, 48, 1)))

    mat_keystone = Matrix.Translation(Vector((0, 0, 38.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_keystone @ Matrix.Diagonal((18, 12, 6, 1)))

    mat_gem = Matrix.Translation(Vector((0, 5.5, 38.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=3.2, matrix=mat_gem)

    for step in range(12):
        s_y = -6.0 - step * 3.5
        s_z = 1.0 - step * 1.2
        s_w = 28.0 + step * 1.2
        mat_step = Matrix.Translation(Vector((0, s_y, s_z)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_step @ Matrix.Diagonal((s_w, 3.8, 1.8, 1)))

    for f in bm.faces:
        center = f.calc_center_median()
        if center.z > 51.0 and center.z < 73.0:
            f.material_index = 1
        elif center.z >= 73.0:
            f.material_index = 2
        elif center.z > 35.0 and abs(center.x) < 4.0 and center.y > 4.0:
            f.material_index = 3
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_central_grand_plaza_and_fountain(cols, mats, bvh):
    """
    Central Grand Plaza: Elevated stone platform resting on the 95m flat terrace at Z = 68.0m.
    All tiers, colonnade columns, and the celestial fountain sit cleanly in the open air!
    """
    pos_x, pos_y = 0.0, -80.0
    ground_z = 68.0

    mesh = bpy.data.meshes.new("Arch_Central_Grand_Plaza")
    obj = bpy.data.objects.new("Arch_Central_Grand_Plaza", mesh)
    cols["Main_Architecture"].objects.link(obj)
    # Elevated slightly above the terrace floor (Z = 68.0 + 0.5)
    obj.location = Vector((pos_x, pos_y, ground_z + 0.5))

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["stone_paving"])     # 1
    obj.data.materials.append(mats["water_river"])      # 2
    obj.data.materials.append(mats["crystal_glow"])     # 3
    obj.data.materials.append(mats["gold_ceremonial"])   # 4

    bm = bmesh.new()

    # 1. Solid Stone Retaining Foundation Ring (Drops down to meet the flat ground)
    mat_plinth = Matrix.Translation(Vector((0, 0, 0.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=56.0, radius2=54.5, depth=2.0, matrix=mat_plinth)

    # 2. Multi-Tiered Circular Sunburst Promenade
    for p_tier in range(3):
        p_rad = 52.0 - p_tier * 8.0
        p_depth = 2.0
        mat_p = Matrix.Translation(Vector((0, 0, p_tier * 1.5 + 1.8)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=p_rad, radius2=p_rad, depth=p_depth, matrix=mat_p)

    # 3. Grand Colonnade Pillars framing Northern Plaza perimeter (Radius 48m)
    col_radius = 46.0
    for c_i in range(14):
        col_angle = math.radians(20 + c_i * 11)
        cx = math.cos(col_angle) * col_radius
        cy = math.sin(col_angle) * col_radius
        mat_col = Matrix.Translation(Vector((cx, cy, 11.5)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=1.4, radius2=1.2, depth=16.0, matrix=mat_col)
        mat_cap = Matrix.Translation(Vector((cx, cy, 20.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_cap @ Matrix.Diagonal((3.4, 3.4, 1.4, 1)))

    mat_architrave = Matrix.Translation(Vector((0, 33, 21.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_architrave @ Matrix.Diagonal((85, 8, 1.8, 1)))

    # 4. Centerpiece: Monumental Celestial Water Fountain
    mat_basin1 = Matrix.Translation(Vector((0, 0, 5.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=20.0, radius2=18.0, depth=3.0, matrix=mat_basin1)
    
    mat_basin2 = Matrix.Translation(Vector((0, 0, 9.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=12.0, radius2=10.5, depth=2.5, matrix=mat_basin2)

    mat_pedestal = Matrix.Translation(Vector((0, 0, 14.8)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_pedestal @ Matrix.Diagonal((7.0, 7.0, 8.0, 1)))

    mat_core = Matrix.Translation(Vector((0, 0, 24.8)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=4.5, matrix=mat_core)

    mat_spirelet = Matrix.Translation(Vector((0, 0, 32.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=2.5, radius2=0.2, depth=14.0, matrix=mat_spirelet)

    for f in bm.faces:
        center = f.calc_center_median()
        if center.z > 21.5 and center.z < 28.5 and abs(center.x) < 5.0:
            f.material_index = 3 # Glowing crystal
        elif center.z >= 28.5 and abs(center.x) < 3.0:
            f.material_index = 4 # Gold spirelet
        elif center.z < 4.5:
            f.material_index = 1 # Stone paving
        else:
            f.material_index = 0 # Carved stone

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_celestial_summit_citadel(cols, mats, bvh):
    pos_x, pos_y = 0.0, 380.0
    ground_z = 215.0

    mesh = bpy.data.meshes.new("Arch_Celestial_Summit_Citadel")
    obj = bpy.data.objects.new("Arch_Celestial_Summit_Citadel", mesh)
    cols["Main_Architecture"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["roof_slate"])       # 1
    obj.data.materials.append(mats["gold_ceremonial"])   # 2
    obj.data.materials.append(mats["crystal_glow"])     # 3
    obj.data.materials.append(mats["halo_gold"])        # 4

    bm = bmesh.new()

    mat_keep = Matrix.Translation(Vector((0, 0, 18.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_keep @ Matrix.Diagonal((46, 38, 36, 1)))

    for tx in [-28.0, 28.0]:
        mat_tow = Matrix.Translation(Vector((tx, 0, 26.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_tow @ Matrix.Diagonal((16, 16, 52, 1)))
        mat_tspire = Matrix.Translation(Vector((tx, 0, 60.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=9.0, radius2=0.5, depth=22.0, matrix=mat_tspire)

    mat_main_spire = Matrix.Translation(Vector((0, 0, 65.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=12.0, radius2=0.4, depth=75.0, matrix=mat_main_spire)

    mat_spire_gem = Matrix.Translation(Vector((0, 0, 52.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=6.5, matrix=mat_spire_gem)

    halo_heights = [68.0, 84.0]
    halo_radii = [24.0, 16.0]
    for h_z, h_r in zip(halo_heights, halo_radii):
        mat_halo = Matrix.Translation(Vector((0, 0, h_z)))
        bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=h_r, radius2=h_r, depth=2.0, matrix=mat_halo)

    for f in bm.faces:
        center = f.calc_center_median()
        if center.z > 52.0 and abs(center.x) > 18.0:
            f.material_index = 1
        elif center.z > 60.0 and math.sqrt(center.x**2 + center.y**2) > 13.0:
            f.material_index = 4
        elif center.z > 45.0 and center.z < 58.0 and abs(center.x) < 7.0:
            f.material_index = 3
        elif center.z > 78.0:
            f.material_index = 2
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_district_03_coding_pavilion(cols, mats, bvh):
    pos_x, pos_y = -240.0, 80.0
    ground_z = 138.0

    mesh = bpy.data.meshes.new("Arch_Dist_03_Coding_Pavilion")
    obj = bpy.data.objects.new("Arch_Dist_03_Coding_Pavilion", mesh)
    cols["Program_Districts"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_carved"])     # 0
    obj.data.materials.append(mats["tech_dark_alloy"])  # 1
    obj.data.materials.append(mats["tech_neon_cyan"])   # 2
    obj.data.materials.append(mats["tech_glass_blue"])  # 3

    bm = bmesh.new()

    for tier in range(2):
        rad = 36.0 - tier * 4.0
        depth = 2.4
        mat_base = Matrix.Translation(Vector((0, 0, tier * 2.0 + 1.2)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=rad, radius2=rad, depth=depth, matrix=mat_base)

    mat_arch = Matrix.Translation(Vector((0, 0, 14.0))) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=16.0, radius2=15.0, depth=48.0, matrix=mat_arch)

    mat_pod = Matrix.Translation(Vector((0, 0, 6.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=18.0, radius2=16.0, depth=8.0, matrix=mat_pod)

    # Glowing '</>' Code Portal
    mat_b1 = Matrix.Translation(Vector((-6.5, 0, 16.0))) @ Matrix.Rotation(math.radians(35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b1 @ Matrix.Diagonal((1.4, 1.4, 9.0, 1)))
    mat_b2 = Matrix.Translation(Vector((-6.5, 0, 10.5))) @ Matrix.Rotation(math.radians(-35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b2 @ Matrix.Diagonal((1.4, 1.4, 9.0, 1)))

    mat_slash = Matrix.Translation(Vector((0, 0, 13.5))) @ Matrix.Rotation(math.radians(22), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_slash @ Matrix.Diagonal((1.2, 1.2, 13.0, 1)))

    mat_b3 = Matrix.Translation(Vector((6.5, 0, 16.0))) @ Matrix.Rotation(math.radians(-35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b3 @ Matrix.Diagonal((1.4, 1.4, 9.0, 1)))
    mat_b4 = Matrix.Translation(Vector((6.5, 0, 10.5))) @ Matrix.Rotation(math.radians(35), 4, 'Y')
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b4 @ Matrix.Diagonal((1.4, 1.4, 9.0, 1)))

    spire_positions = [(-22.0, -14.0), (-22.0, 14.0), (22.0, -14.0), (22.0, 14.0)]
    for sx, sy in spire_positions:
        mat_s = Matrix.Translation(Vector((sx, sy, 11.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s @ Matrix.Diagonal((4.5, 4.5, 20.0, 1)))
        mat_stip = Matrix.Translation(Vector((sx, sy, 22.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=4, radius1=2.8, radius2=0.2, depth=4.0, matrix=mat_stip)

    for f in bm.faces:
        center = f.calc_center_median()
        if (abs(center.x) < 9.0 and 8.0 < center.z < 20.0 and abs(center.y) < 2.0) or center.z > 21.0:
            f.material_index = 2
        elif center.z > 14.0 or (center.z > 8.0 and abs(center.x) > 18.0):
            f.material_index = 1
        elif 4.0 < center.z <= 12.0 and math.sqrt(center.x**2 + center.y**2) < 19.0:
            f.material_index = 3
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_district_04_gaming_arena(cols, mats, bvh):
    pos_x, pos_y = -320.0, -70.0
    ground_z = 116.0

    mesh = bpy.data.meshes.new("Arch_Dist_04_Gaming_Arena")
    obj = bpy.data.objects.new("Arch_Dist_04_Gaming_Arena", mesh)
    cols["Program_Districts"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["gaming_obsidian"])    # 0
    obj.data.materials.append(mats["stone_carved"])       # 1
    obj.data.materials.append(mats["gaming_neon_purple"]) # 2
    obj.data.materials.append(mats["gaming_neon_blue"])   # 3
    obj.data.materials.append(mats["gold_ceremonial"])     # 4

    bm = bmesh.new()

    mat_outer_rim = Matrix.Translation(Vector((0, 0, 4.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=38.0, radius2=36.0, depth=8.0, matrix=mat_outer_rim)

    for s_tier in range(3):
        t_rad = 32.0 - s_tier * 5.5
        t_depth = 2.0
        mat_tier = Matrix.Translation(Vector((0, 0, 3.0 + s_tier * 1.5)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=t_rad, radius2=t_rad - 1.0, depth=t_depth, matrix=mat_tier)

    mat_stage = Matrix.Translation(Vector((0, 0, 3.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=14.0, radius2=13.5, depth=2.2, matrix=mat_stage)

    mat_core = Matrix.Translation(Vector((0, 0, 4.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=7.5, radius2=7.0, depth=0.8, matrix=mat_core)

    mat_gp_body = Matrix.Translation(Vector((0, -28.0, 15.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_gp_body @ Matrix.Diagonal((22.0, 6.0, 11.0, 1)))
    mat_gp_lgrip = Matrix.Translation(Vector((-12.5, -28.0, 11.0))) @ Matrix.Rotation(math.radians(-25), 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=3.8, radius2=2.4, depth=14.0, matrix=mat_gp_lgrip)
    mat_gp_rgrip = Matrix.Translation(Vector((12.5, -28.0, 11.0))) @ Matrix.Rotation(math.radians(25), 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=3.8, radius2=2.4, depth=14.0, matrix=mat_gp_rgrip)
    mat_dpad = Matrix.Translation(Vector((-6.0, -25.0, 15.5)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_dpad @ Matrix.Diagonal((4.0, 1.2, 4.0, 1)))
    mat_btns = Matrix.Translation(Vector((6.0, -25.0, 15.5)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.2, matrix=mat_btns)

    tower_offsets = [(-28.0, -22.0), (-28.0, 22.0), (28.0, -22.0), (28.0, 22.0)]
    for tx, ty in tower_offsets:
        mat_tow = Matrix.Translation(Vector((tx, ty, 11.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=3.2, radius2=2.4, depth=22.0, matrix=mat_tow)
        mat_bhead = Matrix.Translation(Vector((tx, ty, 23.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_bhead @ Matrix.Diagonal((4.2, 4.2, 3.0, 1)))

    for f in bm.faces:
        center = f.calc_center_median()
        if center.y < -23.0 and center.z > 13.0 and abs(center.x) < 8.0:
            f.material_index = 2
        elif abs(center.x) < 8.0 and center.y > -10.0 and center.z > 4.2:
            f.material_index = 3
        elif center.z > 22.0:
            f.material_index = 3
        elif center.y < -23.0 and center.z > 8.0:
            f.material_index = 1
        elif center.z > 3.0 and math.sqrt(center.x**2 + center.y**2) < 33.0:
            f.material_index = 1
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_district_05_photography_terrace(cols, mats, bvh):
    """
    District 05: Photography Terrace at (-310, -290).
    A vintage celestial Camera Observatory & Waterfall Viewing Deck.
    - Tiered stone foundation cantilevered out over the southwestern cliff edge.
    - Stylized vintage brass camera body with cylindrical body, knurled dials, and shutter buttons.
    - Front glowing blue celestial aperture lens pointing south towards the waterfall chasm.
    - Upper hexagonal viewfinder turret with brass astronomical telescope / astrolabe.
    - Flanking stone & gold photo exhibition frames / pergolas.
    """
    pos_x, pos_y = -310.0, -290.0
    ground_z = 62.0

    mesh = bpy.data.meshes.new("Arch_Dist_05_Photography_Terrace")
    obj = bpy.data.objects.new("Arch_Dist_05_Photography_Terrace", mesh)
    cols["Program_Districts"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_carved"])       # 0
    obj.data.materials.append(mats["vintage_brass"])      # 1
    obj.data.materials.append(mats["tech_dark_alloy"])    # 2
    obj.data.materials.append(mats["tech_glass_blue"])    # 3
    obj.data.materials.append(mats["gold_ceremonial"])    # 4
    obj.data.materials.append(mats["crystal_glow"])       # 5

    bm = bmesh.new()

    # 1. Main Viewing Terrace Plinth (2 tiers of stone)
    mat_plinth1 = Matrix.Translation(Vector((0, 0, 1.2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=32.0, radius2=30.5, depth=2.4, matrix=mat_plinth1)
    mat_plinth2 = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=28.0, radius2=27.0, depth=1.6, matrix=mat_plinth2)

    # 2. Cantilevered Semicircular Observation Deck (Juts out south toward waterfalls: y < 0)
    mat_deck = Matrix.Translation(Vector((0, -14.0, 3.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=22.0, radius2=21.0, depth=1.2, matrix=mat_deck)

    # Brass Balustrade & Railings along perimeter
    for b_idx in range(16):
        b_angle = math.pi + (b_idx / 15.0) * math.pi
        bx = math.cos(b_angle) * 21.0
        by = -14.0 + math.sin(b_angle) * 21.0
        mat_baluster = Matrix.Translation(Vector((bx, by, 5.2)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.4, radius2=0.3, depth=1.8, matrix=mat_baluster)
    
    # 3. Main Camera Body (Stylized Vintage Camera Box/Cylinder at center: x=0, y=6.0)
    mat_cam_body = Matrix.Translation(Vector((0, 6.0, 9.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_cam_body @ Matrix.Diagonal((22.0, 14.0, 10.0, 1)))

    # Brass Top Plate & Shutter Buttons
    mat_top_plate = Matrix.Translation(Vector((0, 6.0, 14.4)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_top_plate @ Matrix.Diagonal((22.6, 14.6, 0.8, 1)))
    mat_shutter = Matrix.Translation(Vector((-7.0, 4.0, 15.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=1.8, radius2=1.6, depth=1.6, matrix=mat_shutter)
    mat_dial = Matrix.Translation(Vector((7.0, 4.0, 15.3)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=2.2, radius2=2.2, depth=1.2, matrix=mat_dial)

    # 4. Front Large Lens Assembly (Facing South toward waterfall chasm: pointing y < 0)
    mat_barrel1 = Matrix.Translation(Vector((0, -2.0, 9.0))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=7.8, radius2=7.2, depth=4.0, matrix=mat_barrel1)
    mat_barrel2 = Matrix.Translation(Vector((0, -4.5, 9.0))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=6.5, radius2=6.0, depth=2.0, matrix=mat_barrel2)
    mat_lens = Matrix.Translation(Vector((0, -5.6, 9.0))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=5.6, radius2=5.0, depth=0.8, matrix=mat_lens)
    mat_lens_core = Matrix.Translation(Vector((0, -5.2, 9.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.6, matrix=mat_lens_core)

    # 5. Upper Viewfinder Observatory Turret
    mat_turret = Matrix.Translation(Vector((0, 7.0, 18.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=4.5, radius2=4.0, depth=6.4, matrix=mat_turret)
    mat_tdome = Matrix.Translation(Vector((0, 7.0, 21.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=4.2, radius2=0.4, depth=2.8, matrix=mat_tdome)
    mat_scope = Matrix.Translation(Vector((0, 7.0, 23.0))) @ Matrix.Rotation(math.radians(30), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.7, radius2=0.4, depth=9.0, matrix=mat_scope)

    # 6. Flanking Memory Frame Pergolas
    for frame_x, frame_sign in [(-18.0, -1), (18.0, 1)]:
        mat_fp1 = Matrix.Translation(Vector((frame_x - 3.0, 4.0, 8.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_fp1 @ Matrix.Diagonal((1.4, 1.4, 10.0, 1)))
        mat_fp2 = Matrix.Translation(Vector((frame_x + 3.0, 4.0, 8.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_fp2 @ Matrix.Diagonal((1.4, 1.4, 10.0, 1)))
        mat_flintel = Matrix.Translation(Vector((frame_x, 4.0, 13.5)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_flintel @ Matrix.Diagonal((8.0, 2.0, 1.4, 1)))
        mat_gold_frame = Matrix.Translation(Vector((frame_x, 4.0, 8.5)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_gold_frame @ Matrix.Diagonal((5.4, 0.6, 7.0, 1)))
        mat_frame_glass = Matrix.Translation(Vector((frame_x, 4.0, 8.5)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_frame_glass @ Matrix.Diagonal((4.6, 0.4, 6.2, 1)))

    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > 21.0 or (abs(c.x) < 3.0 and c.y < -5.0 and 7.0 < c.z < 11.0):
            f.material_index = 5 if c.y < -5.0 else 1
        elif (c.y < -4.8 and 6.0 < c.z < 12.0) or (abs(abs(c.x) - 18.0) < 2.5 and 5.0 < c.z < 12.0):
            f.material_index = 3
        elif (c.y < -1.0 and 6.0 < c.z < 12.0) or c.z > 14.0 or (c.y < -10.0 and 4.0 < c.z < 6.5) or (abs(abs(c.x) - 18.0) < 3.0 and c.z > 12.5):
            f.material_index = 1
        elif 4.0 < c.z <= 14.5 and abs(c.x) < 12.0 and c.y > -1.0:
            f.material_index = 2
        elif abs(abs(c.x) - 18.0) < 3.0 and 5.0 < c.z < 12.5:
            f.material_index = 4
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_district_06_art_culture_studio(cols, mats, bvh):
    """
    District 06: Art & Culture Studio at (-140, -320).
    A flowing sculptural Art Pavilion & Exhibition Plaza.
    - Organic artist-palette terraced stone foundation.
    - Soaring "Flowing Canvas" canopy resembling an artist's brushstroke or parchment curve.
    - Central "Prism of Inspiration" crystal monument in a stepped reflecting pool.
    - Curved open-air exhibition colonnade with stone easels and vibrant art panels.
    """
    pos_x, pos_y = -140.0, -320.0
    ground_z = 52.0

    mesh = bpy.data.meshes.new("Arch_Dist_06_Art_Culture_Studio")
    obj = bpy.data.objects.new("Arch_Dist_06_Art_Culture_Studio", mesh)
    cols["Program_Districts"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_carved"])       # 0
    obj.data.materials.append(mats["art_canvas_white"])   # 1
    obj.data.materials.append(mats["gold_ceremonial"])    # 2
    obj.data.materials.append(mats["tech_glass_blue"])    # 3
    obj.data.materials.append(mats["crystal_glow"])       # 4
    obj.data.materials.append(mats["art_palette_amber"])  # 5
    obj.data.materials.append(mats["art_palette_coral"])  # 6

    bm = bmesh.new()

    # 1. Terraced Stone Foundation
    mat_base1 = Matrix.Translation(Vector((0, 0, 1.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=32.0, radius2=30.0, depth=2.0, matrix=mat_base1)
    mat_base2 = Matrix.Translation(Vector((0, 0, 2.6)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=28.0, radius2=26.5, depth=1.6, matrix=mat_base2)

    # 2. Central Reflecting Pool & "Prism of Inspiration" Monument
    mat_pool = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=11.0, radius2=10.5, depth=0.8, matrix=mat_pool)
    mat_water = Matrix.Translation(Vector((0, 0, 3.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=9.8, radius2=9.8, depth=0.4, matrix=mat_water)

    mat_prism_base = Matrix.Translation(Vector((0, 0, 6.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=3.5, radius2=3.0, depth=4.0, matrix=mat_prism_base)
    mat_prism_crystal = Matrix.Translation(Vector((0, 0, 11.0))) @ Matrix.Rotation(math.radians(45), 4, 'Z')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=4.2, radius2=0.2, depth=7.5, matrix=mat_prism_crystal)

    for rib in range(12):
        r_angle = (rib / 12.0) * math.pi * 2.0
        rx = math.cos(r_angle) * 5.2
        ry = math.sin(r_angle) * 5.2
        rz = 5.0 + rib * 0.7
        mat_rib = Matrix.Translation(Vector((rx, ry, rz))) @ Matrix.Rotation(r_angle, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_rib @ Matrix.Diagonal((1.2, 0.4, 1.4, 1)))

    # 3. The Sculptural "Flowing Canvas" Canopy
    pillar_locs = [
        (-18.0, -8.0, 11.0), (-12.0, 8.0, 14.0),
        (-2.0, 16.0, 17.0), (12.0, 12.0, 18.0),
        (18.0, -4.0, 14.0), (10.0, -14.0, 10.0)
    ]
    for px, py, ph in pillar_locs:
        mat_pil = Matrix.Translation(Vector((px, py, ph / 2.0 + 2.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.7, radius2=0.5, depth=ph, matrix=mat_pil)
        mat_pcap = Matrix.Translation(Vector((px, py, ph + 2.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat_pcap)

    for seg in range(10):
        t = seg / 9.0
        angle = -math.pi * 0.4 + t * math.pi * 1.2
        rad = 18.0 + math.sin(t * math.pi) * 6.0
        rx = math.cos(angle) * rad
        ry = math.sin(angle) * rad
        rz = 12.0 + math.sin(t * math.pi) * 8.0
        mat_shell = Matrix.Translation(Vector((rx, ry, rz))) @ Matrix.Rotation(angle + math.pi/2, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_shell @ Matrix.Diagonal((8.5, 4.0, 0.8, 1)))

    # 4. Semicircular Exhibition Colonnade with Artist Easels
    for e_idx in range(5):
        e_angle = math.pi * 0.2 + (e_idx / 4.0) * math.pi * 0.6
        ex = math.cos(e_angle) * 24.0
        ey = math.sin(e_angle) * 24.0
        mat_ebase = Matrix.Translation(Vector((ex, ey, 4.2)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_ebase @ Matrix.Diagonal((3.0, 1.2, 2.0, 1)))
        mat_eboard = Matrix.Translation(Vector((ex, ey, 6.5))) @ Matrix.Rotation(e_angle, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_eboard @ Matrix.Diagonal((2.8, 0.3, 3.2, 1)))

    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > 8.0 and math.sqrt(c.x**2 + c.y**2) < 5.5:
            f.material_index = 4
        elif c.z < 4.0 and math.sqrt(c.x**2 + c.y**2) < 10.2:
            f.material_index = 3
        elif c.z > 11.0 and math.sqrt(c.x**2 + c.y**2) > 6.0:
            f.material_index = 1
        elif 4.0 < c.z < 9.0 and math.sqrt(c.x**2 + c.y**2) > 20.0:
            if c.x < -10.0:
                f.material_index = 5
            elif c.x > 10.0:
                f.material_index = 6
            else:
                f.material_index = 2
        elif any(math.sqrt((c.x - px)**2 + (c.y - py)**2) < 1.5 for px, py, _ in pillar_locs):
            f.material_index = 2
        elif math.sqrt(c.x**2 + c.y**2) < 7.0 and 4.0 < c.z < 10.0:
            f.material_index = 2
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def build_district_07_dance_arena(cols, mats, bvh):
    """
    District 07: Dance Arena at (180, -300).
    A high-energy Open-Air Amphitheatre & Holographic Dance Dome.
    - Sunk-tiered stone colosseum amphitheatre seating bowl.
    - Elevated circular dance stage finished in polished obsidian with glowing concentric neon rings (magenta & cyan).
    - Soaring interlocking "Celestial Dance Ribbon" arches curving up to 26m height with emissive edge lights.
    - 4 Perimeter audio/light beacon pylons.
    """
    pos_x, pos_y = 180.0, -300.0
    ground_z = 58.0

    mesh = bpy.data.meshes.new("Arch_Dist_07_Dance_Arena")
    obj = bpy.data.objects.new("Arch_Dist_07_Dance_Arena", mesh)
    cols["Program_Districts"].objects.link(obj)
    obj.location = Vector((pos_x, pos_y, ground_z))

    obj.data.materials.append(mats["stone_carved"])         # 0
    obj.data.materials.append(mats["dance_stage_black"])    # 1
    obj.data.materials.append(mats["dance_neon_magenta"])   # 2
    obj.data.materials.append(mats["tech_neon_cyan"])       # 3
    obj.data.materials.append(mats["gold_ceremonial"])      # 4
    obj.data.materials.append(mats["crystal_glow"])         # 5

    bm = bmesh.new()

    # 1. Outer Colosseum Retaining Wall
    mat_outer = Matrix.Translation(Vector((0, 0, 3.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=38.0, radius2=36.5, depth=7.0, matrix=mat_outer)

    # 2. Tiered Concentric Amphitheatre Seating
    for tier in range(4):
        t_rad = 34.0 - tier * 4.5
        t_h = 2.5 + tier * 1.4
        mat_tier = Matrix.Translation(Vector((0, 2.0, t_h)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=t_rad, radius2=t_rad - 1.2, depth=1.6, matrix=mat_tier)

    # 3. Elevated Circular Dance Stage
    mat_stage = Matrix.Translation(Vector((0, 0, 3.2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=16.0, radius2=15.5, depth=2.4, matrix=mat_stage)

    # Polished Obsidian Dance Floor Disc
    mat_floor = Matrix.Translation(Vector((0, 0, 4.5)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=15.0, radius2=15.0, depth=0.4, matrix=mat_floor)

    # Outer Magenta Neon Pulse Ring on Stage
    mat_ring_magenta = Matrix.Translation(Vector((0, 0, 4.75)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=12.5, radius2=11.5, depth=0.15, matrix=mat_ring_magenta)

    # Inner Cyan Neon Core Disc on Stage
    mat_ring_cyan = Matrix.Translation(Vector((0, 0, 4.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=6.0, radius2=5.2, depth=0.15, matrix=mat_ring_cyan)

    # 4. The "Celestial Dance Ribbons" (Twin sweeping arches over the stage)
    for a_idx in range(16):
        t = a_idx / 15.0
        angle = t * math.pi
        ax = -18.0 + t * 36.0
        ay = -math.sin(angle) * 8.0
        az = 4.0 + math.sin(angle) * 22.0
        mat_arch1 = Matrix.Translation(Vector((ax, ay, az))) @ Matrix.Rotation(math.radians(-15 + t * 30), 4, 'Y')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_arch1 @ Matrix.Diagonal((2.2, 1.4, 2.8, 1)))

    for a_idx in range(16):
        t = a_idx / 15.0
        angle = t * math.pi
        ax = 18.0 - t * 36.0
        ay = math.sin(angle) * 8.0
        az = 4.0 + math.sin(angle) * 22.0
        mat_arch2 = Matrix.Translation(Vector((ax, ay, az))) @ Matrix.Rotation(math.radians(15 - t * 30), 4, 'Y')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_arch2 @ Matrix.Diagonal((2.2, 1.4, 2.8, 1)))

    # Floating Holographic Audio Crystal Orb at Apex (Z=26.0)
    mat_apex_orb = Matrix.Translation(Vector((0, 0, 26.5)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.5, matrix=mat_apex_orb)

    # 5. Four Perimeter Sound / Light Beacon Pylons
    pylon_positions = [(-26.0, -18.0), (-26.0, 18.0), (26.0, -18.0), (26.0, 18.0)]
    for px, py in pylon_positions:
        mat_pyl = Matrix.Translation(Vector((px, py, 10.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=2.2, radius2=1.4, depth=18.0, matrix=mat_pyl)
        mat_blantern = Matrix.Translation(Vector((px, py, 19.8)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_blantern @ Matrix.Diagonal((3.0, 3.0, 2.4, 1)))
        mat_bcrystal = Matrix.Translation(Vector((px, py, 21.6)))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=4, radius1=1.6, radius2=0.2, depth=2.4, matrix=mat_bcrystal)

    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > 25.0:
            f.material_index = 5
        elif (4.6 < c.z < 4.9 and 10.5 < math.sqrt(c.x**2 + c.y**2) < 13.0) or (c.z > 21.0 and any(math.sqrt((c.x - px)**2 + (c.y - py)**2) < 2.0 for px, py in pylon_positions)):
            f.material_index = 2
        elif 4.6 < c.z < 4.9 and math.sqrt(c.x**2 + c.y**2) < 6.5:
            f.material_index = 3
        elif c.z > 5.0 and abs(math.sqrt(c.x**2 + c.y**2) - 18.0) < 12.0 and (abs(c.x) < 18.0 and abs(c.y) < 12.0):
            f.material_index = 4
        elif 4.0 <= c.z <= 4.7 and math.sqrt(c.x**2 + c.y**2) < 15.2:
            f.material_index = 1
        elif any(math.sqrt((c.x - px)**2 + (c.y - py)**2) < 2.5 for px, py in pylon_positions):
            f.material_index = 1
        else:
            f.material_index = 0

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

def preserve_remaining_district_markers(cols, mats, bvh):
    remaining_districts = [
        ("08_Music_Zone_Amphitheatre", (270, 80), 38, 24, "music"),
        ("09_Theatre_Hall", (350, -60), 32, 28, "dance"),
        ("10_ASTRA_Memories_Gallery", (340, -320), 26, 32, "celestial"),
        ("11_Festival_Experiences_Altar", (420, -400), 24, 28, "celestial"),
        ("12_Best_Manager_Crucible", (-130, 260), 28, 24, "management"),
        ("13_Business_Quiz_Forum", (130, 260), 28, 24, "management"),
        ("14_Scavenger_Hunt_Base", (-60, 150), 24, 18, "management"),
        ("15_Reel_Media_Studio", (240, -180), 26, 22, "arts"),
    ]

    for name, (px, py), radius, height, mat_key in remaining_districts:
        gz = get_ground_z(bvh, px, py, default_z=30.0)

        mesh = bpy.data.meshes.new(f"Blockout_{name}")
        obj = bpy.data.objects.new(f"Blockout_{name}", mesh)
        cols["Program_Districts"].objects.link(obj)
        obj.data.materials.append(mats[mat_key])

        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=24,
            radius1=radius,
            radius2=radius * 0.88,
            depth=height,
            matrix=Matrix.Translation(Vector((0, 0, height / 2.0)))
        )
        bm.to_mesh(mesh)
        bm.free()
        obj.location = Vector((px, py, gz))

def create_camera_markers(cols, bvh):
    def add_marker(name, pos, target=None):
        empty = bpy.data.objects.new(name, None)
        empty.empty_display_type = 'PLAIN_AXES'
        empty.empty_display_size = 15.0
        empty.location = Vector(pos)
        cols["Cameras"].objects.link(empty)
        if target:
            target_empty = bpy.data.objects.new(f"{name.replace('cam_pos', 'cam_target')}", None)
            target_empty.empty_display_type = 'SPHERE'
            target_empty.empty_display_size = 10.0
            target_empty.location = Vector(target)
            cols["Cameras"].objects.link(target_empty)

    stages = [
        ("cam_pos_stage1_reveal", (0.0, -1150.0, 620.0), (0.0, 0.0, 80.0)),
        ("cam_pos_stage2_approach", (0.0, -820.0, 260.0), (0.0, -320.0, 50.0)),
        ("cam_pos_stage3_entrance", (0.0, -640.0, 48.0), (0.0, -510.0, 32.0)),
        ("cam_pos_stage4_plaza", (0.0, -180.0, 98.0), (0.0, -80.0, 74.0)),
        ("cam_pos_stage5_canyon", (-80.0, 40.0, 118.0), (20.0, 140.0, 98.0)),
        ("cam_pos_stage6_citadel", (0.0, 230.0, 280.0), (0.0, 380.0, 265.0)),
    ]
    for s_name, s_pos, s_tgt in stages:
        add_marker(s_name, s_pos, s_tgt)

    zone_data = [
        ("zone_01_gateway", 0.0, -540.0, 28.0),
        ("zone_02_plaza", 0.0, -80.0, 74.0),
        ("zone_03_coding", -240.0, 80.0, 142.0),
        ("zone_04_gaming", -320.0, -70.0, 120.0),
        ("zone_05_photography", -310.0, -290.0, 65.0),
        ("zone_06_art_culture", -140.0, -320.0, 55.0),
        ("zone_07_dance", 180.0, -300.0, 60.0),
        ("zone_08_music", 270.0, 80.0, 125.0),
        ("zone_09_theatre", 350.0, -60.0, 118.0),
        ("zone_10_memories", 340.0, -320.0, 45.0),
        ("zone_11_festival", 420.0, -400.0, 35.0),
        ("zone_12_best_manager", -130.0, 260.0, 126.0),
        ("zone_13_business_quiz", 130.0, 260.0, 138.0),
        ("zone_14_scavenger_hunt", -60.0, 150.0, 105.0),
        ("zone_15_reel_media", 240.0, -180.0, 75.0),
        ("zone_16_celestial_stage", 0.0, 380.0, 220.0),
    ]

    for z_name, zx, zy, target_z in zone_data:
        cam_x = zx * 1.15 if abs(zx) > 10 else zx
        cam_y = zy - 55.0
        cam_z = target_z + 32.0
        add_marker(f"cam_pos_{z_name}", (cam_x, cam_y, cam_z), (zx, zy, target_z))

def setup_lighting_and_renders(cols):
    sun_data = bpy.data.lights.new("Sun_Sunrise", type='SUN')
    sun_data.energy = 5.2
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new("Sun_Sunrise", sun_data)
    cols["Lighting"].objects.link(sun_obj)
    sun_obj.location = Vector((0, -200, 450))
    sun_obj.rotation_euler = Euler((math.radians(45), math.radians(20), math.radians(-45)))

    fill_data = bpy.data.lights.new("Sky_Fill", type='SUN')
    fill_data.energy = 2.4
    fill_data.color = (0.65, 0.85, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    cols["Lighting"].objects.link(fill_obj)
    fill_obj.location = Vector((0, 200, 450))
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
            "name": "Astra_World_Overview",
            "pos": Vector((0, -1100, 620)),
            "target": Vector((0, -50, 80)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_world_overview.png"
        },
        {
            "name": "Astra_Plaza_Inspection",
            "pos": Vector((-45, -170, 105)),
            "target": Vector((0, -80, 72)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_plaza_cleared.png"
        },
        {
            "name": "Astra_Dist_05_Photography_Terrace",
            "pos": Vector((-260, -350, 92)),
            "target": Vector((-310, -290, 72)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_photography_terrace.png"
        },
        {
            "name": "Astra_Dist_06_Art_Culture_Studio",
            "pos": Vector((-95, -375, 78)),
            "target": Vector((-140, -320, 60)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_art_culture_studio.png"
        },
        {
            "name": "Astra_Dist_07_Dance_Arena",
            "pos": Vector((130, -360, 88)),
            "target": Vector((180, -300, 68)),
            "path": r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_dance_arena.png"
        }
    ]

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720

    cam_data = bpy.data.cameras.new("Render_Camera")
    cam_data.lens = 28
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Render_Camera", cam_data)
    cols["Cameras"].objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    for v in views:
        cam_obj.location = v["pos"]
        direction = v["target"] - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.render.filepath = v["path"]
        try:
            bpy.ops.render.render(write_still=True)
            print(f"Rendered: {v['path']}")
        except Exception as e:
            print(f"Error rendering {v['name']}: {e}")

    # Set initial camera for saved file to Overview view
    cam_obj.location = views[0]["pos"]
    direction = views[0]["target"] - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def configure_viewport_for_user():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.clip_start = 1.0
                        space.clip_end = 10000.0
                        space.shading.type = 'SOLID'
                        space.shading.color_type = 'MATERIAL'
                        r3d = space.region_3d
                        r3d.view_perspective = 'CAMERA'
                        r3d.view_distance = 1200.0
                        r3d.view_location = Vector((0.0, -100.0, 100.0))

def main():
    print("=== Executing 100% Cleared Terrace ASTRA World Build ===")
    cols = reset_scene()
    mats = create_materials()

    terrain_obj, bvh = build_natural_terrain(cols, mats)
    print("Terrain generated with 95m wide level terrace clearings.")

    build_river_system_and_waterfalls(cols, mats, bvh)
    print("Rivers and waterfalls grounded.")

    build_stone_bridges_and_pathways(cols, mats, bvh)
    print("Bridges anchored to riverbanks.")

    build_dense_forests(cols, mats, bvh)
    print("Forests placed on terrain surface outside clearings.")

    build_main_entrance_gateway(cols, mats, bvh)
    build_central_grand_plaza_and_fountain(cols, mats, bvh)
    build_celestial_summit_citadel(cols, mats, bvh)
    print("Main landmarks built.")

    build_district_03_coding_pavilion(cols, mats, bvh)
    build_district_04_gaming_arena(cols, mats, bvh)
    print("Districts 03 & 04 built.")

    build_district_05_photography_terrace(cols, mats, bvh)
    build_district_06_art_culture_studio(cols, mats, bvh)
    build_district_07_dance_arena(cols, mats, bvh)
    print("Districts 05, 06 & 07 (Batch 2) built.")

    preserve_remaining_district_markers(cols, mats, bvh)
    print("Remaining district placeholders preserved.")

    create_camera_markers(cols, bvh)
    print("Camera Markers generated.")

    setup_lighting_and_renders(cols)
    configure_viewport_for_user()

    save_targets = [
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_floating_world.blend",
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase5_batch2_architecture.blend",
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase5_batch1_architecture.blend",
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_main_architecture.blend",
    ]
    for b_path in save_targets:
        bpy.ops.wm.save_as_mainfile(filepath=b_path)
        print(f"Saved blend file: {b_path}")

    glb_targets = [
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_floating_world.glb",
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase5_batch2_architecture.glb",
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase5_batch1_architecture.glb",
        r"c:\Users\admin\Documents\ASTRA FEST\public\models\phase4_main_architecture.glb",
    ]
    for g_path in glb_targets:
        bpy.ops.export_scene.gltf(
            filepath=g_path,
            export_format='GLB',
            use_selection=False,
            export_materials='EXPORT',
            export_yup=True,
            export_extras=True,
            export_cameras=True
        )
        print(f"Exported GLB: {g_path}")

    print("=== Execution Finished Successfully ===")

if __name__ == "__main__":
    main()
