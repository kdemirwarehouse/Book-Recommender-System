"""Write the OpenAPI schema that the frontend types are generated from."""

import json
from pathlib import Path

from shelfmate.api.app import create_app

target = Path(__file__).parents[1] / "openapi.json"
schema = json.dumps(create_app().openapi(), indent=2, ensure_ascii=False)
target.write_text(schema + "\n", encoding="utf-8", newline="\n")
