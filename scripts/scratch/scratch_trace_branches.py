import bpy

obj = bpy.data.objects.get("Central_Avenue_And_Bridges")
mesh = obj.data

# Let's inspect the connected components or main branches by polygon centers
branch_faces = []
for p in mesh.polygons:
    c = p.center
    # In Three.js: X=c.x, Y=c.z, Z=-c.y
    branch_faces.append((c.x, c.z, -c.y))

# Let's see all unique regions/landmarks where pathways lead
print(f"Sample polygon centers along path:")
# Main south avenue (X around 0, Z from 550 down to 100)
south_avenue = sorted([p for p in branch_faces if abs(p[0]) < 8 and 100 <= p[2] <= 550], key=lambda p: -p[2])
print(f"South Avenue centerline points ({len(south_avenue)} polys):")
for p in south_avenue[::len(south_avenue)//8 or 1]:
    print(f"  Pos: X={p[0]:6.1f}, Y={p[1]:5.1f}, Z={p[2]:6.1f}")

# South-West Branch (Z around 220 to 300, X from 0 to -350)
sw_branch = sorted([p for p in branch_faces if p[0] < -10 and 200 <= p[2] <= 320], key=lambda p: -p[0])
print(f"\nSouth-West Branch points ({len(sw_branch)} polys):")
for p in sw_branch[::len(sw_branch)//6 or 1]:
    print(f"  Pos: X={p[0]:6.1f}, Y={p[1]:5.1f}, Z={p[2]:6.1f}")

# South-East Branch (Z around 200 to 300, X from 0 to +400)
se_branch = sorted([p for p in branch_faces if p[0] > 10 and 200 <= p[2] <= 320], key=lambda p: p[0])
print(f"\nSouth-East Branch points ({len(se_branch)} polys):")
for p in se_branch[::len(se_branch)//6 or 1]:
    print(f"  Pos: X={p[0]:6.1f}, Y={p[1]:5.1f}, Z={p[2]:6.1f}")
