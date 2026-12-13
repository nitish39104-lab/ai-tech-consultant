import json
import re
import sys
from pathlib import Path

name, transcript_file = sys.argv[1], sys.argv[2]
KEYS = re.compile(
    r"deadline|budget|rupees|spend|\bbefore\b|ready by|need it by|need everything by|"
    r"by the end|\bmove\b|\bmoved\b|not fixed|january|february|march|april|june|july|"
    r"august|september|october|november|december|diwali", re.I)

lines = Path(transcript_file).read_text(encoding="utf-8", errors="replace").splitlines()
found = []
for line in lines:
    if line.lower().startswith("client:"):
        text = line.split(":", 1)[1].strip()
        if KEYS.search(text) and text not in found:
            found.append(text)

data_file = Path(f"data/{name}.json")
data = json.loads(data_file.read_text(encoding="utf-8"))
data["constraints"] = found
data_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

bullets = "".join(f"- {t}\n" for t in found)
for file in (Path("data") / name / "proposal.md", Path("data") / name / "scope.md"):
    if file.exists():
        text = file.read_text(encoding="utf-8")
        text = re.sub(r"## Constraints you mentioned\n(?:- .*\n)*",
                      lambda m: "## Constraints you mentioned\n" + bullets, text)
        file.write_text(text, encoding="utf-8")
print("Constraints found:", *found, sep="\n- ")
