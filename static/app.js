async function loadDashboard(){

    const res = await fetch('/api/dashboard');
    const data = await res.json();

    setText('profit', "$" + data.profit);
    setText('trades', data.trades);
    setText('win', data.win_rate + "%");

    setText('bot_status', data.bot ? "Bot is running" : "Bot is stopped");

    let table = document.getElementById("trade_history");
    if(table){
        let html = "";
        data.history.forEach(t=>{
            html += `
            <tr>
                <td>${t.pair}</td>
                <td>${t.type}</td>
                <td>${t.entry}</td>
                <td>${t.exit}</td>
                <td>${t.pnl}</td>
            </tr>`;
        });
        table.innerHTML = html;
    }

    let markets = await fetch('/api/markets').then(r=>r.json());

    let mhtml = "";
    markets.forEach(x=>{
        mhtml += `
        <div class="market">
            <span>${x.symbol}</span>
            <span class="${x.change >= 0 ? 'up':'down'}">
                ${x.change}%
            </span>
        </div>`;
    });

    document.getElementById("markets").innerHTML = mhtml;
}

function setText(id, value){
    let el = document.getElementById(id);
    if(el) el.innerText = value;
}

// BOT
async function startBot(){
    await fetch('/api/bot/toggle',{method:'POST'});
}
async function stopBot(){
    await fetch('/api/bot/toggle',{method:'POST'});
}

// SETTINGS
async function saveSettings(){
    let lot = document.getElementById("lot").value;
    let sl = document.getElementById("sl").value;
    let tp = document.getElementById("tp").value;

    await fetch('/api/settings',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({lot, sl, tp})
    });

    alert("Saved ✅");
}

// 🔥 MANUAL TRADE
async function buy(){
    await fetch('/api/buy',{method:'POST'});
}

async function sell(){
    await fetch('/api/sell',{method:'POST'});
}

async function closeTrade(){
    await fetch('/api/close',{method:'POST'});
}

setInterval(loadDashboard, 2000);
window.onload = loadDashboard;