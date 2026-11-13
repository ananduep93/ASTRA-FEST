import bpy, mathutils, math

# Open the master blend file
filepath = "public/models/astra_concept_master.blend"
bpy.ops.wm.open_mainfile(filepath=filepath)

print("=== BUILDING CONNECTED ROADS & BRIDGES OVER WATER ===")

# Existing materials
mat_stone = bpy.data.materials.get("M_Stone_Carved_White")
mat_gold = bpy.data.materials.get("M_Gold_Ceremonial")
mat_roof = bpy.data.materials.get("M_Roof_Slate_Blue")

if not mat_stone:
    mat_stone = bpy.data.materials.new("M_Stone_Carved_White")
if not mat_gold:
    mat_gold = bpy.data.materials.new("M_Gold_Ceremonial")
if not mat_roof:
    mat_roof = bpy.data.materials.new("M_Roof_Slate_Blue")

road_obj = bpy.data.objects.get("Central_Avenue_And_Bridges")

# Helper to create a stone arch bridge
# In Blender coordinates: Three.js (x, y, z) corresponds to Blender (x, -z, y)
# So Three.js X = Blender X, Three.js Y = Blender Z, Three.js Z = -Blender Y
def to_blender(x, y, z):
    return mathutils.Vector((x, -z, y))

def create_stone_arch_bridge(name, start_3d, end_3d, width=10.0, arch_height=3.5, num_segments=16):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    
    obj.data.materials.append(mat_stone)
    obj.data.materials.append(mat_gold)
    obj.data.materials.append(mat_roof)
    
    verts = []
    faces = []
    mat_indices = []
    
    p0 = mathutils.Vector(start_3d)
    p1 = mathutils.Vector(end_3d)
    direction = (p1 - p0).normalized()
    total_len = (p1 - p0).length
    
    # Perpendicular vector in horizontal XZ plane
    up = mathutils.Vector((0, 1, 0)) # Three.js up
    right = direction.cross(up).normalized()
    if right.length < 0.1:
        right = mathutils.Vector((1, 0, 0))
    half_w = width * 0.5
    
    # Build arch curve points
    for i in range(num_segments + 1):
        t = i / num_segments
        # Arch elevation profile: sin arch curve
        arch_lift = math.sin(t * math.pi) * arch_height
        center_pt = p0.lerp(p1, t) + mathutils.Vector((0, arch_lift, 0))
        
        # Deck top left & right
        tl = center_pt - right * half_w
        tr = center_pt + right * half_w
        # Deck bottom left & right (stone thickness 1.8 units)
        bl = tl - mathutils.Vector((0, 1.8, 0))
        br = tr - mathutils.Vector((0, 1.8, 0))
        # Parapet left & right (stone railing 1.2 units above deck)
        pl = tl + mathutils.Vector((0, 1.2, 0))
        pr = tr + mathutils.Vector((0, 1.2, 0))
        
        # Convert all to Blender coords
        v_tl = to_blender(tl.x, tl.y, tl.z)
        v_tr = to_blender(tr.x, tr.y, tr.z)
        v_bl = to_blender(bl.x, bl.y, bl.z)
        v_br = to_blender(br.x, br.y, br.z)
        v_pl = to_blender(pl.x, pl.y, pl.z)
        v_pr = to_blender(pr.x, pr.y, pr.z)
        
        base_idx = len(verts)
        verts.extend([v_tl, v_tr, v_bl, v_br, v_pl, v_pr])
        
        if i > 0:
            prev_idx = base_idx - 6
            # Deck road surface (tl, tr)
            faces.append((prev_idx + 0, prev_idx + 1, base_idx + 1, base_idx + 0))
            mat_indices.append(0) # M_Stone_Carved_White
            
            # Left parapet outer & top
            faces.append((prev_idx + 4, prev_idx + 0, base_idx + 0, base_idx + 4))
            mat_indices.append(1) # M_Gold_Ceremonial top/trim
            
            # Right parapet outer & top
            faces.append((prev_idx + 1, prev_idx + 5, base_idx + 5, base_idx + 1))
            mat_indices.append(1) # M_Gold_Ceremonial top/trim
            
            # Under-arch bottom surface
            faces.append((prev_idx + 2, base_idx + 2, base_idx + 3, prev_idx + 3))
            mat_indices.append(2) # M_Roof_Slate_Blue
            
            # Side faces (thickness)
            faces.append((prev_idx + 0, prev_idx + 2, base_idx + 2, base_idx + 0))
            mat_indices.append(0)
            faces.append((prev_idx + 3, prev_idx + 1, base_idx + 1, base_idx + 3))
            mat_indices.append(0)
            
    mesh.from_pydata(verts, [], faces)
    for idx, f in enumerate(mesh.polygons):
        if idx < len(mat_indices):
            f.material_index = mat_indices[idx]
    mesh.update()
    
    # Add support pillars dipping into the river bed
    for frac in [0.35, 0.65]:
        pillar_pt = p0.lerp(p1, frac)
        arch_lift = math.sin(frac * math.pi) * arch_height
        py = pillar_pt.y + arch_lift - 1.8
        
        for side in [-1, 1]:
            px = pillar_pt.x + right.x * (half_w - 0.8) * side
            pz = pillar_pt.z + right.z * (half_w - 0.8) * side
            # Pillar cylinder
            bpy.ops.mesh.primitive_cylinder_add(
                radius=1.5,
                depth=18.0,
                location=to_blender(px, py - 9.0, pz)
            )
            pillar = bpy.context.active_object
            pillar.name = f"{name}_Pillar"
            pillar.data.materials.append(mat_stone)
            
    return obj

