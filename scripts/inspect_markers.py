import re

with open("scripts/build_exact_astra_concept_world.py", "r", encoding="utf-8") as f:
    text = f.read()

markers = re.findall(r'"(cam_[^"]+)"', text)
print(f"Total markers in build script: {len(markers)}")
for m in markers[:20]:
    print(" ", m)
