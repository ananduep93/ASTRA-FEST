import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler

def set_bsdf(mat, base_color=(0.8, 0.8, 0.8, 1.0), roughness=0.5, metallic=0.0, emission=None, emission_strength=1.0, transmission=0.0):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if not bsdf:
        return
    
    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = base_color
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

def make_cylinder(bm, radius, depth, segments=32, matrix=None):
    if matrix:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius, radius2=radius, depth=depth, matrix=matrix)
    else:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius, radius2=radius, depth=depth)

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in bpy.data.collections:
        bpy.data.collections.remove(c)
    master_col = bpy.data.collections.new("ASTRA_World")
    bpy.context.scene.collection.children.link(master_col)
    return master_col

def create_materials():
    mat_grass = bpy.data.materials.new(name="M_Grass")
    set_bsdf(mat_grass, base_color=(0.18, 0.48, 0.16, 1.0), roughness=0.85)

    mat_grass_upper = bpy.data.materials.new(name="M_Grass_Upper")
    set_bsdf(mat_grass_upper, base_color=(0.24, 0.55, 0.20, 1.0), roughness=0.8)

    mat_rock = bpy.data.materials.new(name="M_Rock")
    set_bsdf(mat_rock, base_color=(0.38, 0.32, 0.27, 1.0), roughness=0.95, metallic=0.05)

    mat_stone = bpy.data.materials.new(name="M_Stone")
    set_bsdf(mat_stone, base_color=(0.72, 0.69, 0.62, 1.0), roughness=0.65)

    mat_water = bpy.data.materials.new(name="M_Water")
    set_bsdf(mat_water, base_color=(0.0, 0.72, 0.85, 0.8), roughness=0.1, transmission=0.85)

    mat_cyan_glow = bpy.data.materials.new(name="M_Cyan_Glow")
    set_bsdf(mat_cyan_glow, base_color=(0.0, 0.9, 1.0, 1.0), roughness=0.2, metallic=0.5,
             emission=(0.0, 0.9, 1.0, 1.0), emission_strength=4.5)

    mat_glass = bpy.data.materials.new(name="M_Glass")
    set_bsdf(mat_glass, base_color=(0.3, 0.75, 0.9, 0.6), roughness=0.15, transmission=0.7)

    mat_metal = bpy.data.materials.new(name="M_Metal_Dark")
    set_bsdf(mat_metal, base_color=(0.12, 0.14, 0.18, 1.0), roughness=0.35, metallic=0.85)

    mat_canopy = bpy.data.materials.new(name="M_Canopy")
    set_bsdf(mat_canopy, base_color=(0.95, 0.96, 0.98, 1.0), roughness=0.6)

    mat_wood = bpy.data.materials.new(name="M_Wood")
    set_bsdf(mat_wood, base_color=(0.28, 0.18, 0.11, 1.0), roughness=0.9)

    mat_pine = bpy.data.materials.new(name="M_Pine")
    set_bsdf(mat_pine, base_color=(0.10, 0.32, 0.14, 1.0), roughness=0.85)

    return {
        "grass": mat_grass,
        "grass_upper": mat_grass_upper,
        "rock": mat_rock,
        "stone": mat_stone,
        "water": mat_water,
        "cyan_glow": mat_cyan_glow,
        "glass": mat_glass,
        "metal": mat_metal,
        "canopy": mat_canopy,
        "wood": mat_wood,
        "pine": mat_pine
    }

