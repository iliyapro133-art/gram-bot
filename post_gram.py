import os
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()


def get_price() -> float:
    try:
        r = requests.get("https://tonapi.io/v2/rates?tokens=ton&currencies=usd", timeout=15)
        r.raise_for_status()
        rates = r.json().get("rates") or {}
        item = rates.get("TON") or rates.get("GRAM") or next(iter(rates.values()), None)
        price = float(item["prices"]["USD"])
        if price > 0:
            return price
    except Exception:
        pass

    try:
        r = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "the-open-network", "vs_currencies": "usd"},
            timeout=15,
        )
        r.raise_for_status()
        price = float(r.json()["the-open-network"]["usd"])
        if price > 0:
            return price
    except Exception:
        pass

    r = requests.get(
        "https://api.ston.fi/v1/assets/EQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAM9c",
        timeout=15,
    )
    r.raise_for_status()
    return float(r.json()["asset"]["dex_price_usd"])


price = get_price()
resp = requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
    json={"chat_id": CHANNEL_ID, "text": f"{price:.2f}$", "disable_notification": True},
    timeout=15,
)
if not resp.ok:
    print("Telegram error:", resp.text)
resp.raise_for_status()
