import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    project_root = Path.cwd()
    source_file = project_root.parent / "练习" / "政策文件.txt"
    if not source_file.exists():
        raise FileNotFoundError(f"Source file not found: {source_file}")

    payload_path = project_root / "eval" / "eval_cases_policy12.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))

    client = TestClient(app)

    with source_file.open("rb") as f:
        upload_resp = client.post(
            "/api/v1/textbook/upload",
            files={"file": (source_file.name, f, "text/plain")},
        )
    upload_resp.raise_for_status()

    index_req = {
        "parsed_filename": "政策文件.parsed.txt",
        "reset_collection": True,
        "chunk_size": 200,
        "chunk_overlap": 50,
    }
    idx_resp = client.post("/api/v1/textbook/index/build", json=index_req)
    idx_resp.raise_for_status()

    collection_name = idx_resp.json().get("collection_name")
    payload["collection_name"] = collection_name

    eval_resp = client.post("/api/v1/textbook/eval/run", json=payload)
    eval_resp.raise_for_status()
    result = eval_resp.json()

    print("source_file:", str(source_file))
    print("collection_name:", result.get("collection_name"))
    print("total_cases:", result.get("total_cases"))
    print("retrieval_hit_rate:", result.get("retrieval_hit_rate"))
    print("answer_hit_rate:", result.get("answer_hit_rate"))


if __name__ == "__main__":
    main()
