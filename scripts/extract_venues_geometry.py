import bpy, mathutils, json

# Mapping of programs to architecture objects or Dest empties
prog_mapping = [
    { "id": "prog-01", "name": "Scavenger Hunt", "arch": "Arch_Main_Entrance_Gateway", "dest": "Dest_Prog01_ScavengerHunt" },
    { "id": "prog-08", "name": "Face Painting", "arch": "Arch_Art_Culture_Studio", "dest": "Dest_Prog08_FacePainting" },
    { "id": "prog-11", "name": "Logo Design", "arch": "Arch_Art_Culture_Studio", "dest": "Dest_Prog11_LogoDesign" },
    { "id": "prog-03", "name": "Spot Photography", "arch": "Arch_Photography_Terrace", "dest": "Dest_Prog03_Photography" },
    { "id": "prog-04", "name": "RJ Hunt", "arch": "Arch_Gaming_Arena", "dest": "Dest_Prog04_RJHunt" },
    { "id": "prog-05", "name": "BGMI E-Sports", "arch": "Arch_Gaming_Arena", "dest": "Dest_Prog05_Esports" },
    { "id": "prog-12", "name": "Coding Competition", "arch": "Arch_Tech_Coding", "dest": "Dest_Prog12_Coding" },
    { "id": "prog-02", "name": "Corporate Walk", "arch": "Arch_Theatre_Hall", "dest": "Dest_Prog02_CorporateWalk" },
    { "id": "prog-15", "name": "Mini Militia", "arch": "Arch_Music_Zone", "dest": "Dest_Prog15_MiniMilitia" },
    { "id": "prog-14", "name": "Reel Making", "arch": "Arch_Theatre_Hall", "dest": "Dest_Prog14_ReelMaking" },
    { "id": "prog-13", "name": "Business Quiz", "arch": "Arch_Astra_Memories", "dest": "Dest_Prog13_BusinessQuiz" },
    { "id": "prog-07", "name": "Theme Dance", "arch": "Arch_Dance_Arena", "dest": "Dest_Prog07_ThemeDance" },
    { "id": "prog-06", "name": "Fashion Show (Group)", "arch": "Arch_Central_Grand_Plaza", "dest": "Dest_Prog06_FashionGroup" },
    { "id": "prog-09", "name": "Fashion Show (Single)", "arch": "Arch_Central_Grand_Plaza", "dest": "Dest_Prog09_FashionSingle" },
    { "id": "prog-16", "name": "Astra Conclave", "arch": "Arch_Central_Grand_Plaza", "dest": "Dest_Prog16_GrandInauguration" },
    { "id": "prog-10", "name": "Best Manager", "arch": "Arch_Celestial_Summit_Citadel", "dest": "Dest_Prog10_BestManager" },
]

results = []
for p in prog_mapping:
    arch = bpy.data.objects.get(p["arch"])
    dest = bpy.data.objects.get(p["dest"])
    
    # Building center in Three.js coordinates
    if arch and arch.type == 'MESH':
        bbox = [arch.matrix_world @ v.co for v in arch.data.vertices]
        min_x = min(v.x for v in bbox)
        max_x = max(v.x for v in bbox)
        min_y = min(v.y for v in bbox)
        max_y = max(v.y for v in bbox)
        min_z = min(v.z for v in bbox)
        max_z = max(v.z for v in bbox)
        center_x = (min_x + max_x) / 2.0
        center_y = (min_z + max_z) / 2.0 # Three.js Y
        center_z = -(min_y + max_y) / 2.0 # Three.js Z
        radius = max((max_x - min_x), (max_y - min_y), (max_z - min_z)) / 2.0
    elif dest:
        center_x = dest.location.x
        center_y = dest.location.z
        center_z = -dest.location.y
        radius = 25.0
    else:
        continue

    # Dest empty pos
    dest_pos = [round(dest.location.x, 1), round(dest.location.z, 1), round(-dest.location.y, 1)] if dest else [center_x, center_y, center_z]
    
    results.append({
        "id": p["id"],
        "name": p["name"],
        "center": [round(center_x, 1), round(center_y, 1), round(center_z, 1)],
        "dest": dest_pos,
        "archRadius": round(radius, 1),
    })

print("Generated venue coordinates:")
print(json.dumps(results, indent=2))

with open("scripts/venues_geometry.json", "w") as f:
    json.dump(results, f, indent=2)