def build_main_island_base(col, mats):
    mesh = bpy.data.meshes.new("MainIsland_Terrain")
    obj = bpy.data.objects.new("MainIsland_Terrain", mesh)
    col.objects.link(obj)

    obj.data.materials.append(mats["grass"])       # 0
    obj.data.materials.append(mats["rock"])        # 1
    obj.data.materials.append(mats["grass_upper"]) # 2
    obj.data.materials.append(mats["stone"])       # 3

    bm = bmesh.new()

    num_rings = 28
    segments = 64
    max_radius = 58.0

    def river_carve(x, y):
        t = (y + 55.0) / 90.0
        t = max(0.0, min(1.0, t))
        center_x = 12.0 - 22.0 * t + 8.0 * math.sin(t * math.pi * 2.5)
        dist = abs(x - center_x)
        width = 7.5 + 3.0 * (1.0 - t)
        if dist < width:
            return math.cos((dist / width) * (math.pi / 2.0)) * 4.0
        return 0.0

    def plateau_elevation(x, y):
        dx = (x - (-24.0)) / 22.0
        dy = (y - 18.0) / 20.0
        d = math.sqrt(dx*dx + dy*dy)
        if d < 1.0:
            elev = (1.0 - d) * 12.0
            return math.floor(elev / 3.0) * 3.0 + 3.0
        return 0.0

    vert_rings = []
    v_center = bm.verts.new(Vector((0, 0, 1.5 + plateau_elevation(0, 0) - river_carve(0, 0))))
    vert_rings.append([v_center])

    for r_idx in range(1, num_rings + 1):
        r_base = (r_idx / num_rings) * max_radius
        ring_verts = []
        for s in range(segments):
            angle = (s / segments) * 2.0 * math.pi
            wobble = (math.sin(angle * 3.0) * 3.5 + 
                      math.sin(angle * 7.0 + 1.2) * 2.0 + 
                      math.cos(angle * 5.0) * 2.8)
            r = r_base + wobble * (r_base / max_radius)
            x = math.cos(angle) * r
            y = math.sin(angle) * r

            z = math.sin(x * 0.07) * 1.8 + math.cos(y * 0.06) * 2.0
            z += plateau_elevation(x, y)
            z -= river_carve(x, y)

            if r_idx == num_rings:
                z -= 1.2

            v = bm.verts.new(Vector((x, y, z)))
            ring_verts.append(v)
        vert_rings.append(ring_verts)

    for s in range(segments):
        s_next = (s + 1) % segments
        f = bm.faces.new((v_center, vert_rings[1][s], vert_rings[1][s_next]))
        f.material_index = 0

    for r_idx in range(1, num_rings):
        inner = vert_rings[r_idx]
        outer = vert_rings[r_idx + 1]
        for s in range(segments):
            s_next = (s + 1) % segments
            f1 = bm.faces.new((inner[s], outer[s], outer[s_next]))
            f2 = bm.faces.new((inner[s], outer[s_next], inner[s_next]))
            avg_x = (inner[s].co.x + outer[s].co.x) / 2.0
            avg_y = (inner[s].co.y + outer[s].co.y) / 2.0
            if plateau_elevation(avg_x, avg_y) > 3.0:
                f1.material_index = 2
                f2.material_index = 2
            else:
                f1.material_index = 0

    perimeter = vert_rings[-1]
    levels = [
        (-8.0, 0.88),
        (-18.0, 0.65),
        (-30.0, 0.38),
        (-44.0, 0.12)
    ]
    prev_level = perimeter
    for lvl_idx, (z_depth, scale) in enumerate(levels):
        current_level = []
        for s, p_vert in enumerate(perimeter):
            angle = (s / segments) * 2.0 * math.pi
            crag = (math.sin(angle * 9.0 + lvl_idx) * 3.2 + 
                    math.cos(angle * 13.0) * 2.0)
            x = p_vert.co.x * scale + math.cos(angle) * crag
            y = p_vert.co.y * scale + math.sin(angle) * crag + (lvl_idx * 2.0)
            z = z_depth + math.sin(s * 0.9) * 2.2
            v = bm.verts.new(Vector((x, y, z)))
            current_level.append(v)

        for s in range(segments):
            s_next = (s + 1) % segments
            f1 = bm.faces.new((prev_level[s], current_level[s], current_level[s_next]))
            f2 = bm.faces.new((prev_level[s], current_level[s_next], prev_level[s_next]))
            f1.material_index = 1
            f2.material_index = 1
        prev_level = current_level

    v_tip = bm.verts.new(Vector((1.0, 6.0, -50.0)))
    for s in range(segments):
        s_next = (s + 1) % segments
        f = bm.faces.new((prev_level[s], v_tip, prev_level[s_next]))
        f.material_index = 1

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_river_and_waterfalls(col, mats):
    mesh = bpy.data.meshes.new("River_And_Waterfall")
    obj = bpy.data.objects.new("River_And_Waterfall", mesh)
    col.objects.link(obj)
    obj.data.materials.append(mats["water"])

    bm = bmesh.new()
    steps = 40
    width = 4.8

    river_pts = []
    for i in range(steps + 1):
        t = i / steps
        y = 35.0 - (90.0 * t)
        interp_t = (y + 55.0) / 90.0
        center_x = 12.0 - 22.0 * interp_t + 8.0 * math.sin(interp_t * math.pi * 2.5)
        z = 6.2 * interp_t - 1.2
        river_pts.append(Vector((center_x, y, z)))

    left_v = []
    right_v = []
    for pt in river_pts:
        left_v.append(bm.verts.new(Vector((pt.x - width, pt.y, pt.z))))
        right_v.append(bm.verts.new(Vector((pt.x + width, pt.y, pt.z))))

    for i in range(steps):
        bm.faces.new((left_v[i], right_v[i], right_v[i+1], left_v[i+1]))

    c_left = left_v[-1]
    c_right = right_v[-1]
    fall_steps = 14
    prev_l, prev_r = c_left, c_right
    for j in range(1, fall_steps + 1):
        frac = j / fall_steps
        f_z = c_left.co.z - (frac * 40.0)
        f_y = c_left.co.y - (frac * 6.0)
        f_w = width * (1.0 + frac * 1.8)
        cx = (c_left.co.x + c_right.co.x) / 2.0
        vl = bm.verts.new(Vector((cx - f_w, f_y, f_z)))
        vr = bm.verts.new(Vector((cx + f_w, f_y, f_z)))
        bm.faces.new((prev_l, prev_r, vr, vl))
        prev_l, prev_r = vl, vr

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    return obj

