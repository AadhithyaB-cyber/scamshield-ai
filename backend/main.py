"""ScamShield API + static frontend."""
import re
from pathlib import Path

import joblib
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .normalizer import normalize
from .train import MODEL_PATH, train


def load():
    try:
        return joblib.load(MODEL_PATH)
    except Exception:
        print("Training the model (first run only)...")
        train()
        return joblib.load(MODEL_PATH)


bundle = load()
app = FastAPI(title="ScamShield AI")
FRONT = Path(__file__).parent.parent / "frontend"

SIGNALS = {
    "Urgency": r"\b(urgent\w*|immediately|now|today|tonight|24 hours|expir\w+|blocked|suspended|deactivated|disconnected)\b",
    "Asks for secrets": r"\b(share (the |your )?otp|upi pin|enter your pin|password|cvv|account details|verify pan)\b",
    "Money lure": r"\b(refund|cashback|won|winner|prize|lottery|free|earn|reward\w*|loan)\b",
    "Payment demand": r"\b(pay|processing fee|registration|penalty|scan this qr)\b",
    "Threat": r"\b(police|arrest|case registered|customs|legal action)\b",
    "Link or contact bait": r"(https?://\S+|www\.\S+|\b(click|whatsapp|kyc|reply now|call)\b)",
}


class ScanIn(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


@app.post("/api/scan")
def scan(body: ScanIn):
    clean = normalize(body.text)
    score = float(bundle["model"].predict_proba([clean])[0, 1])
    signals = []
    for name, pat in SIGNALS.items():
        hits = sorted({m.group() for m in re.finditer(pat, clean, re.I)})
        if hits:
            signals.append({"name": name, "matches": hits})
    verdict = "scam" if score >= 0.75 else "suspicious" if score >= 0.40 else "safe"
    return {"score": score, "verdict": verdict, "normalized": clean, "signals": signals}


@app.get("/api/metrics")
def metrics():
    return bundle["metrics"]


@app.get("/")
def home():
    return FileResponse(FRONT / "index.html")


app.mount("/static", StaticFiles(directory=FRONT), name="static")
