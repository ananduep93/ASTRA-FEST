import bpy

print("=== COLLECTIONS AND OBJECTS ===")
for col in bpy.data.collections:
    print(f"Collection: {col.name} ({len(col.objects)} objects)")
    for o in col.objects:
        print(f"  - {o.name} [type={o.type}, loc=({o.location.x:.1f}, {o.location.y:.1f}, {o.location.z:.1f})]")

orphan_objs = [o for o in bpy.data.objects if not o.users_collection]
if orphan_objs:
    print(f"Orphan objects ({len(orphan_objs)}):", [o.name for o in orphan_objs])

print("\n=== MATERIALS LIST ===")
for m in bpy.data.materials:
    print(f"Material: {m.name}")
