# pip install -r requirements.txt
import math
import streamlit as st
import pandas as pd

# ---- Defaults (you can change them in the sidebar) ----
PRIMER_MVB_PER_M2   = 0.11   # L/m²
BASE_EPOXY_PER_M2   = 0.49   # L/m² (Rockhard, base)
DESIGN_EPOXY_PER_M2 = 0.87   # L/m² (Rockhard, design)
T2000_PER_M2        = 0.10   # L/m²

MVB_KIT_L       = 11.36
ROCKHARD_KIT_L  = 11.36
T2000_KIT_L     = 2.28

PRICE_MVB_KIT      = 252.0
PRICE_ROCKHARD_KIT = 184.0
PRICE_T2000_KIT    = 114.0

st.set_page_config(page_title="Floor Coating Calculator", page_icon="🧮", layout="centered")
st.title("🧮 Floor Coating Calculator")
st.caption("Primer (MVB) → Base (Rockhard) → Design (Rockhard) → Top (T2000)")

with st.sidebar:
    st.header("Inputs")
    area = st.number_input("Area (m²)", min_value=0.0, value=75.0, step=1.0)

    st.subheader("Consumption (L/m²)")
    primer_rate   = st.number_input("Primer (MVB)",  min_value=0.0, value=PRIMER_MVB_PER_M2, step=0.01, format="%.2f")
    base_rate     = st.number_input("Base (Rockhard)",min_value=0.0, value=BASE_EPOXY_PER_M2, step=0.01, format="%.2f")
    design_rate   = st.number_input("Design (Rockhard)",min_value=0.0, value=DESIGN_EPOXY_PER_M2, step=0.01, format="%.2f")
    t2000_rate    = st.number_input("Top (T2000)",   min_value=0.0, value=T2000_PER_M2, step=0.01, format="%.2f")

    st.subheader("Kit sizes (L/kit)")
    mvb_kit_l     = st.number_input("MVB kit (L)", value=MVB_KIT_L, step=0.01, format="%.2f")
    rockhard_kit_l= st.number_input("Rockhard kit (L)", value=ROCKHARD_KIT_L, step=0.01, format="%.2f")
    t2000_kit_l   = st.number_input("T2000 kit (L)", value=T2000_KIT_L, step=0.01, format="%.2f")

    st.subheader("Prices (€ / kit)")
    price_mvb      = st.number_input("MVB price (€)", value=PRICE_MVB_KIT, step=1.0)
    price_rockhard = st.number_input("Rockhard price (€)", value=PRICE_ROCKHARD_KIT, step=1.0)
    price_t2000    = st.number_input("T2000 price (€)", value=PRICE_T2000_KIT, step=1.0)

def ceil_kits(total_l, kit_l):
    return math.ceil(total_l / kit_l) if kit_l > 0 else 0

# --- Liters by layer ---
primer_L = area * primer_rate
base_L   = area * base_rate
design_L = area * design_rate
t2000_L  = area * t2000_rate

# Pool Rockhard for kit efficiency
rockhard_total_L = base_L + design_L

# --- Kits ---
mvb_kits      = ceil_kits(primer_L, mvb_kit_l)
rockhard_kits = ceil_kits(rockhard_total_L, rockhard_kit_l)
t2000_kits    = ceil_kits(t2000_L, t2000_kit_l)

# Base kits just for pigment jar count
base_kits_for_pigment = ceil_kits(base_L, rockhard_kit_l)
pigment_jars = base_kits_for_pigment

# --- Costs ---
cost_mvb      = mvb_kits * price_mvb
cost_rockhard = rockhard_kits * price_rockhard
cost_t2000    = t2000_kits * price_t2000
total_cost    = cost_mvb + cost_rockhard + cost_t2000

# --- UI ---
st.divider()
col1, col2 = st.columns(2)
with col1:
    st.metric("Primer (MVB)", f"{primer_L:.2f} L")
    st.metric("Base (Rockhard)", f"{base_L:.2f} L")
    st.metric("Design (Rockhard)", f"{design_L:.2f} L")
    st.metric("Rockhard TOTAL", f"{rockhard_total_L:.2f} L")
    st.metric("T2000 (top)", f"{t2000_L:.2f} L")
with col2:
    st.metric(f"MVB kits @ {mvb_kit_l:.2f} L", mvb_kits)
    st.metric(f"Rockhard kits @ {rockhard_kit_l:.2f} L", rockhard_kits)
    st.metric(f"T2000 kits @ {t2000_kit_l:.2f} L", t2000_kits)
    st.metric("Pigment jars (base only)", pigment_jars)
    st.metric("TOTAL cost (€)", f"{total_cost:,.2f}")

st.subheader("Cost breakdown (€)")
df = pd.DataFrame([
    {"Product": "MVB (Primer)",           "Kits": mvb_kits,      "€/kit": price_mvb,      "Line total €": cost_mvb},
    {"Product": "Rockhard (Base+Design)", "Kits": rockhard_kits, "€/kit": price_rockhard, "Line total €": cost_rockhard},
    {"Product": "T2000 (Top)",            "Kits": t2000_kits,    "€/kit": price_t2000,    "Line total €": cost_t2000},
])
st.dataframe(df, use_container_width=True)
st.write(f"**Total:** €{total_cost:,.2f}")

# Optional: quick CSV export of the line items
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("Download breakdown (CSV)", data=csv, file_name="floor_cost_breakdown.csv", mime="text/csv")
