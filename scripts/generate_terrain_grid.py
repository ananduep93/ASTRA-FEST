import bpy, mathutils, json

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
road = bpy.data.objects.get("Central_Avenue_And_Bridges")

# Collect all vertices in Three.js coordinates (X, Y_height, Z_depth)
# Blender (x, y, z) -> Three.js (x, z, -y)
all_ground = []
for o in [terrain, road]:
    if o and o.type == 'MESH':
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            all_ground.append((w.x, w.z, -w.y))

print(f"Total ground vertices: {len(all_ground)}")

# Let's create an efficient 2D spatial elevation grid (XZ bounding box)
min_x = -500.0
max_x = 500.0
min_z = -450.0
max_z = 600.0
cell_size = 20.0 # 20x20 units grid cells

cols = int((max_x - min_x) / cell_size) + 1
rows = int((max_z - min_z) / cell_size) + 1

# Max elevation in each cell
grid = [[-999.0 for _ in range(cols)] for _ in range(rows)]

for x, y, z in all_ground:
    if min_x <= x <= max_x and min_z <= z <= max_z:
        c = int((x - min_x) / cell_size)
        r = int((z - min_z) / cell_size)
        if 0 <= c < cols and 0 <= r < rows:
            if y > grid[r][c]:
                grid[r][c] = round(y, 1)

# Fill empty cells with neighboring averages or default
default_ground = 25.0
for r in range(rows):
    for c in range(cols):
        if grid[r][c] == -999.0:
            grid[r][c] = default_ground

grid_data = {
    "minX": min_x,
    "maxX": max_x,
    "minZ": min_z,
    "maxZ": max_z,
    "cellSize": cell_size,
    "cols": cols,
    "rows": rows,
    "elevations": grid
}

with open("src/components/world-above-clouds/terrain-elevation-data.json", "w") as f:
    json.dump(grid_data, f)

print(f"Terrain grid saved: {rows}x{cols} cells. File size: {len(json.dumps(grid_data))} bytes")
