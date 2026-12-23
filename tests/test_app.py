from app.app import app


def test_health_reports_service_status():
    assert app.test_client().get("/health").get_json() == {"status": "ok"}


def test_receipt_returns_the_approved_synthetic_fields():
    response = app.test_client().get("/v1/receipts/demo")
    assert response.status_code == 200
    assert response.get_json() == {
        "receipt_id": "demo-018", "total_minor": 1250, "currency": "PKR", "issued_at": "2026-12-23",
    }


def test_unknown_receipt_is_not_available():
    assert app.test_client().get("/v1/receipts/other").status_code == 404
