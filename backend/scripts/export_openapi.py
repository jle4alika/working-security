import json
from pathlib import Path

from api.app import app

out = Path(__file__).resolve().parents[1] / "docs" / "openapi.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=2), encoding="utf-8")
print("Wrote", out)
