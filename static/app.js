async function loadDashboard(){

    const res = await fetch('/api/dashboard');
    const data = await res.json();

<<<<<<< HEAD
=======
    // ===== CARDS =====
>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
    setText('profit', "$" + data.profit);
    setText('trades', data.trades);
    setText('win', data.win_rate + "%");

<<<<<<< HEAD
    setText('bot_status', data.bot ? "Bot is running" : "Bot is stopped");

    let table = document.getElementById("trade_history");
    if(table){
        let html = "";
=======
    // ===== BOT STATUS =====
    setText('bot_status', data.bot ? "Bot is running" : "Bot is stopped");

    // ===== TRADE HISTORY =====
    let table = document.getElementById("trade_history");
    if(table){
        let html = "";

>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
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
<<<<<<< HEAD
        table.innerHTML = html;
    }

=======

        table.innerHTML = html;
    }

    // ===== MARKETS =====
>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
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

<<<<<<< HEAD
=======
// helper
>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
function setText(id, value){
    let el = document.getElementById(id);
    if(el) el.innerText = value;
}

<<<<<<< HEAD
// BOT
async function startBot(){
    await fetch('/api/bot/toggle',{method:'POST'});
}
=======
// ===== BOT =====
async function startBot(){
    await fetch('/api/bot/toggle',{method:'POST'});
}

>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
async function stopBot(){
    await fetch('/api/bot/toggle',{method:'POST'});
}

<<<<<<< HEAD
// SETTINGS
async function saveSettings(){
=======
// ===== SETTINGS =====
async function saveSettings(){

>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
    let lot = document.getElementById("lot").value;
    let sl = document.getElementById("sl").value;
    let tp = document.getElementById("tp").value;

    await fetch('/api/settings',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({lot, sl, tp})
    });

<<<<<<< HEAD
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
=======
    alert("Settings Saved ✅");
}

// ===== STRATEGY DROPDOWN =====
async function changeStrategy(){

    let strategy = document.getElementById("strategy").value;

    await fetch('/api/strategy',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({strategy})
    });

    updateStrategyUI(strategy);
}

// ===== STRATEGY INFO =====
function updateStrategyUI(strategy){

    let title = document.getElementById("strategy_title");
    let info = document.getElementById("strategy_info");

    if(strategy === "SMC"){
        title.innerText = "Strategy (SMC)";
        info.innerHTML = `
        <b>Type:</b> Smart Money Concept<br>
        <b>Logic:</b> BOS + Structure Break`;
    } else {
        title.innerText = "Strategy (EMA)";
        info.innerHTML = `
        <b>Type:</b> EMA 9 Multi-Timeframe<br>
        <b>Logic:</b> 1m + 5m + 15m Trend Confirmation`;
    }
}

// AUTO REFRESH
setInterval(loadDashboard, 2000);

// LOAD
window.onload = () => {
    loadDashboard();
    updateStrategyUI("SMC");
};
>>>>>>> 2ced557a1cbec9a9200ae816b65ff0be8f54604d
