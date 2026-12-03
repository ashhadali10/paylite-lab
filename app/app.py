import hashlib

from flask import Flask, jsonify, request

app = Flask(__name__)
_vault = {}  # token -> masked PAN. In-memory, lab only.


def _mask(pan: str) -> str:
    return "*" * (len(pan) - 4) + pan[-4:]


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/v1/tokenize")
def tokenize():
    body = request.get_json(silent=True) or {}
    pan = str(body.get("pan", "")).replace(" ", "")
    if not pan.isdigit() or not (12 <= len(pan) <= 19):
        return jsonify(error="invalid pan"), 400
    token = "tok_" + hashlib.md5(pan.encode()).hexdigest()[:16]
    _vault[token] = _mask(pan)
    return jsonify(token=token, masked=_mask(pan)), 201


@app.get("/v1/tokens/<token>")
def lookup(token):
    masked = _vault.get(token)
    if masked is None:
        return jsonify(error="not found"), 404
    return jsonify(token=token, masked=masked)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
