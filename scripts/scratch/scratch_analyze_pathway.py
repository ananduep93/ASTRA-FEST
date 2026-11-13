import bpy
import mathutils

obj = bpy.data.objects.get("Central_Avenue_And_Bridges")
mesh = obj.data

print(f"Total vertices in Central_Avenue_And_Bridges: {len(mesh.vertices)}")
print(f"Total polygons in Central_Avenue_And_Bridges: {len(mesh.polygons)}")

# Let's inspect vertex clusters by Y coordinate (Blender Y goes from south to north)
# Remember: In Three.js, Three_Z = -Blender_Y, Three_Y = Blender_Z, Three_X = Blender_X
y_coords = [v.co.y for v in mesh.vertices]
print(f"Blender Y range: min={min(y_coords):.1f}, max={max(y_coords):.1f}")
# In Three.js: min Z is -max(y_coords), max Z is -min(y_coords)
print(f"Three.js Z range: min={-max(y_coords):.1f}, max={-min(y_coords):.1f}")

# Group vertices by Y slices to understand the pathway sections
slices = [-550, -450, -350, -250, -150, -50, 50, 150, 250, 350]
for i in range(len(slices)-1):
    y_min, y_max = slices[i], slices[i+1]
    verts_in_slice = [v for v in mesh.vertices if y_min <= v.co.y < y_max]
    if verts_in_slice:
        avg_x = sum(v.co.x for v in verts_in_slice) / len(verts_in_slice)
        avg_z = sum(v.co.z for v in verts_in_slice) / len(verts_in_slice)
        x_min = min(v.co.x for v in verts_in_slice)
        x_max = max(v.co.x for v in verts_in_slice)
        print(f"Slice Y [{y_min:4d} to {y_max:4d}] (Three.js Z [{-y_max:4d} to {-y_min:4d}]): {len(verts_in_slice):3d} verts | X range: [{x_min:6.1f}, {x_max:6.1f}], avg_height Z={avg_z:5.1f}")
