from __future__ import annotations

import requests
import streamlit as st


st.set_page_config(page_title="Rwanda Early Warning Dashboard", layout="wide")
st.title("Rwanda Malaria Early-Warning Dashboard (Pilot)")

api_base = st.sidebar.text_input("API Base URL", value="http://127.0.0.1:8000")
api_key = st.sidebar.text_input("API Key", value="district-secret-key")
alert_phone = st.sidebar.text_input("Alert Phone (optional)", value="+250700000000")

st.subheader("New Weekly Prediction")
col1, col2, col3 = st.columns(3)
with col1:
    district = st.text_input("District", value="Bugesera")
    sector = st.text_input("Sector", value="Nyamata")
    week_start = st.text_input("Week Start (YYYY-MM-DD)", value="2026-04-13")
    rainfall_mm = st.number_input("Rainfall (mm)", 0.0, 500.0, 120.0)
with col2:
    temperature_c = st.number_input("Temperature (C)", 0.0, 50.0, 24.0)
    humidity_pct = st.number_input("Humidity (%)", 0.0, 100.0, 78.0)
    ndvi = st.number_input("NDVI", 0.0, 1.0, 0.52)
    suspected_cases = st.number_input("Suspected Cases", 0, 5000, 210)
with col3:
    confirmed_cases = st.number_input("Confirmed Cases", 0, 5000, 120)
    positivity_rate = st.number_input("Positivity Rate", 0.0, 1.0, 0.57)
    rdt_stock = st.number_input("RDT Stock", 0, 10000, 180)
    act_stock = st.number_input("ACT Stock", 0, 10000, 160)

population = st.number_input("Population", 1000, 1000000, 24000)
net_campaign_recent = st.selectbox("Net Campaign Recent", options=[0, 1], index=0)
spraying_recent = st.selectbox("Spraying Recent", options=[0, 1], index=0)

if st.button("Predict Risk"):
    payload = {
        "district": district,
        "sector": sector,
        "week_start": week_start,
        "rainfall_mm": rainfall_mm,
        "temperature_c": temperature_c,
        "humidity_pct": humidity_pct,
        "ndvi": ndvi,
        "suspected_cases": suspected_cases,
        "confirmed_cases": confirmed_cases,
        "positivity_rate": positivity_rate,
        "rdt_stock": rdt_stock,
        "act_stock": act_stock,
        "population": population,
        "net_campaign_recent": net_campaign_recent,
        "spraying_recent": spraying_recent,
    }
    headers = {"X-API-Key": api_key}
    if alert_phone.strip():
        headers["X-Alert-Phone"] = alert_phone.strip()
    response = requests.post(
        f"{api_base}/predict", json=payload, headers=headers, timeout=20
    )
    if response.ok:
        result = response.json()
        st.success(
            f"Risk Score: {result['risk_score']} | Level: {result['risk_level']}"
        )
        st.info(result["recommendation"])
    else:
        st.error(f"Prediction failed: {response.text}")

st.subheader("Recent Alerts")
if st.button("Refresh Alerts"):
    response = requests.get(
        f"{api_base}/alerts?limit=100", headers={"X-API-Key": api_key}, timeout=20
    )
    if response.ok:
        st.dataframe(response.json(), use_container_width=True)
    else:
        st.error(f"Failed to load alerts: {response.text}")

st.subheader("SMS Delivery Status (National)")
if st.button("Refresh SMS Status"):
    response = requests.get(
        f"{api_base}/sms/status?limit=50", headers={"X-API-Key": api_key}, timeout=20
    )
    if response.ok:
        status = response.json()
        st.write("Channel Counts", status.get("channels", {}))
        st.dataframe(status.get("records", []), use_container_width=True)
    else:
        st.error(f"Failed to load SMS status: {response.text}")
