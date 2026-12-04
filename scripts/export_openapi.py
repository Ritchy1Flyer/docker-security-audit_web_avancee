"""Export the FastAPI OpenAPI schema to docs/openapi.yaml and docs/openapi.json."""

import json
from pathlib import Path

import yaml

from app.main import app


def main() -> None:
    schema = app.openapi()
    docs_dir = Path(__file__).resolve().parent.parent / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    (docs_dir / "openapi.json").write_text(json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8")
    (docs_dir / "openapi.yaml").write_text(
        yaml.safe_dump(schema, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    print(f"OpenAPI exported to {docs_dir / 'openapi.yaml'} and {docs_dir / 'openapi.json'}")


if __name__ == "__main__":
    main()
