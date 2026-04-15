import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    payload_path = Path("eval/eval_cases_demo15.json")
    if not payload_path.exists():
        raise FileNotFoundError(f"Payload file not found: {payload_path}")

    payload = json.loads(payload_path.read_text(encoding="utf-8"))

    client = TestClient(app)

    # Ensure index exists and is fresh for reproducible evaluation.
    index_req = {
        "parsed_filename": "demo_textbook.parsed.txt",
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

    print("collection_name:", result.get("collection_name"))
    print("total_cases:", result.get("total_cases"))
    print("retrieval_hit_rate:", result.get("retrieval_hit_rate"))
    print("answer_hit_rate:", result.get("answer_hit_rate"))


if __name__ == "__main__":
    main()
