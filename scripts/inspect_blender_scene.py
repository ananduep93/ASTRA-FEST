import bpy

bpy.ops.wm.open_mainfile(filepath=r"c:\Users\admin\Documents\ASTRA FEST\public\models\astra_concept_master.blend")

print("=== COLLECTIONS AND OBJECT COUNTS ===")
for col in bpy.data.collections:
    print(f"Collection: {col.name} ({len(col.objects)} objects)")
    if len(col.objects) <= 25:
        for obj in col.objects:
            print(f"  - {obj.name} (type: {obj.type}, data: {obj.data.name if obj.data else None})")

print("\n=== TOTAL OBJECTS:", len(bpy.data.objects))
print("=== TOTAL MESHES:", len(bpy.data.meshes))
print("=== TOTAL MATERIALS:", len(bpy.data.materials))
