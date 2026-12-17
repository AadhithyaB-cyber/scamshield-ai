const $ = id => document.getElementById(id);
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; };
const EXAMPLES = [
  ["💸", "UPI scam", "You have received Rs 4999 c@shb@ck. Enter your UPI PIN to accept the payment n0w"],
  ["🏦", "KYC scam", "Dear customer your SBI account will be blocked today. Update KYC at http://sbi-kyc.xyz"],
  ["💼", "Job scam", "W0rk from home, earn Rs 4999 daily by liking videos. WhatsApp 9876543210"],
  ["✅", "Real OTP", "482913 is your OTP for HDFC login. Do not share it with anyone"],
];
const LEVELS = {
  scam: ["#ff3b5c", "🚨 Likely SCAM", ["Don't click any link or call any number in it", "Never share your OTP, UPI PIN or password", "Block the sender and report the message"]],
  suspicious: ["#ffb020", "⚠️ Suspicious", ["Don't reply yet", "Check with the company using the number on its official website", "Don't share personal or bank details"]],
  safe: ["#00f5a0", "✅ Looks safe", ["No strong scam pattern found, but no detector is perfect", "Still never share an OTP or PIN", "If unsure, open the official app yourself"]],
};

for (const [icon, name, text] of EXAMPLES) {
  const b = el("button", name, "ex");
  b.prepend(el("span", icon));
  b.onclick = () => { $("msg").value = text; scan(); };
  $("examples").append(b);
}

function highlight(text, signals) {
  const words = [...new Set(signals.flatMap(s => s.matches))].sort((a, b) => b.length - a.length);
  const box = $("text");
  if (!words.length) return box.replaceChildren(text);
  const re = new RegExp("(" + words.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")", "g");
  box.replaceChildren(...text.split(re).map((part, i) => i % 2 ? el("mark", part) : document.createTextNode(part)));
}

let history_ = [];
try { history_ = JSON.parse(localStorage.getItem("scans")) || []; } catch {}
function drawHistory() {
  try { localStorage.setItem("scans", JSON.stringify(history_)); } catch {}
  $("history").replaceChildren(...(history_.length ? history_.map(h => {
    const li = el("li"), b = el("b", h.pct + "%");
    b.style.color = LEVELS[h.verdict][0];
    li.append(b, el("span", h.text));
    return li;
  }) : [el("li", "No scans yet")]));
}
$("clear").onclick = () => { history_ = []; drawHistory(); };
drawHistory();

async function scan() {
  const text = $("msg").value.trim();
  if (!text || $("go").disabled) return;
  $("go").disabled = true;
  try {
    const res = await fetch("/api/scan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
    if (!res.ok) throw new Error(res.status);
    const d = await res.json(), pct = Math.round(d.score * 100), [color, label, advice] = LEVELS[d.verdict];
    const r = $("result");
    r.classList.add("done");
    r.style.setProperty("--c", color);
    $("arc").style.strokeDashoffset = 100 - Math.max(pct, 2);
    $("pct").textContent = pct + "%";
    $("verdict").textContent = label;
    $("chips").replaceChildren(...(d.signals.length ? d.signals.map(s => el("span", s.name, "chip")) : [el("span", "None found", "chip")]));
    highlight(d.normalized, d.signals);
    $("advice").replaceChildren(...advice.map(a => el("li", a)));
    $("details").hidden = false;
    history_ = [{ pct, verdict: d.verdict, text }, ...history_].slice(0, 6);
    drawHistory();
  } catch (e) {
    $("verdict").textContent = "Couldn't scan. Is the backend running?";
  } finally { $("go").disabled = false; }
}
$("go").onclick = scan;

document.querySelectorAll(".tabs button").forEach(b => b.onclick = () => {
  document.querySelectorAll(".tabs button").forEach(x => x.classList.toggle("on", x === b));
  for (const id of ["scan", "stats"]) $(id).hidden = id !== b.dataset.tab;
});

fetch("/api/metrics").then(r => r.json()).then(m => {
  $("metrics").replaceChildren(...Object.entries(m).map(([name, v]) => {
    const c = el("div", null, "card");
    c.append(el("h3", name), el("small", v.n + " test messages"));
    for (const k of ["accuracy", "precision", "recall"]) {
      const row = el("div", null, "row"), bar = el("div", null, "bar"), i = el("i");
      i.style.width = v[k] * 100 + "%"; bar.append(i);
      row.append(el("span", k), bar, el("b", (v[k] * 100).toFixed(1) + "%"));
      c.append(row);
    }
    return c;
  }));
});
