import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from app import app as flask_app  # noqa: E402


def test_health():
    client = flask_app.test_client()
    assert client.get("/health").status_code == 200


def test_tokenize_returns_masked_pan():
    client = flask_app.test_client()
    resp = client.post("/v1/tokenize", json={"pan": "4111111111111111"})
    assert resp.status_code == 201
    assert resp.get_json()["masked"].endswith("1111")
    assert "4111111111111111" not in resp.get_data(as_text=True)
