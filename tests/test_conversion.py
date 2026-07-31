import respx
from httpx import Response

from app.config import settings


@respx.mock
def test_convert_currency(client):
    respx.get(f"{settings.exchange_api_base_url}/USD").mock(
        return_value=Response(200, json={"result": "success", "rates": {"EUR": 0.9}})
    )

    response = client.post(
        "/convert", json={"from_currency": "USD", "to_currency": "EUR", "amount": 10}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["rate"] == 0.9
    assert data["converted_amount"] == 9.0


@respx.mock
def test_convert_same_currency_skips_api_call(client):
    response = client.post(
        "/convert", json={"from_currency": "USD", "to_currency": "USD", "amount": 5}
    )

    assert response.status_code == 200
    assert response.json()["converted_amount"] == 5.0


@respx.mock
def test_convert_unsupported_currency_returns_400(client):
    respx.get(f"{settings.exchange_api_base_url}/USD").mock(
        return_value=Response(200, json={"result": "success", "rates": {"EUR": 0.9}})
    )

    response = client.post(
        "/convert", json={"from_currency": "USD", "to_currency": "XYZ", "amount": 5}
    )

    assert response.status_code == 400


@respx.mock
def test_history_returns_previous_conversions(client):
    respx.get(f"{settings.exchange_api_base_url}/USD").mock(
        return_value=Response(200, json={"result": "success", "rates": {"EUR": 0.9}})
    )
    client.post("/convert", json={"from_currency": "USD", "to_currency": "EUR", "amount": 10})

    response = client.get("/history")

    assert response.status_code == 200
    history = response.json()
    assert len(history) == 1
    assert history[0]["from_currency"] == "USD"
    assert history[0]["to_currency"] == "EUR"
