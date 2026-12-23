"""PayLite demo receipt service for local training."""

from flask import Flask, jsonify

app = Flask(__name__)

DEMO_RECEIPT = {
    "receipt_id": "demo-018",
    "total_minor": 1250,
    "currency": "PKR",
    "issued_at": "2026-12-23",
}


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/v1/receipts/demo")
def demo_receipt():
    return jsonify(DEMO_RECEIPT)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=False)
