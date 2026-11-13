import re

with open('src/components/world-above-clouds/venues-config.ts') as f:
    content = f.read()

# Match entries with id, name, category, programId
pattern = r'id:\s*"([^"]+)",\s*name:\s*"([^"]+)",\s*category:\s*"([^"]+)",(?:\s*programId:\s*"([^"]+)",)?'
matches = re.findall(pattern, content)
for m in matches:
    print(f"id={m[0]:10} | name={m[1]:25} | cat={m[2]:15} | progId={m[3]}")