def build_stone_bridges(col, mats):
    bridges_data = [
        (Vector((-5.0, -12.0, 4.8)), math.radians(65)),
        (Vector((5.5, 14.0, 4.2)), math.radians(-42))
    ]

    for idx, (pos, rot_y) in enumerate(bridges_data):
        mesh = bpy.data.meshes.new(f"Stone_Bridge_{idx+1}")
        obj = bpy.data.objects.new(f"Stone_Bridge_{idx+1}", mesh)
        col.objects.link(obj)
        obj.data.materials.append(mats["stone"])

        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((7.0, 14.0, 1.2, 1.0)))
        mat_l = Matrix.Translation(Vector((-3.2, 0, 1.0))) @ Matrix.Diagonal((0.5, 14.0, 0.9, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_l)
        mat_r = Matrix.Translation(Vector((3.2, 0, 1.0))) @ Matrix.Diagonal((0.5, 14.0, 0.9, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)

        bm.to_mesh(mesh)
        bm.free()

        obj.location = pos
        obj.rotation_euler = Euler((0, rot_y, 0))

def build_coding_pavilion(col, mats):
    pav_group = bpy.data.objects.new("Venue_Coding_Pavilion", None)
    col.objects.link(pav_group)
    pav_group.location = Vector((-16.0, -8.0, 5.5))

    # A. Circular Stepped Base
    mesh_base = bpy.data.meshes.new("Coding_Base")
    obj_base = bpy.data.objects.new("Coding_Base", mesh_base)
    col.objects.link(obj_base)
    obj_base.parent = pav_group
    obj_base.data.materials.append(mats["stone"])
    bm = bmesh.new()
    make_cylinder(bm, radius=12.0, depth=1.4, segments=32)
    bm.to_mesh(mesh_base)
    bm.free()

    # B. Cyber Glass Structure
    mesh_glass = bpy.data.meshes.new("Coding_GlassStructure")
    obj_glass = bpy.data.objects.new("Coding_GlassStructure", mesh_glass)
    col.objects.link(obj_glass)
    obj_glass.parent = pav_group
    obj_glass.location = Vector((0, 0, 3.2))
    obj_glass.data.materials.append(mats["glass"])
    bm = bmesh.new()
    make_cylinder(bm, radius=9.0, depth=4.8, segments=28)
    bm.to_mesh(mesh_glass)
    bm.free()

    # C. Sweeping Glowing Cyan Arch Ribs
    for i in range(6):
        angle = (i / 6.0) * math.pi * 2.0
        mesh_rib = bpy.data.meshes.new(f"Coding_Rib_{i}")
        obj_rib = bpy.data.objects.new(f"Coding_Rib_{i}", mesh_rib)
        col.objects.link(obj_rib)
        obj_rib.parent = pav_group
        obj_rib.location = Vector((0, 0, 4.6))
        obj_rib.rotation_euler = Euler((math.pi/2, 0, angle))
        obj_rib.data.materials.append(mats["cyan_glow"])

        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=False, segments=24, radius=9.5)
        bm.to_mesh(mesh_rib)
        bm.free()

    # D. Hovering Holographic Circuit Ring above Roof
    mesh_holo = bpy.data.meshes.new("Coding_HoloRing")
    obj_holo = bpy.data.objects.new("Coding_HoloRing", mesh_holo)
    col.objects.link(obj_holo)
    obj_holo.parent = pav_group
    obj_holo.location = Vector((0, 0, 9.8))
    obj_holo.data.materials.append(mats["cyan_glow"])
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=36, radius=6.8)
    bm.to_mesh(mesh_holo)
    bm.free()

    # E. Modern Dark Metal Entrance Portal
    mesh_portal = bpy.data.meshes.new("Coding_Portal")
    obj_portal = bpy.data.objects.new("Coding_Portal", mesh_portal)
    col.objects.link(obj_portal)
    obj_portal.parent = pav_group
    obj_portal.location = Vector((0, 9.0, 2.5))
    obj_portal.data.materials.append(mats["metal"])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((5.0, 1.5, 4.5, 1.0)))
    bm.to_mesh(mesh_portal)
    bm.free()

