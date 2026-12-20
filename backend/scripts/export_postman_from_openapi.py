#!/usr/bin/env python3
"""Собрать/обогатить docs/postman-collection.json из backend/docs/openapi.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OPENAPI_PATH = REPO_ROOT / "backend" / "docs" / "openapi.json"
COLLECTION_PATH = REPO_ROOT / "docs" / "postman-collection.json"
SKELETON_FOLDER = "openapi-skeleton"

HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete", "head", "options"})


def _repo_base_url() -> str:
    return "{{base_url}}"


def _path_to_postman_url(openapi_path: str) -> str:
    """OpenAPI path → Postman URL с переменными org_id."""
    path = openapi_path
    if not path.startswith("/"):
        path = "/" + path
    # FastAPI often documents without /api/v1 prefix in paths — normalize
    if path.startswith("/api/v1"):
        suffix = path[len("/api/v1") :]
    else:
        suffix = path
    suffix = re.sub(r"\{org_id\}", "{{org_id}}", suffix)
    suffix = re.sub(r"\{([^}]+)\}", r"{{\1}}", suffix)
    return _repo_base_url() + suffix


def _folder_key(openapi_path: str) -> str:
    path = openapi_path
    if path.startswith("/api/v1/"):
        path = path[len("/api/v1/") :]
    elif path.startswith("/api/v1"):
        path = path[len("/api/v1") :].lstrip("/")
    parts = [p for p in path.split("/") if p and not p.startswith("{")]
    if not parts:
        return "root"
    if parts[0] == "orgs" and len(parts) >= 2:
        return f"orgs/{parts[1]}" if parts[1] != "{org_id}" else "orgs"
    return parts[0]


def _request_name(method: str, openapi_path: str, operation: dict) -> str:
    summary = (operation.get("summary") or operation.get("operationId") or "").strip()
    if summary:
        return f"{method.upper()} {summary}"[:120]
    return f"{method.upper()} {openapi_path}"[:120]


def _make_request(method: str, openapi_path: str, operation: dict) -> dict:
    url = _path_to_postman_url(openapi_path)
    req: dict = {"method": method.upper(), "url": url}
    if method in ("post", "put", "patch"):
        req["header"] = [{"key": "Content-Type", "value": "application/json"}]
        req["body"] = {"mode": "raw", "raw": "{}"}
    desc = operation.get("description")
    if desc:
        req["description"] = desc[:500]
    return req


def _build_skeleton_items(openapi: dict) -> list[dict]:
    by_folder: dict[str, list[dict]] = {}
    for path, path_item in sorted(openapi.get("paths", {}).items()):
        for method, operation in path_item.items():
            if method not in HTTP_METHODS or not isinstance(operation, dict):
                continue
            key = _folder_key(path)
            item = {
                "name": _request_name(method, path, operation),
                "request": _make_request(method, path, operation),
            }
            by_folder.setdefault(key, []).append(item)

    folders: list[dict] = []
    for folder_name in sorted(by_folder.keys()):
        folders.append({"name": folder_name, "item": by_folder[folder_name]})
    return folders


def _load_collection() -> dict:
    if COLLECTION_PATH.is_file():
        return json.loads(COLLECTION_PATH.read_text(encoding="utf-8"))
    return {
        "info": {
            "name": "Working Security API (skeleton)",
            "description": "Импорт в Postman. Скелет из OpenAPI + ручные папки.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [
            {"key": "base_url", "value": "http://localhost:8000/api/v1"},
            {"key": "jwt", "value": ""},
            {"key": "org_id", "value": ""},
        ],
        "auth": {
            "type": "bearer",
            "bearer": [{"key": "token", "value": "{{jwt}}", "type": "string"}],
        },
        "item": [],
    }


def _merge_skeleton(collection: dict, skeleton_folders: list[dict]) -> None:
    items: list = collection.setdefault("item", [])
    items[:] = [f for f in items if f.get("name") != SKELETON_FOLDER]
    items.append(
        {
            "name": SKELETON_FOLDER,
            "description": (
                "Автоген из backend/docs/openapi.json "
                "(scripts/export_postman_from_openapi.py). Не редактировать вручную."
            ),
            "item": skeleton_folders,
        }
    )


def main() -> None:
    if not OPENAPI_PATH.is_file():
        raise SystemExit(f"OpenAPI not found: {OPENAPI_PATH}. Run scripts/export_openapi.py first.")

    openapi = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    skeleton = _build_skeleton_items(openapi)
    collection = _load_collection()
    _merge_skeleton(collection, skeleton)

    COLLECTION_PATH.parent.mkdir(parents=True, exist_ok=True)
    COLLECTION_PATH.write_text(
        json.dumps(collection, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    n_ops = sum(len(f["item"]) for f in skeleton)
    print(
        f"Wrote {COLLECTION_PATH} ({n_ops} requests in {len(skeleton)} folders under {SKELETON_FOLDER!r})"
    )


if __name__ == "__main__":
    main()
