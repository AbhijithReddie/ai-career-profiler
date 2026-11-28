"""
Export the cartoon drawings (frontend/art.py) as SVG files for the React app.
Run again after changing art.py or adding careers:  python export_art.py   (from the web folder)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "frontend"))
import art  # noqa: E402

careers = json.loads((HERE.parent / "backend" / "data" / "careers.json").read_text())["careers"]
out = HERE / "public" / "art"
(out / "careers").mkdir(parents=True, exist_ok=True)
(out / "questions").mkdir(parents=True, exist_ok=True)

for career in careers:
    (out / "careers" / f"{career['id']}.svg").write_text(art.career_svg(career["id"], career["category"]))
for question_id, scene in art.SCENES.items():
    (out / "questions" / f"{question_id}.svg").write_text(art.svg(400, 240, scene()))

print(f"{len(careers)} career pictures, {len(art.SCENES)} question scenes")
print("Question ids with scenes (update SCENES in src/App.jsx if this changed):", sorted(art.SCENES))