def build_gaming_arena(col, mats):
    arena_group = bpy.data.objects.new("Venue_Gaming_Arena", None)
    col.objects.link(arena_group)
    arena_group.location = Vector((24.0, 10.0, 4.2))

    # A. Stepped Base
    mesh_base = bpy.data.meshes.new("Gaming_Base")
    obj_base = bpy.data.objects.new("Gaming_Base", mesh_base)
    col.objects.link(obj_base)
    obj_base.parent = arena_group
    obj_base.data.materials.append(mats["stone"])
    bm = bmesh.new()
    make_cylinder(bm, radius=15.0, depth=1.6, segments=36)
    bm.to_mesh(mesh_base)
    bm.free()

    # B. Geodesic Dome
    mesh_dome = bpy.data.meshes.new("Gaming_Dome")
    obj_dome = bpy.data.objects.new("Gaming_Dome", mesh_dome)
    col.objects.link(obj_dome)
    obj_dome.parent = arena_group
    obj_dome.location = Vector((0, 0, 0.8))
    obj_dome.data.materials.append(mats["glass"])

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=12.5)
    del_verts = [v for v in bm.verts if v.co.z < 0]
    bmesh.ops.delete(bm, geom=del_verts, context='VERTS')
    bm.to_mesh(mesh_dome)
    bm.free()

    # C. Outer Neon Support Ring
    mesh_ring = bpy.data.meshes.new("Gaming_NeonRing")
    obj_ring = bpy.data.objects.new("Gaming_NeonRing", mesh_ring)
    col.objects.link(obj_ring)
    obj_ring.parent = arena_group
    obj_ring.location = Vector((0, 0, 7.5))
    obj_ring.data.materials.append(mats["cyan_glow"])
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=36, radius=10.5)
    bm.to_mesh(mesh_ring)
    bm.free()

    # D. Floating Holographic Dual Gamepads
    mesh_pad = bpy.data.meshes.new("Gaming_HoloController")
    obj_pad = bpy.data.objects.new("Gaming_HoloController", mesh_pad)
    col.objects.link(obj_pad)
    obj_pad.parent = arena_group
    obj_pad.location = Vector((0, 0, 16.0))
    obj_pad.data.materials.append(mats["cyan_glow"])

    bm = bmesh.new()
    mat_pl = Matrix.Translation(Vector((-2.2, 0, 0))) @ Matrix.Diagonal((2.8, 1.4, 0.7, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_pl)
    mat_pr = Matrix.Translation(Vector((2.2, 0, 0))) @ Matrix.Diagonal((2.8, 1.4, 0.7, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_pr)
    bm.to_mesh(mesh_pad)
    bm.free()

def build_dancing_amphitheater(col, mats):
    stage_group = bpy.data.objects.new("Venue_Dancing_Stage", None)
    col.objects.link(stage_group)
    stage_group.location = Vector((-38.0, -24.0, 7.8))

    mesh = bpy.data.meshes.new("Dancing_Terraces")
    obj = bpy.data.objects.new("Dancing_Terraces", mesh)
    col.objects.link(obj)
    obj.parent = stage_group
    obj.data.materials.append(mats["stone"])
    obj.data.materials.append(mats["wood"])
    obj.data.materials.append(mats["canopy"])

    bm = bmesh.new()
    for tier in range(4):
        rad = 11.0 + tier * 2.8
        mat_t = Matrix.Translation(Vector((0, 0, tier * 0.9)))
        make_cylinder(bm, radius=rad, depth=0.8, segments=32, matrix=mat_t)

    mat_s = Matrix.Translation(Vector((0, 5.0, 0.6)))
    make_cylinder(bm, radius=7.0, depth=1.2, segments=24, matrix=mat_s)

    mat_c = Matrix.Translation(Vector((0, 5.0, 6.5)))
    bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=8.0, radius2=1.0, depth=3.5, matrix=mat_c)

    bm.to_mesh(mesh)
    bm.free()

def build_foliage_groves(col, mats):
    tree_coords = [
        (-28, -4, 5.5), (-25, -14, 5.2), (-9, -18, 5.0), (-14, 4, 5.2),
        (-12, -6, 4.5), (-7, 8, 4.6), (12, 10, 4.0),
        (38, 14, 4.0), (34, 2, 4.2), (26, -8, 4.0), (16, 28, 4.2),
        (-46, -12, 5.8), (-42, 8, 6.0), (-32, 24, 6.4),
        (44, -16, 4.5), (42, -30, 4.2), (18, -38, 5.0), (28, -28, 4.8),
    ]

    for idx, (tx, ty, tz) in enumerate(tree_coords):
        mesh = bpy.data.meshes.new(f"Tree_{idx+1}")
        obj = bpy.data.objects.new(f"Tree_{idx+1}", mesh)
        col.objects.link(obj)
        obj.location = Vector((tx, ty, tz))
        obj.data.materials.append(mats["wood"])
        obj.data.materials.append(mats["pine"])

        bm = bmesh.new()
        mat_tr = Matrix.Translation(Vector((0, 0, 1.1)))
        make_cylinder(bm, radius=0.3, depth=2.2, segments=6, matrix=mat_tr)

        for c_idx in range(3):
            c_z = 2.6 + c_idx * 1.4
            c_rad = 2.2 - c_idx * 0.45
            mat_fol = Matrix.Translation(Vector((0, 0, c_z)))
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=7, radius1=c_rad, radius2=0.0, depth=2.4, matrix=mat_fol)

        bm.to_mesh(mesh)
        bm.free()

