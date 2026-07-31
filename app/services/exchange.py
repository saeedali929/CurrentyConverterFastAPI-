import time

import httpx

from app.config import settings


class ExchangeRateError(Exception):
    pass


_cache: dict[str, tuple[float, dict[str, float]]] = {}


def _fetch_rates(base_currency: str) -> dict[str, float]:
    url = f"{settings.exchange_api_base_url}/{base_currency}"
    params = {"apikey": settings.exchange_api_key} if settings.exchange_api_key else {}
    try:
        response = httpx.get(url, params=params, timeout=10.0)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise ExchangeRateError(f"Failed to fetch rates for {base_currency}: {exc}") from exc

    data = response.json()
    if data.get("result") != "success":
        raise ExchangeRateError(f"Exchange rate API error for base {base_currency}")
    return data["rates"]


def get_rates(base_currency: str) -> dict[str, float]:
    now = time.monotonic()
    cached = _cache.get(base_currency)
    if cached and now - cached[0] < settings.rate_cache_ttl_seconds:
        return cached[1]

    rates = _fetch_rates(base_currency)
    _cache[base_currency] = (now, rates)
    return rates


def get_rate(from_currency: str, to_currency: str) -> float:
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    if from_currency == to_currency:
        return 1.0

    rates = get_rates(from_currency)
    try:
        return rates[to_currency]
    except KeyError as exc:
        raise ExchangeRateError(f"Unsupported currency: {to_currency}") from exc
