import time, hmac, hashlib, requests, os, json
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.india.delta.exchange"

API_KEY = os.getenv("DELTA_API_KEY", "")
API_SECRET = os.getenv("DELTA_API_SECRET", "")


def get_headers(method, path, body=""):
    # ✅ FIX 1: milliseconds + buffer
    timestamp = str(int(time.time() * 1000) + 5000)

    # ✅ FIX 2: correct signature order
    message = method + path + timestamp + body

    signature = hmac.new(
        API_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

    return {
        "api-key": API_KEY,
        "timestamp": timestamp,
        "signature": signature,
        "Content-Type": "application/json"
    }


def get_balance():
    path = "/v2/wallet/balances"

    try:
        res = requests.get(
            BASE_URL + path,
            headers=get_headers("GET", path),
            timeout=5
        )
        return res.json()
    except Exception as e:
        return {"error": str(e)}


def get_real_ticker():
    try:
        res = requests.get(f"{BASE_URL}/v2/tickers/27", timeout=3)
        data = res.json()
        return float(data['result']['mark_price'])
    except Exception as e:
        print("Ticker Error:", e)
        return None


def place_order(side, size, product_id=27):
    path = "/v2/orders"

    payload = {
        "product_id": product_id,
        "size": int(size),
        "side": side.lower(),
        "order_type": "market_order"
    }

    body = json.dumps(payload, separators=(',', ':'))

    try:
        res = requests.post(
            BASE_URL + path,
            headers=get_headers("POST", path, body),
            data=body,
            timeout=5
        )
        return res.json()
    except Exception as e:
        return {"error": str(e)}


def close_all_positions(product_id=27):
    try:
        place_order("sell", 9999, product_id)
        place_order("buy", 9999, product_id)
        return {"status": "closed"}
    except Exception as e:
        return {"error": str(e)}