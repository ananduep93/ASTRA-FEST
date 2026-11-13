import re

with open("src/data/events.mock.ts", "r", encoding="utf-8") as f:
    text = f.read()

pattern = r'id:\s*"(prog-\d+)",\s*slug:\s*"([^"]+)",\s*number:\s*"([^"]+)",\s*name:\s*"([^"]+)"'
matches = re.findall(pattern, text)
print(f"Found {len(matches)} programs:")
for mid, slug, num, name in matches:
    print(f"  {num} | {mid} | {slug} | {name}")
