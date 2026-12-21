"""Exercise the upstream crane storyboard without uploading or rendering."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
up = Path(sys.argv[1]).resolve()
src = up / "examples/crane"
skill = root / "build/ink-in-motion-jimeng"
original = up / "skills/ink-in-motion"
allowed = {"SKILL.md", "agents/openai.yaml", "references/production.md", "scripts/task.py"}
for path in original.rglob("*"):
    name = path.relative_to(original)
    if path.is_file() and name.as_posix() not in allowed and "__pycache__" not in name.parts:
        assert path.read_bytes() == (skill / name).read_bytes(), name


def check(model, name, *args):
    subprocess.run([sys.executable, "-X", "utf8", skill / "scripts/task.py", model,
                    name, src / (name + ".txt"), *args, "--dry-run"], check=True)


plan = json.loads((src / "plan.json").read_text(encoding="utf8"))
assert sum(s["seconds"] for s in plan["shots"]) == plan["seconds"] == 45
for i in range(len(plan["frames"])):
    check("gpt", f"k{i}")
for i, s in enumerate(plan["shots"]):
    for model in ("happywan", "seedance"):
        check(model, f"v{i}", "--first", src / f"k{s['first']}.jpg",
              "--last", src / f"k{s['last']}.jpg", "--seconds", str(s["seconds"]))
print("45s OK")