# ---------------------------------------------------------------------------
# 1. CENTRAL GRAND BRIDGE ACROSS RIVER BASIN
# ---------------------------------------------------------------------------
# Spans from Z=145 down to Z=95 into Central Grand Plaza, width 14
b_center = create_stone_arch_bridge(
    "Bridge_Central_River_Grand",
    start_3d=(0.0, 58.0, 148.0),
    end_3d=(0.0, 71.0, 92.0),
    width=14.0,
    arch_height=4.0,
    num_segments=18
)
print("Built Central Grand River Bridge!")

# ---------------------------------------------------------------------------
# 2. WEST STONE BRIDGE ACROSS WESTERN MOUNTAIN STREAM
# ---------------------------------------------------------------------------
# Spans X=-62 to X=-112 at Z=252, carrying road to Art Studio & Photo Terrace
b_west = create_stone_arch_bridge(
    "Bridge_West_River_Arch",
    start_3d=(-58.0, 58.0, 252.0),
    end_3d=(-115.0, 64.0, 252.0),
    width=10.0,
    arch_height=3.5,
    num_segments=16
)
print("Built West River Arch Bridge!")

# ---------------------------------------------------------------------------
# 3. EAST STONE BRIDGE ACROSS EASTERN MOUNTAIN STREAM
# ---------------------------------------------------------------------------
# Spans X=58 to X=115 at Z=252, carrying road to Dance Arena & Memories Hall
b_east = create_stone_arch_bridge(
    "Bridge_East_River_Arch",
    start_3d=(58.0, 58.0, 252.0),
    end_3d=(115.0, 64.0, 252.0),
    width=10.0,
    arch_height=3.5,
    num_segments=16
)
print("Built East River Arch Bridge!")

