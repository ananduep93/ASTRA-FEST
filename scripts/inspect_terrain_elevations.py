import bpy, mathutils

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
road = bpy.data.objects.get("Central_Avenue_And_Bridges")

print(f"Terrain: {terrain.name}, verts: {len(terrain.data.vertices)}")
t_verts = [terrain.matrix_world @ v.co for v in terrain.data.vertices]
three_t = [(v.x, v.z, -v.y) for v in t_verts]

xs = [v[0] for v in three_t]
ys = [v[1] for v in three_t]
zs = [v[2] for v in three_t]
print(f"Terrain X bounds: [{min(xs):.1f}, {max(xs):.1f}]")
print(f"Terrain Y (Elevation) bounds: [{min(ys):.1f}, {max(ys):.1f}]")
print(f"Terrain Z bounds: [{min(zs):.1f}, {max(zs):.1f}]")

# Let's inspect terrain height at different zones
zones = [
    ("Gateway", 0, 520),
    ("Causeway", 0, 350),
    ("Crossroad", 0, 250),
    ("Art Studio", -150, 250),
    ("Photo Terrace", -330, 260),
    ("West Ridge", -280, -20),
    ("Gaming Arena", -310, -50),
    ("Coding Pavilion", -220, -190),
    ("Theatre Hall", 330, -90),
    ("Central Plaza", 0, 60),
    ("Dance Arena", 150, 250),
    ("East Terrace", 310, 220),
    ("East Ridge", 280, -20),
    ("Music Zone", 200, -160),
    ("Amphitheatre", -200, -250),
    ("Summit Citadel", 0, -360),
]

print("\n=== TERRAIN ELEVATION AT ALL PROGRAM ZONES ===")
for name, qx, qz in zones:
    # find closest terrain vertex in XZ
    nearby = [v for v in three_t if (v[0]-qx)**2 + (v[2]-qz)**2 < 40**2]
    if nearby:
        max_elev = max(v[1] for v in nearby)
        avg_elev = sum(v[1] for v in nearby) / len(nearby)
        print(f"{name:20} at XZ=({qx:5.1f}, {qz:5.1f}) -> Max Ground Y = {max_elev:5.1f}, Avg Ground Y = {avg_elev:5.1f}")
    else:
        print(f"{name:20} at XZ=({qx:5.1f}, {qz:5.1f}) -> No nearby terrain")
