from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone

try:
    import streamlit as st
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("UI dependency missing. Run: pip install -e '.[ui]'") from exc


API_URL = os.getenv("FRAUD_API_URL", "http://localhost:8000")
st.set_page_config(page_title="Fraud Detection", page_icon="💳", layout="wide")
st.title("💳 Credit Card Fraud Detection")
st.caption("Synthetic transactions only • Classification + anomaly detection architecture")

with st.form("transaction"):
    col1, col2, col3 = st.columns(3)
    amount = col1.number_input("Amount", min_value=1.0, value=850.0)
    average = col2.number_input("30-day average", min_value=1.0, value=75.0)
    distance = col3.number_input("Distance from home (km)", min_value=0.0, value=1200.0)
    merchant = st.selectbox("Merchant category", ["grocery", "retail", "crypto", "wire_transfer", "gift_cards"])
    country = st.selectbox("Country", ["US", "CA", "GB", "BR", "SG"])
    card_present = st.checkbox("Card present")
    velocity = st.slider("Transactions in last hour", 0, 15, 6)
    declines = st.slider("Declines in last 24 hours", 0, 10, 3)
    submitted = st.form_submit_button("Score synthetic transaction", type="primary")

if submitted:
    payload = {
        "transaction_id": "SYNTH-TXN-DEMO",
        "amount": amount,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "merchant_category": merchant,
        "country": country,
        "card_present": card_present,
        "distance_from_home_km": distance,
        "transactions_last_hour": velocity,
        "average_amount_30d": average,
        "declined_last_24h": declines,
        "synthetic": True,
    }
    request = urllib.request.Request(
        f"{API_URL}/v1/score", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode())
        st.metric("Decision", result["decision"])
        st.metric("Risk score", result["risk_score"])
        st.progress(result["risk_score"])
        st.write("**Contributing signals**")
        for reason in result["reasons"]:
            st.write(f"- {reason}")
        st.caption(f"Model: {result['model_version']}")
    except urllib.error.URLError as exc:
        st.error(f"API unavailable: {exc}")
