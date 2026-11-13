import bpy

for name in ["Arch_Main_Entrance_Gateway", "Arch_Art_Culture_Studio"]:
    obj = bpy.data.objects.get(name)
    if obj:
        print(f"\nObject: {name}")
        print(f"  Loc: {obj.location[:]}")
        print(f"  Dim: {obj.dimensions[:]}")
        # Three.js coords: (obj.location.x, obj.location.z, -obj.location.y)
        print(f"  Three.js Center: ({obj.location.x:.1f}, {obj.location.z:.1f}, {-obj.location.y:.1f})")
