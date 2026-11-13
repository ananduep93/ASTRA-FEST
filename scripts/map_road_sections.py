import bpy, mathutils

road = bpy.data.objects.get("Central_Avenue_And_Bridges")
print("Mapping road graph...")

# Extract unique road edges in 3D (Three.js coords: x, z, -y)
verts = [(v.co.x, v.co.z, -v.co.y) for v in road.data.vertices]
edges = [(e.vertices[0], e.vertices[1]) for e in road.data.edges]

# Let's find key road junction nodes and segments
# Main Gateway is at Z ~ 520, X ~ 0
# Causeway runs from Z = 520 to Z = 251.2, X = 0
# At Z = 251.2, X = 0, there is the South Crossroad!
# Branches from South Crossroad:
# Branch SW: goes to (-150, 58, 250) [Art Studio] and continues to (-330, 60, 260) [Photo Terrace]
# Branch SE: goes to (150, 58, 250) [Dance Arena] and continues to (310, 55, 220) [Astra Memories]
# Branch North: continues along Central Avenue across the River Bridge to (0, 71, 60) [Central Grand Plaza]!
# From Central Grand Plaza:
# Branch NW: climbs up towards West Ridge (-280, 93.5, -20) [RJ Hunt] -> (-310, 110, -50) [Gaming Arena] -> (-220, 135, -190) [Coding Pavilion] -> (-200, 143, -250) [Corporate Walk / Amphitheatre]!
# Branch NE: climbs up towards East Ridge (280, 93.5, -20) [Reel Making] -> (330, 105, -90) [Theatre Hall] -> (200, 125, -160) [Music Zone] -> (170, 116.5, -150) [Mini Militia]!
# Branch North: climbs up the grand celestial stairway from (0, 71, 60) to (0, 220, -360) [Summit Citadel]!

print("\n=== VERIFYING ROAD PATHS TO EACH VENUE ===")
# Let's inspect road geometry along each of these sections
sections = [
    ("Main Causeway", [v for v in verts if abs(v[0]) < 15 and 250 <= v[2] <= 550]),
    ("South-West Branch (Art/Photo)", [v for v in verts if v[0] < -20 and v[2] > 180]),
    ("South-East Branch (Dance/Memories)", [v for v in verts if v[0] > 20 and v[2] > 180]),
    ("Grand Plaza & River Bridge", [v for v in verts if abs(v[0]) < 60 and 20 <= v[2] <= 250]),
    ("North-West Highland (Gaming/Tech)", [v for v in verts if v[0] < -50 and -270 <= v[2] <= 20]),
    ("North-East Highland (Music/Theatre)", [v for v in verts if v[0] > 50 and -270 <= v[2] <= 20]),
    ("Summit Ascent", [v for v in verts if abs(v[0]) < 50 and v[2] < -50]),
]

for name, sec_verts in sections:
    if sec_verts:
        xs = [v[0] for v in sec_verts]
        ys = [v[1] for v in sec_verts]
        zs = [v[2] for v in sec_verts]
        print(f"{name:35} | {len(sec_verts):4d} verts | X: [{min(xs):6.1f}, {max(xs):6.1f}] | Y: [{min(ys):5.1f}, {max(ys):5.1f}] | Z: [{min(zs):6.1f}, {max(zs):6.1f}]")
    else:
        print(f"{name:35} | NONE FOUND")
