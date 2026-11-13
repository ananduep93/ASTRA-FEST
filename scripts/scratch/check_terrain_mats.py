import bpy

terrain = bpy.data.objects.get("Concept_Continent_Mesh")
print("Terrain materials:", [m.name for m in terrain.data.materials if m])

# Count faces per material index
mat_counts = {}
for p in terrain.data.polygons:
    mat_counts[p.material_index] = mat_counts.get(p.material_index, 0) + 1

for idx, count in mat_counts.items():
    mat_name = terrain.data.materials[idx].name if idx < len(terrain.data.materials) else "None"
    print(f"Material index {idx} ({mat_name}): {count} faces")
