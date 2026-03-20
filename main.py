import asyncio, os, pandas as pd, uvicorn, requests
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import delta_client

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI()
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

class BotState:
    def __init__(self):
        self.auto_bot_active = False
        self.price_history = []
        self.current_price = 0.0
        self.active_pos = None

        self.settings = {"lot":1, "sl":20, "tp":40}

        self.trade_history = []
        self.total_profit = 0
        self.total_trades = 0
        self.wins = 0
        self.loss = 0

        self.strategy = "SMC"

state = BotState()

# ---------------- PRICE ----------------
async def price_engine():
    while True:
        price = delta_client.get_real_ticker()
        if price:
            state.current_price = price
            state.price_history.append(price)
            if len(state.price_history) > 100:
                state.price_history.pop(0)

        await asyncio.sleep(1)

# ---------------- TRADE ----------------
def open_trade(side):
    if state.active_pos:
        return {"msg":"already open"}

    entry = state.current_price
    sl = entry - state.settings['sl'] if side=="BUY" else entry + state.settings['sl']
    tp = entry + state.settings['tp'] if side=="BUY" else entry - state.settings['tp']

    delta_client.place_order(side, state.settings['lot'])

    state.active_pos = {
        "side": side,
        "entry": entry,
        "sl": sl,
        "tp": tp
    }

    return {"msg":"opened"}

def close_trade():
    if not state.active_pos:
        return {"msg":"no trade"}

    entry = state.active_pos['entry']
    exit_price = state.current_price
    side = state.active_pos['side']

    pnl = exit_price - entry if side=="BUY" else entry - exit_price

    state.total_profit += pnl
    state.total_trades += 1

    if pnl > 0:
        state.wins += 1
    else:
        state.loss += 1

    state.trade_history.append({
        "pair":"BTC/USDT",
        "type":side,
        "entry":round(entry,2),
        "exit":round(exit_price,2),
        "pnl":round(pnl,2)
    })

    close_side = "sell" if side=="BUY" else "buy"
    delta_client.place_order(close_side, state.settings['lot'])

    state.active_pos = None

    return {"msg":"closed"}

# ---------------- AUTO STRATEGY ----------------
async def strategy():
    while True:
        try:
            if state.auto_bot_active and not state.active_pos:
                if len(state.price_history) > 5:
                    if state.price_history[-1] > max(state.price_history[-5:-1]):
                        open_trade("BUY")
                    elif state.price_history[-1] < min(state.price_history[-5:-1]):
                        open_trade("SELL")

        except Exception as e:
            print("Strategy Error:", e)

        await asyncio.sleep(2)

# ---------------- START ----------------
@app.on_event("startup")
async def start():
    asyncio.create_task(price_engine())
    asyncio.create_task(strategy())

# ---------------- API ----------------
@app.get("/api/dashboard")
async def dashboard():
    win = (state.wins/state.total_trades*100) if state.total_trades>0 else 0
    return {
        "profit": round(state.total_profit,2),
        "trades": state.total_trades,
        "win_rate": round(win,2),
        "history": state.trade_history[-10:],
        "bot": state.auto_bot_active
    }

@app.post("/api/bot/toggle")
async def toggle():
    state.auto_bot_active = not state.auto_bot_active
    return {"status":state.auto_bot_active}

@app.post("/api/settings")
async def settings(data:dict):
    state.settings = data
    return {"ok":True}

# 🔥 MANUAL TRADE API
@app.post("/api/buy")
async def buy():
    return open_trade("BUY")

@app.post("/api/sell")
async def sell():
    return open_trade("SELL")

@app.post("/api/close")
async def close():
    return close_trade()

@app.get("/api/markets")
async def markets():
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/24hr").json()
        pairs = ["BTCUSDT","ETHUSDT","SOLUSDT","BNBUSDT"]
        return [{"symbol":x['symbol'],"change":round(float(x['priceChangePercent']),2)}
                for x in r if x['symbol'] in pairs]
    except:
        return []

# ---------------- ROUTES ----------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/premium", response_class=HTMLResponse)
async def premium(request: Request):
    return templates.TemplateResponse("premium.html", {"request": request})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)