def build_satellite_islands(col, mats):
    sat_data = [
        ((-95.0, -50.0, -10.0), 16.0, 20.0),
        ((105.0, 45.0, -6.0), 14.0, 18.0),
        ((85.0, -65.0, -14.0), 12.0, 16.0),
    ]

    for idx, (pos, rad, depth) in enumerate(sat_data):
        mesh = bpy.data.meshes.new(f"Satellite_Island_{idx+1}")
        obj = bpy.data.objects.new(f"Satellite_Island_{idx+1}", mesh)
        col.objects.link(obj)
        obj.location = Vector(pos)
        obj.data.materials.append(mats["grass"])
        obj.data.materials.append(mats["rock"])

        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=rad, radius2=1.5, depth=depth)
        for v in bm.verts:
            v.co.z = -v.co.z
            if v.co.z > 0:
                v.co.z *= 0.15
        bm.to_mesh(mesh)
        bm.free()

def setup_camera_and_sun(col, output_png):
    sun_data = bpy.data.lights.new(name="Sun_Sunrise", type='SUN')
    sun_data.energy = 4.5
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new("Sun_Sunrise", sun_data)
    col.objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(45), math.radians(22), math.radians(-50)))

    fill_data = bpy.data.lights.new(name="Sky_Fill", type='SUN')
    fill_data.energy = 1.8
    fill_data.color = (0.65, 0.82, 1.0)
    fill_obj = bpy.data.objects.new("Sky_Fill", fill_data)
    col.objects.link(fill_obj)
    fill_obj.rotation_euler = Euler((math.radians(110), 0, math.radians(45)))

    cam_data = bpy.data.cameras.new("Hero_Camera")
    cam_obj = bpy.data.objects.new("Hero_Camera", cam_data)
    col.objects.link(cam_obj)
    cam_obj.location = Vector((78.0, -96.0, 55.0))
    cam_obj.rotation_euler = Euler((math.radians(60), 0, math.radians(38)))
    bpy.context.scene.camera = cam_obj

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = output_png

    try:
        bpy.ops.render.render(write_still=True)
        print(f"Render saved: {output_png}")
    except Exception as e:
        print(f"Render note: {e}")

def main():
    print("=== Building Full ASTRA 'World Above The Clouds' in Blender ===")
    col = reset_scene()
    mats = create_materials()

    build_main_island_base(col, mats)
    print("Main Island base built.")

    build_river_and_waterfalls(col, mats)
    print("River and waterfall built.")

    build_stone_bridges(col, mats)
    print("Stone bridges built.")

    build_coding_pavilion(col, mats)
    print("Coding Pavilion built.")

    build_gaming_arena(col, mats)
    print("Gaming Arena built.")

    build_dancing_amphitheater(col, mats)
    print("Dancing Amphitheater built.")

    build_foliage_groves(col, mats)
    print("Foliage and groves built.")

    build_satellite_islands(col, mats)
    print("Satellite islands built.")

    preview_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\blender_world_preview.png"
    setup_camera_and_sun(col, preview_path)

    glb_path = r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_floating_world.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_materials='EXPORT',
        export_yup=True
    )
    print(f"SUCCESS: Exported master GLB to: {glb_path}")

if __name__ == "__main__":
    main()