# ---------------------------------------------------------------------------
# 4. CONNECTING STONE ROADS TO EVERY BUILDING
# ---------------------------------------------------------------------------
def create_paved_road_strip(name, waypoints_3d, width=8.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_stone)
    obj.data.materials.append(mat_roof)
    
    verts = []
    faces = []
    half_w = width * 0.5
    
    for i in range(len(waypoints_3d)):
        pt = mathutils.Vector(waypoints_3d[i])
        if i < len(waypoints_3d) - 1:
            nxt = mathutils.Vector(waypoints_3d[i + 1])
            fwd = (nxt - pt).normalized()
        else:
            prev = mathutils.Vector(waypoints_3d[i - 1])
            fwd = (pt - prev).normalized()
            
        up = mathutils.Vector((0, 1, 0))
        right = fwd.cross(up).normalized()
        
        left_pt = pt - right * half_w
        right_pt = pt + right * half_w
        
        vl = to_blender(left_pt.x, left_pt.y + 0.3, left_pt.z)
        vr = to_blender(right_pt.x, right_pt.y + 0.3, right_pt.z)
        
        base_idx = len(verts)
        verts.extend([vl, vr])
        
        if i > 0:
            prev_idx = base_idx - 2
            faces.append((prev_idx + 0, prev_idx + 1, base_idx + 1, base_idx + 0))
            
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    return obj

# 4A. Grand Plaza Central Boulevard (connects Central Bridge to Plaza Center & Monolith)
r_plaza = create_paved_road_strip(
    "Road_Grand_Plaza_Boulevard",
    [
        (0.0, 71.0, 92.0),
        (0.0, 71.5, 75.0),
        (0.0, 72.0, 60.0),
        (0.0, 72.0, 45.0),
        (0.0, 72.5, 30.0),
    ],
    width=16.0
)

# 4B. Northwest Mountain Road (from Plaza to West Ridge, Gaming, Tech, Amphitheatre)
r_nw = create_paved_road_strip(
    "Road_Northwest_Highland_Circuit",
    [
        (0.0, 72.0, 45.0),
        (-60.0, 76.0, 30.0),
        (-140.0, 85.0, 10.0),
        (-210.0, 98.0, 0.0),
        (-280.0, 95.0, -20.0),    # Prog 04 RJ Hunt
        (-300.0, 110.0, -45.0),   # Prog 05 BGMI E-Sports
        (-270.0, 125.0, -120.0),
        (-220.0, 135.0, -185.0),  # Prog 12 Tech Coding
        (-200.0, 143.0, -245.0),  # Prog 02 Corporate Walk Amphitheatre
    ],
    width=9.0
)

# 4C. Northeast Mountain Road (from Plaza to Reel Making, Theatre Hall, Mini Militia, Music)
r_ne = create_paved_road_strip(
    "Road_Northeast_Highland_Circuit",
    [
        (0.0, 72.0, 45.0),
        (60.0, 76.0, 30.0),
        (140.0, 85.0, 10.0),
        (210.0, 98.0, 0.0),
        (280.0, 95.0, -20.0),    # Prog 14 Reel Making
        (320.0, 105.0, -85.0),   # Theatre Hall
        (250.0, 120.0, -120.0),
        (200.0, 125.0, -155.0),  # Music Zone
        (170.0, 120.0, -145.0),  # Prog 15 Mini Militia
    ],
    width=9.0
)

# 4D. Northern Mountain Stairway to Celestial Summit Citadel
r_summit = create_paved_road_strip(
    "Road_Summit_Celestial_Stairway",
    [
        (0.0, 72.5, 30.0),
        (0.0, 85.0, -30.0),
        (0.0, 115.0, -100.0),
        (0.0, 155.0, -180.0),
        (0.0, 195.0, -270.0),
        (0.0, 225.0, -350.0),   # Prog 10 Best Manager Summit Citadel
    ],
    width=12.0
)

print("All roads, bridges, and mountain circuits successfully constructed!")

# Save the updated .blend file
bpy.ops.wm.save_as_mainfile(filepath=filepath)
print(f"Saved updated blend file: {filepath}")

# Export updated GLB with Draco compression
glb_out = "public/models/astra_concept_master.glb"
bpy.ops.export_scene.gltf(
    filepath=glb_out,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=7,
)
print(f"Successfully exported updated master GLB with bridges: {glb_out}")
