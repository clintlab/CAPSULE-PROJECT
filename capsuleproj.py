"""
EE 322L: Electrical Apparatus and Devices (Lab) - Capsule Project
System: Transformer & Protection Advisor (BSEE Lab HUD Edition)
Single-file, menu-driven, crash-proof Streamlit application.

Menu Options:
  [01] Equivalent Circuit (Lab 2: Open-Circuit & Short-Circuit Tests)
  [02] Efficiency & Voltage Regulation (Lab 3: Exact/Approx VR & Efficiency Curves)
  [03] Protection Coordination (Lab 8: Overcurrent Relay IEEE/IEC TCC & CTI Check)
  [04] Dataset Validation & Robustness Self-Test Console
"""

import math
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# ==============================================================================
# 1. PAGE CONFIG & HUD THEME CSS INJECTION (Adapted from app (1).py)
# ==============================================================================
st.set_page_config(
    page_title="BSEE Lab HUD // Transformer & Protection Advisor",
    layout="wide",
    initial_sidebar_state="collapsed",
)

HUD_STYLE = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');

    html, body, [class*="css"] {
        font-family: 'Share Tech Mono', monospace !important;
        background-color: #050A12 !important;
        color: #00E5FF !important;
    }

    header {visibility: hidden;}

    .hud-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        border-bottom: 2px solid #005577;
        padding-bottom: 10px;
        margin-top: -40px;
        margin-bottom: 16px;
        flex-wrap: wrap;
        gap: 8px;
    }
    .hud-title-main {
        color: #00E5FF;
        font-size: 22px;
        font-weight: bold;
        letter-spacing: 2px;
    }
    .hud-status {
        color: #00FF00;
        font-size: 13px;
        letter-spacing: 1px;
    }

    .bracket-header {
        color: #00E5FF;
        font-size: 15px;
        margin-bottom: 8px;
        margin-top: 4px;
        letter-spacing: 1px;
        font-weight: bold;
    }

    .hud-panel {
        background-color: #08111D;
        border: 1px solid #005577;
        padding: 14px;
        box-shadow: inset 0 0 10px rgba(0, 229, 255, 0.05);
        border-radius: 2px;
        margin-bottom: 10px;
    }

    .output-value {
        font-size: 28px;
        font-weight: bold;
        color: #FFFFFF;
        text-align: right;
    }
    .output-unit { color: #00E5FF; font-size: 16px; }
    .output-label { color: #4B6E8C; font-size: 12px; letter-spacing: 1px; }

    .hud-alert-err {
        background-color: #1A0810;
        border: 1px solid #FF3B5C;
        color: #FF8FA3;
        padding: 12px;
        margin: 8px 0;
        font-size: 13px;
    }
    .hud-alert-warn {
        background-color: #1A1205;
        border: 1px solid #FF8C00;
        color: #FFD08A;
        padding: 12px;
        margin: 8px 0;
        font-size: 13px;
    }
    .hud-alert-ok {
        background-color: #051A0E;
        border: 1px solid #00FF00;
        color: #8AFF8A;
        padding: 12px;
        margin: 8px 0;
        font-size: 13px;
    }

    @keyframes pulse {
        0% { color: #00FF00; text-shadow: 0 0 5px #00FF00; }
        50% { color: #006600; text-shadow: none; }
        100% { color: #00FF00; text-shadow: 0 0 5px #00FF00; }
    }
    .live-status {
        animation: pulse 2s infinite;
        font-weight: bold;
        text-align: center;
        padding: 8px;
        border: 1px solid #00FF00;
        margin-top: 8px;
        font-size: 13px;
    }

    /* Style Streamlit inputs to match dark HUD theme */
    div[data-testid="stTextInput"] input,
    div[data-testid="stSelectbox"] > div > div {
        background-color: #050A12 !important;
        color: #FFFFFF !important;
        border: 1px solid #005577 !important;
        font-family: 'Share Tech Mono', monospace !important;
    }
    div[data-testid="stTextInput"] label,
    div[data-testid="stSelectbox"] label,
    div[data-testid="stRadio"] label {
        color: #00E5FF !important;
        font-size: 13px !important;
    }
    div.stButton > button {
        background-color: #08111D !important;
        color: #00E5FF !important;
        border: 1px solid #00E5FF !important;
        border-radius: 2px !important;
        font-family: 'Share Tech Mono', monospace !important;
        width: 100%;
    }
    div.stButton > button:hover {
        background-color: #00334D !important;
        color: #FFFFFF !important;
    }
</style>
"""
st.markdown(HUD_STYLE, unsafe_allow_html=True)


# ==============================================================================
# 2. REAL & LABELED TRANSFORMER DATASETS (Data Integrity & Citation)
# ==============================================================================
DATASETS = {
    "DS1": {
        "name": "DS1: Chapman 5th Ed. Ex. 2-2 (20 kVA, 8000/240 V)",
        "source": (
            "S. J. Chapman, Electric Machinery Fundamentals, 5th ed., "
            "McGraw-Hill, Example 2-2 (20 kVA, 8000/240 V, 60 Hz, 1-phase)."
        ),
        "assumptions": (
            "Protection settings (relay pickup, TDS, 0.30 s CTI, 8x inrush) are "
            "ASSUMED because Example 2-2 covers OC/SC tests only; values follow "
            "PEC/NEC Art. 450.3 and IEEE C37.91 standard coordination practice."
        ),
        "S_rated": "20.0",
        "V_HV": "8000.0",
        "V_LV": "240.0",
        "oc_side": "HV",
        "V_oc": "8000.0",
        "I_oc": "0.214",
        "P_oc": "400.0",
        "sc_side": "HV",
        "V_sc": "489.0",
        "I_sc": "2.50",
        "P_sc": "240.0",
        "load_pct": "100.0",
        "pf": "0.80",
        "pf_type": "Lagging",
        "sec_pickup_lv": "105.0",
        "sec_tds": "1.0",
        "pri_pickup_hv": "4.5",
        "pri_tds": "2.5",
        "cti_req": "0.30",
    },
    "DS2": {
        "name": "DS2: Fitzgerald 6th Ed. Ex. 2.4 (50 kVA, 2400/240 V)",
        "source": (
            "A. E. Fitzgerald, C. Kingsley Jr., & S. D. Umans, Electric Machinery, "
            "6th ed., McGraw-Hill, Example 2.4 (50 kVA, 2400/240 V, 60 Hz, 1-phase)."
        ),
        "assumptions": (
            "Protection settings (relay pickup, TDS, 0.30 s CTI, 8x inrush) are "
            "ASSUMED because Example 2.4 specifies nameplate and OC/SC data only; "
            "pickup values are set at ~125% LV FLA and ~180% HV FLA per PEC Art. 450.3."
        ),
        "S_rated": "50.0",
        "V_HV": "2400.0",
        "V_LV": "240.0",
        "oc_side": "LV",
        "V_oc": "240.0",
        "I_oc": "5.41",
        "P_oc": "186.0",
        "sc_side": "HV",
        "V_sc": "48.0",
        "I_sc": "20.80",
        "P_sc": "617.0",
        "load_pct": "100.0",
        "pf": "0.80",
        "pf_type": "Lagging",
        "sec_pickup_lv": "260.0",
        "sec_tds": "1.0",
        "pri_pickup_hv": "37.5",
        "pri_tds": "2.5",
        "cti_req": "0.30",
    },
    "DS3": {
        "name": "DS3: BSEE Lab Baseline [ASSUMED] (10 kVA, 2400/240 V)",
        "source": (
            "ASSUMED — BSEE Lab HUD Simulation Baseline (10 kVA, 2400/240 V, 60 Hz) "
            "retained from app (1).py; replace with your team's EE 322L Lab 2 bench "
            "measurements or a 3rd manufacturer datasheet before final submission."
        ),
        "assumptions": (
            "Test values represent a realistic 4.0% impedance distribution unit "
            "(I_HV = 4.17 A, P_oc = 180 W, P_sc = 240 W) and ASSUMED IEEE Very "
            "Inverse relay settings sized per PEC/NEC Art. 450.3."
        ),
        "S_rated": "10.0",
        "V_HV": "2400.0",
        "V_LV": "240.0",
        "oc_side": "LV",
        "V_oc": "240.0",
        "I_oc": "3.20",
        "P_oc": "180.0",
        "sc_side": "HV",
        "V_sc": "96.0",
        "I_sc": "4.17",
        "P_sc": "240.0",
        "load_pct": "100.0",
        "pf": "0.80",
        "pf_type": "Lagging",
        "sec_pickup_lv": "52.0",
        "sec_tds": "1.0",
        "pri_pickup_hv": "7.5",
        "pri_tds": "2.5",
        "cti_req": "0.30",
    },
}

# Standard Overcurrent Relay Curve Constants (IEEE C37.112 & IEC 60255)
RELAY_CURVES = {
    "IEEE Moderately Inverse": {"std": "IEEE", "A": 0.0515, "B": 0.1140, "p": 0.02},
    "IEEE Very Inverse": {"std": "IEEE", "A": 19.61, "B": 0.491, "p": 2.0},
    "IEEE Extremely Inverse": {"std": "IEEE", "A": 28.2, "B": 0.1217, "p": 2.0},
    "IEC Standard Inverse": {"std": "IEC", "k": 0.14, "alpha": 0.02},
    "IEC Very Inverse": {"std": "IEC", "k": 13.5, "alpha": 1.0},
    "IEC Extremely Inverse": {"std": "IEC", "k": 80.0, "alpha": 2.0},
}


# ==============================================================================
# 3. INPUT VALIDATION & CRASH-PROOFING ENGINE
# ==============================================================================
def parse_float(
    raw_value,
    field_name,
    min_val=None,
    max_val=None,
    strictly_positive=False,
):
    """
    Safely parses string input to a finite float with domain bounds checking.
    Never raises an exception; returns (float_or_None, error_message_or_None).
    """
    if raw_value is None or str(raw_value).strip() == "":
        return None, f"[{field_name}] is empty. Please enter a numeric value and retry."

    try:
        val = float(str(raw_value).strip())
    except ValueError:
        return (
            None,
            f"[{field_name}] received invalid text '{raw_value}'. Enter digits only (e.g., 240.0).",
        )

    if math.isnan(val) or math.isinf(val):
        return None, f"[{field_name}] must be a finite real number (NaN/Inf rejected)."

    if strictly_positive and val <= 0.0:
        return (
            None,
            f"[{field_name}] must be strictly greater than 0 (received {val}).",
        )

    if min_val is not None and val < min_val:
        return (
            None,
            f"[{field_name}] must be >= {min_val} (received {val}).",
        )

    if max_val is not None and val > max_val:
        return (
            None,
            f"[{field_name}] must be <= {max_val} (received {val}).",
        )

    return val, None


# ==============================================================================
# 4. CORE ENGINEERING CALCULATION ENGINES (Labs 2, 3, and 8)
# ==============================================================================
def compute_equivalent_circuit(
    S_kva, V_hv, V_lv, oc_side, V_oc, I_oc, P_oc, sc_side, V_sc, I_sc, P_sc
):
    """
    Menu Option 1 Engine (Lab 2):
    Computes OC shunt branch (Rc, Xm), SC series branch (Req, Xeq, Zeq),
    parameters referred to both HV and LV sides, and per-unit impedances.
    Returns (result_dict, error_list).
    """
    errors = []

    # Physical law guard 1: OC real power cannot exceed OC apparent power
    S_oc = V_oc * I_oc
    if P_oc > S_oc + 1e-9:
        errors.append(
            f"[OC PHYSICAL VIOLATION] P_oc ({P_oc:.2f} W) exceeds apparent power "
            f"V_oc * I_oc ({S_oc:.2f} VA), yielding cos(theta0) > 1. Check meter inputs."
        )

    # Physical law guard 2: SC real power cannot exceed SC apparent power (Req <= Zeq)
    S_sc = V_sc * I_sc
    if P_sc > S_sc + 1e-9:
        errors.append(
            f"[SC PHYSICAL VIOLATION] P_sc ({P_sc:.2f} W) exceeds apparent power "
            f"V_sc * I_sc ({S_sc:.2f} VA), causing Req > Zeq (imaginary Xeq). Check meter inputs."
        )

    if errors:
        return None, errors

    a = V_hv / V_lv
    I_hv_rated = (S_kva * 1000.0) / V_hv
    I_lv_rated = (S_kva * 1000.0) / V_lv

    # Open-Circuit Test Calculations
    pf0 = min(max(P_oc / S_oc, 0.0), 1.0)
    I_c = I_oc * pf0
    I_m = math.sqrt(max(I_oc**2 - I_c**2, 0.0))
    Rc_test = (V_oc / I_c) if I_c > 1e-12 else float("inf")
    Xm_test = (V_oc / I_m) if I_m > 1e-12 else float("inf")

    if oc_side == "LV":
        Rc_lv, Xm_lv = Rc_test, Xm_test
        Rc_hv, Xm_hv = Rc_lv * (a**2), Xm_lv * (a**2)
    else:
        Rc_hv, Xm_hv = Rc_test, Xm_test
        Rc_lv, Xm_lv = Rc_hv / (a**2), Xm_hv / (a**2)

    # Short-Circuit Test Calculations
    Zeq_test = V_sc / I_sc
    Req_test = P_sc / (I_sc**2)
    Xeq_test = math.sqrt(max(Zeq_test**2 - Req_test**2, 0.0))

    if sc_side == "HV":
        Req_hv, Xeq_hv, Zeq_hv = Req_test, Xeq_test, Zeq_test
        Req_lv, Xeq_lv, Zeq_lv = Req_hv / (a**2), Xeq_hv / (a**2), Zeq_hv / (a**2)
    else:
        Req_lv, Xeq_lv, Zeq_lv = Req_test, Xeq_test, Zeq_test
        Req_hv, Xeq_hv, Zeq_hv = Req_lv * (a**2), Xeq_lv * (a**2), Zeq_lv * (a**2)

    # Per-unit impedance on transformer rated base
    Z_base_hv = (V_hv**2) / (S_kva * 1000.0)
    R_pu = Req_hv / Z_base_hv
    X_pu = Xeq_hv / Z_base_hv
    Z_pu = Zeq_hv / Z_base_hv

    # Full-load copper loss scaled to rated current (handles I_sc != I_rated accurately)
    P_cu_fl = (I_hv_rated**2) * Req_hv

    return {
        "S_kva": S_kva,
        "V_hv": V_hv,
        "V_lv": V_lv,
        "a": a,
        "I_hv_rated": I_hv_rated,
        "I_lv_rated": I_lv_rated,
        "oc_side": oc_side,
        "sc_side": sc_side,
        "P_oc": P_oc,
        "P_sc": P_sc,
        "P_cu_fl": P_cu_fl,
        "pf0": pf0,
        "I_c": I_c,
        "I_m": I_m,
        "Rc_lv": Rc_lv,
        "Xm_lv": Xm_lv,
        "Rc_hv": Rc_hv,
        "Xm_hv": Xm_hv,
        "Req_hv": Req_hv,
        "Xeq_hv": Xeq_hv,
        "Zeq_hv": Zeq_hv,
        "Req_lv": Req_lv,
        "Xeq_lv": Xeq_lv,
        "Zeq_lv": Zeq_lv,
        "R_pu": R_pu,
        "X_pu": X_pu,
        "Z_pu": Z_pu,
        "Z_base_hv": Z_base_hv,
    }, []


def compute_efficiency_and_vr(
    S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, load_pct, pf, pf_type
):
    """
    Menu Option 2 Engine (Lab 3):
    Computes efficiency, max-efficiency load point, exact phasor voltage
    regulation, and approximate voltage regulation at the specified load & PF.
    """
    x = load_pct / 100.0
    I_lv_rated = (S_kva * 1000.0) / V_lv
    P_cu_fl = (I_lv_rated**2) * Req_lv

    # Operating-point power and efficiency
    P_out = x * (S_kva * 1000.0) * pf
    P_cu = (x**2) * P_cu_fl
    P_in = P_out + P_core + P_cu
    eff_pct = (P_out / P_in) * 100.0 if P_in > 1e-12 and x > 0.0 else 0.0

    # Maximum efficiency condition: P_core = x_max^2 * P_cu_fl
    if P_cu_fl > 1e-12:
        x_max = math.sqrt(P_core / P_cu_fl)
        P_out_max = x_max * (S_kva * 1000.0) * pf
        eff_max_pct = (
            (P_out_max / (P_out_max + 2.0 * P_core)) * 100.0
            if (P_out_max + 2.0 * P_core) > 1e-12
            else 0.0
        )
    else:
        x_max = 0.0
        eff_max_pct = 0.0

    # Voltage Regulation (Exact Phasor & Approximate Formula)
    I_load = x * I_lv_rated
    theta = math.acos(min(max(pf, 0.0), 1.0))

    if pf_type == "Lagging":
        I_phasor = complex(I_load * math.cos(theta), -I_load * math.sin(theta))
        sign = 1.0
    elif pf_type == "Leading":
        I_phasor = complex(I_load * math.cos(theta), I_load * math.sin(theta))
        sign = -1.0
    else:  # Unity
        I_phasor = complex(I_load, 0.0)
        theta = 0.0
        sign = 0.0

    Z_lv = complex(Req_lv, Xeq_lv)
    V_nl_phasor = complex(V_lv, 0.0) + I_phasor * Z_lv
    V_nl_mag = abs(V_nl_phasor)

    vr_exact = ((V_nl_mag - V_lv) / V_lv) * 100.0
    vr_approx = (
        (I_load * (Req_lv * math.cos(theta) + sign * Xeq_lv * math.sin(theta))) / V_lv
    ) * 100.0

    return {
        "x": x,
        "I_lv_rated": I_lv_rated,
        "I_load": I_load,
        "P_out": P_out,
        "P_core": P_core,
        "P_cu": P_cu,
        "P_cu_fl": P_cu_fl,
        "eff_pct": eff_pct,
        "x_max_pct": x_max * 100.0,
        "S_max_kva": x_max * S_kva,
        "eff_max_pct": eff_max_pct,
        "V_nl_mag": V_nl_mag,
        "vr_exact": vr_exact,
        "vr_approx": vr_approx,
    }


def relay_trip_time(I_fault, I_pickup, tds, curve_name):
    """
    Computes inverse-time overcurrent relay (Device 51) operating time in seconds
    using IEEE C37.112 or IEC 60255 equations.
    Returns (time_sec_or_None, M, status_str).
    """
    if I_pickup <= 0.0:
        return None, 0.0, "INVALID PICKUP"

    M = I_fault / I_pickup
    if M <= 1.0:
        return None, M, "NO TRIP (M <= 1.00)"

    c = RELAY_CURVES[curve_name]
    if c["std"] == "IEEE":
        denom = (M ** c["p"]) - 1.0
        if denom <= 1e-12:
            return None, M, "NO TRIP (NEAR PICKUP)"
        t = tds * ((c["A"] / denom) + c["B"])
    else:
        denom = (M ** c["alpha"]) - 1.0
        if denom <= 1e-12:
            return None, M, "NO TRIP (NEAR PICKUP)"
        t = tds * (c["k"] / denom)

    return t, M, "TRIP"


def compute_protection_coordination(
    S_kva,
    V_hv,
    V_lv,
    Z_pu,
    Z_src_pu,
    inrush_mult,
    curve_name,
    sec_pickup_lv,
    sec_tds,
    pri_pickup_hv,
    pri_tds,
    I_fault_hv,
    cti_req,
):
    """
    Menu Option 3 Engine (Lab 8):
    Evaluates transformer bolted fault current, PEC Art. 450.3 OCPD limits,
    primary vs. secondary relay coordination margin (CTI), inrush immunity,
    and ANSI/IEEE C57.109 thermal withstand compliance.
    """
    a = V_hv / V_lv
    I_fla_hv = (S_kva * 1000.0) / V_hv
    I_fla_lv = (S_kva * 1000.0) / V_lv

    Z_total_pu = Z_pu + Z_src_pu
    I_bolted_hv = I_fla_hv / Z_total_pu if Z_total_pu > 1e-9 else float("inf")
    I_bolted_lv = I_bolted_hv * a

    # Refer secondary relay pickup to HV side for common-voltage comparison
    sec_pickup_hv = sec_pickup_lv / a

    # Calculate trip times at the evaluated fault current (HV basis)
    t_sec, M_sec, st_sec = relay_trip_time(I_fault_hv, sec_pickup_hv, sec_tds, curve_name)
    t_pri, M_pri, st_pri = relay_trip_time(I_fault_hv, pri_pickup_hv, pri_tds, curve_name)

    # Check primary relay immunity at magnetizing inrush (t = 0.1 s reference)
    I_inrush_hv = inrush_mult * I_fla_hv
    t_inrush, M_inrush, _ = relay_trip_time(
        I_inrush_hv, pri_pickup_hv, pri_tds, curve_name
    )
    inrush_ok = (t_inrush is None) or (t_inrush > 0.1)

    # Check primary relay thermal withstand at bolted fault (t = 2.0 s ANSI Cat I/II)
    t_bolted_pri, _, _ = relay_trip_time(
        I_bolted_hv, pri_pickup_hv, pri_tds, curve_name
    )
    thermal_ok = (t_bolted_pri is not None) and (t_bolted_pri <= 2.0)

    # PEC / NEC Art. 450.3 guideline limits
    pec_sec_max_lv = 1.25 * I_fla_lv
    pec_pri_max_hv = 2.50 * I_fla_hv

    # Coordination Time Interval (CTI) verdict & auto-recommended Primary TDS
    rec_pri_tds = None
    if t_sec is None or t_pri is None:
        delta_t = None
        verdict = "NO-TRIP CONDITION"
        verdict_level = "ERR"
        advisory = (
            "One or both relays failed to trip (M <= 1.0). Lower relay pickup "
            "below fault current or verify fault current magnitude."
        )
    else:
        delta_t = t_pri - t_sec
        target_t_pri = t_sec + cti_req
        c = RELAY_CURVES[curve_name]
        if c["std"] == "IEEE":
            unit_t = (c["A"] / ((M_pri ** c["p"]) - 1.0)) + c["B"]
        else:
            unit_t = c["k"] / ((M_pri ** c["alpha"]) - 1.0)
        rec_pri_tds = target_t_pri / unit_t if unit_t > 1e-12 else None

        if delta_t < 0.0:
            verdict = "CRITICAL MISCOORDINATION (PRIMARY TRIPS FIRST)"
            verdict_level = "ERR"
            advisory = (
                f"Primary trips {abs(delta_t):.3f} s BEFORE secondary. "
                f"Increase Primary TDS to >= {rec_pri_tds:.2f} to achieve {cti_req:.2f} s CTI."
            )
        elif delta_t < cti_req:
            verdict = "INSUFFICIENT CTI MARGIN"
            verdict_level = "WARN"
            advisory = (
                f"Margin {delta_t:.3f} s is below required CTI ({cti_req:.2f} s). "
                f"Increase Primary TDS to >= {rec_pri_tds:.2f}."
            )
        elif not inrush_ok:
            verdict = "COORDINATED — INRUSH NUISANCE TRIP RISK"
            verdict_level = "WARN"
            advisory = (
                f"CTI is met ({delta_t:.3f} s), but primary trips in {t_inrush:.3f} s "
                f"at {inrush_mult:.1f}x inrush (<= 0.10 s). Raise primary pickup or TDS."
            )
        elif not thermal_ok:
            verdict = "COORDINATED — THERMAL DAMAGE RISK"
            verdict_level = "WARN"
            advisory = (
                f"CTI is met ({delta_t:.3f} s), but primary trip at bolted fault "
                f"({t_bolted_pri:.3f} s) exceeds 2.0 s ANSI withstand limit."
            )
        else:
            verdict = "FULLY COORDINATED & PROTECTED"
            verdict_level = "OK"
            advisory = (
                f"CTI margin ({delta_t:.3f} s >= {cti_req:.2f} s), inrush immunity, "
                "and ANSI 2.0 s thermal withstand are all satisfied."
            )

    return {
        "I_fla_hv": I_fla_hv,
        "I_fla_lv": I_fla_lv,
        "I_bolted_hv": I_bolted_hv,
        "I_bolted_lv": I_bolted_lv,
        "I_inrush_hv": I_inrush_hv,
        "sec_pickup_hv": sec_pickup_hv,
        "M_sec": M_sec,
        "M_pri": M_pri,
        "t_sec": t_sec,
        "t_pri": t_pri,
        "st_sec": st_sec,
        "st_pri": st_pri,
        "delta_t": delta_t,
        "rec_pri_tds": rec_pri_tds,
        "t_inrush": t_inrush,
        "inrush_ok": inrush_ok,
        "t_bolted_pri": t_bolted_pri,
        "thermal_ok": thermal_ok,
        "pec_sec_max_lv": pec_sec_max_lv,
        "pec_pri_max_hv": pec_pri_max_hv,
        "verdict": verdict,
        "verdict_level": verdict_level,
        "advisory": advisory,
    }


# ==============================================================================
# 5. HUD MATPLOTLIB VISUALIZERS (Preserving app (1).py Aesthetic)
# ==============================================================================
def draw_magnetic_core(Vp, Vs, turns_ratio):
    """Magnetic core schematic directly adapted from app (1).py HUD design."""
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    fig.patch.set_facecolor("#08111D")
    ax.set_facecolor("#08111D")
    ax.axis("off")

    C_CYAN, C_ORANGE, C_CORE, C_BORDER = "#00E5FF", "#FF8C00", "#111827", "#1F2937"

    for x in np.arange(0, 9, 0.5):
        for y in np.arange(0, 4.5, 0.5):
            ax.plot(x, y, marker=".", color="#005577", markersize=1, alpha=0.45)

    ax.add_patch(
        patches.Rectangle((1.5, 0.6), 5.0, 2.8, fill=False, ec=C_CYAN, ls=":", lw=1.5)
    )
    ax.add_patch(
        patches.Rectangle((2.0, 1.0), 4.0, 2.0, fill=True, fc=C_CORE, ec=C_BORDER, lw=2)
    )
    ax.add_patch(
        patches.Rectangle((2.8, 1.4), 2.4, 1.2, fill=True, fc="#08111D", ec=C_BORDER, lw=2)
    )

    for i in np.linspace(0.8, 3.2, 12):
        ax.add_patch(
            patches.Ellipse((2.0, i), width=0.8, height=0.15, fc=C_ORANGE, ec="black", lw=1)
        )
    for i in np.linspace(1.2, 2.8, 8):
        ax.add_patch(
            patches.Ellipse((6.0, i), width=0.8, height=0.15, fc=C_ORANGE, ec="black", lw=1)
        )

    ax.plot([1.0, 1.6], [3.2, 3.2], color=C_CYAN, lw=2, marker="o", markevery=[0])
    ax.plot([1.0, 1.6], [0.8, 0.8], color=C_CYAN, lw=2, marker="o", markevery=[0])
    ax.plot([6.4, 7.0], [2.8, 2.8], color=C_CYAN, lw=2, marker="o", markevery=[1])
    ax.plot([6.4, 7.0], [1.2, 1.2], color=C_CYAN, lw=2, marker="o", markevery=[1])

    ax.text(
        4.0,
        2.0,
        "Φ FLUX",
        color=C_CYAN,
        ha="center",
        va="center",
        bbox=dict(facecolor="#08111D", edgecolor=C_CYAN, boxstyle="square,pad=0.3"),
    )

    primary_turns = int(100 * turns_ratio)
    ax.text(
        0.85,
        2.0,
        f"PRIMARY (HV)\nTURNS: {primary_turns} T\nRATED: {Vp:.0f} V",
        color=C_CYAN,
        ha="right",
        va="center",
        fontsize=8.5,
    )
    ax.text(
        7.15,
        2.0,
        f"SECONDARY (LV)\nTURNS: 100 T\nRATED: {Vs:.0f} V",
        color=C_CYAN,
        ha="left",
        va="center",
        fontsize=8.5,
    )
    ax.text(
        0.5,
        0.15,
        "SYS.ID: BSEE-EE322L // MAGNETIC CORE TELEMETRY: ACTIVE",
        color="#4B6E8C",
        fontsize=8,
    )
    ax.set_xlim(-0.8, 8.8)
    ax.set_ylim(0.0, 4.1)
    fig.tight_layout()
    return fig


def draw_efficiency_vr_charts(
    S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, cur_load, cur_pf, cur_pf_type
):
    """Dual HUD plots for Module 2: Efficiency vs. Load and VR vs. Load."""
    loads = np.linspace(1.0, 125.0, 125)
    eff_vals = []
    vr_lag, vr_uni, vr_lead = [], [], []

    for ld in loads:
        r_cur = compute_efficiency_and_vr(
            S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, ld, cur_pf, cur_pf_type
        )
        eff_vals.append(r_cur["eff_pct"])
        vr_lag.append(
            compute_efficiency_and_vr(
                S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, ld, cur_pf, "Lagging"
            )["vr_exact"]
        )
        vr_uni.append(
            compute_efficiency_and_vr(
                S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, ld, 1.0, "Unity"
            )["vr_exact"]
        )
        vr_lead.append(
            compute_efficiency_and_vr(
                S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, ld, cur_pf, "Leading"
            )["vr_exact"]
        )

    cur_res = compute_efficiency_and_vr(
        S_kva, V_hv, V_lv, P_core, Req_lv, Xeq_lv, cur_load, cur_pf, cur_pf_type
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
    fig.patch.set_facecolor("#08111D")

    for ax in (ax1, ax2):
        ax.set_facecolor("#050A12")
        ax.tick_params(colors="#00E5FF", labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#005577")
        ax.grid(True, color="#00334D", linestyle=":", linewidth=0.8)

    # Subplot 1: Efficiency vs Load
    ax1.plot(loads, eff_vals, color="#00E5FF", lw=2, label=f"Efficiency (PF={cur_pf:.2f})")
    ax1.scatter(
        [cur_load],
        [cur_res["eff_pct"]],
        color="#00FF00",
        s=55,
        zorder=5,
        label=f"Op Point ({cur_res['eff_pct']:.2f}%)",
    )
    if 0 < cur_res["x_max_pct"] <= 125:
        ax1.scatter(
            [cur_res["x_max_pct"]],
            [cur_res["eff_max_pct"]],
            color="#FF8C00",
            marker="^",
            s=65,
            zorder=5,
            label=f"Max η @ {cur_res['x_max_pct']:.1f}%",
        )
    ax1.set_title("EFFICIENCY VS. LOAD (%)", color="#00E5FF", fontsize=10)
    ax1.set_xlabel("Load (%)", color="#4B6E8C", fontsize=9)
    ax1.set_ylabel("Efficiency (%)", color="#4B6E8C", fontsize=9)
    ax1.legend(facecolor="#08111D", edgecolor="#005577", labelcolor="#FFFFFF", fontsize=8)

    # Subplot 2: Voltage Regulation vs Load
    ax2.plot(loads, vr_lag, color="#FF8C00", lw=1.8, label=f"Lagging (PF={cur_pf:.2f})")
    ax2.plot(loads, vr_uni, color="#00E5FF", lw=1.5, ls="--", label="Unity (PF=1.00)")
    ax2.plot(loads, vr_lead, color="#00FF00", lw=1.8, label=f"Leading (PF={cur_pf:.2f})")
    ax2.axhline(0, color="#4B6E8C", lw=0.8)
    ax2.scatter([cur_load], [cur_res["vr_exact"]], color="#FFFFFF", s=55, zorder=5)
    ax2.set_title("VOLTAGE REGULATION VS. LOAD (%)", color="#00E5FF", fontsize=10)
    ax2.set_xlabel("Load (%)", color="#4B6E8C", fontsize=9)
    ax2.set_ylabel("VR (%)", color="#4B6E8C", fontsize=9)
    ax2.legend(facecolor="#08111D", edgecolor="#005577", labelcolor="#FFFFFF", fontsize=8)

    fig.tight_layout()
    return fig


def draw_tcc_plot(res, pri_pickup_hv, pri_tds, sec_tds, curve_name, I_fault_hv):
    """Log-Log Time-Current Characteristic (TCC) plot for Module 3 (Lab 8)."""
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    fig.patch.set_facecolor("#08111D")
    ax.set_facecolor("#050A12")

    sec_p = res["sec_pickup_hv"]
    I_min = max(min(sec_p, pri_pickup_hv) * 0.8, 0.5)
    I_max = max(res["I_bolted_hv"], I_fault_hv, res["I_inrush_hv"]) * 1.8

    # Plot Secondary Curve (referred to HV Amps)
    I_sec_grid = np.logspace(math.log10(sec_p * 1.05), math.log10(I_max), 250)
    t_sec_curve = [relay_trip_time(i, sec_p, sec_tds, curve_name)[0] for i in I_sec_grid]
    ax.loglog(
        I_sec_grid, t_sec_curve, color="#00E5FF", lw=2.2, label="Secondary Relay (HV Ref.)"
    )

    # Plot Primary Curve (HV Amps)
    I_pri_grid = np.logspace(math.log10(pri_pickup_hv * 1.05), math.log10(I_max), 250)
    t_pri_curve = [
        relay_trip_time(i, pri_pickup_hv, pri_tds, curve_name)[0] for i in I_pri_grid
    ]
    ax.loglog(I_pri_grid, t_pri_curve, color="#FF8C00", lw=2.2, label="Primary Relay (51)")

    # Reference points: Inrush (0.1 s) & ANSI Thermal Withstand (2.0 s)
    ax.scatter(
        [res["I_inrush_hv"]],
        [0.1],
        color="#00FF00",
        marker="D",
        s=70,
        zorder=6,
        label=f"Inrush ({res['I_inrush_hv']:.1f} A @ 0.1 s)",
    )
    ax.scatter(
        [res["I_bolted_hv"]],
        [2.0],
        color="#FF3B5C",
        marker="X",
        s=85,
        zorder=6,
        label=f"ANSI Thermal Limit ({res['I_bolted_hv']:.1f} A @ 2.0 s)",
    )

    # Fault Current Vertical Line & Operating Points
    ax.axvline(
        I_fault_hv,
        color="#FFFFFF",
        ls="--",
        lw=1.2,
        alpha=0.8,
        label=f"Test Fault ({I_fault_hv:.1f} A HV)",
    )
    if res["t_sec"] is not None:
        ax.scatter([I_fault_hv], [res["t_sec"]], color="#00E5FF", s=60, zorder=7)
    if res["t_pri"] is not None:
        ax.scatter([I_fault_hv], [res["t_pri"]], color="#FF8C00", s=60, zorder=7)

    ax.set_xlim(I_min, I_max)
    ax.set_ylim(0.02, 100.0)
    ax.tick_params(colors="#00E5FF", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#005577")
    ax.grid(True, which="both", color="#00334D", linestyle=":", linewidth=0.7)
    ax.set_title(
        f"TIME-CURRENT COORDINATION (TCC) // {curve_name.upper()} (HV CURRENT BASIS)",
        color="#00E5FF",
        fontsize=10,
    )
    ax.set_xlabel("Current Referred to HV Side (Amps, log)", color="#4B6E8C", fontsize=9)
    ax.set_ylabel("Operating Time (Seconds, log)", color="#4B6E8C", fontsize=9)
    ax.legend(
        facecolor="#08111D",
        edgecolor="#005577",
        labelcolor="#FFFFFF",
        fontsize=8,
        loc="upper right",
    )
    fig.tight_layout()
    return fig


# ==============================================================================
# 6. HUD HELPER COMPONENTS & SESSION STATE MANAGEMENT
# ==============================================================================
def metric_hud(label, value, unit, value_color="#FFFFFF"):
    return f"""
    <div class="hud-panel">
        <div class="output-label">{label}</div>
        <div class="output-value" style="color:{value_color};">
            {value} <span class="output-unit">{unit}</span>
        </div>
    </div>
    """


def show_validation_errors(errors):
    err_lines = "<br>".join(f"&gt;&gt; {e}" for e in errors)
    st.markdown(
        f"""
        <div class="hud-alert-err">
            <b>[ INPUT VALIDATION REJECTED — RETRY REQUIRED ]</b><br><br>
            {err_lines}
        </div>
        """,
        unsafe_allow_html=True,
    )


def init_state():
    """Initializes persistent parameters across menu switches using DS1 as default."""
    if "preset_ver" not in st.session_state:
        st.session_state["preset_ver"] = 0
    if "active_ds" not in st.session_state:
        st.session_state["active_ds"] = "DS1"
    if "params" not in st.session_state:
        load_dataset_into_state("DS1", rerun=False)


def load_dataset_into_state(ds_key, rerun=True):
    ds = DATASETS[ds_key]
    st.session_state["active_ds"] = ds_key
    st.session_state["params"] = {
        "S_rated": ds["S_rated"],
        "V_HV": ds["V_HV"],
        "V_LV": ds["V_LV"],
        "oc_side": ds["oc_side"],
        "V_oc": ds["V_oc"],
        "I_oc": ds["I_oc"],
        "P_oc": ds["P_oc"],
        "sc_side": ds["sc_side"],
        "V_sc": ds["V_sc"],
        "I_sc": ds["I_sc"],
        "P_sc": ds["P_sc"],
        "load_pct": ds["load_pct"],
        "pf": ds["pf"],
        "pf_type": ds["pf_type"],
        "Z_src_pu": "0.00",
        "inrush_mult": "8.0",
        "curve_name": "IEEE Very Inverse",
        "sec_pickup_lv": ds["sec_pickup_lv"],
        "sec_tds": ds["sec_tds"],
        "pri_pickup_hv": ds["pri_pickup_hv"],
        "pri_tds": ds["pri_tds"],
        "I_fault_hv": "AUTO",
        "cti_req": ds["cti_req"],
    }
    st.session_state["preset_ver"] = st.session_state.get("preset_ver", 0) + 1
    if rerun:
        st.rerun()


def hud_text_input(label, param_key):
    """Renders a text input synchronized with persistent session state."""
    ver = st.session_state["preset_ver"]
    val = st.text_input(
        label,
        value=st.session_state["params"][param_key],
        key=f"w_{param_key}_{ver}",
    )
    st.session_state["params"][param_key] = val
    return val


def validate_module1_inputs(p):
    """Validates all inputs required for Equivalent Circuit computation."""
    errors = []
    S_kva, e = parse_float(p["S_rated"], "Rated Power (kVA)", strictly_positive=True)
    if e:
        errors.append(e)
    V_hv, e = parse_float(p["V_HV"], "Primary Voltage HV (V)", strictly_positive=True)
    if e:
        errors.append(e)
    V_lv, e = parse_float(p["V_LV"], "Secondary Voltage LV (V)", strictly_positive=True)
    if e:
        errors.append(e)
    V_oc, e = parse_float(p["V_oc"], "Voc (V)", strictly_positive=True)
    if e:
        errors.append(e)
    I_oc, e = parse_float(p["I_oc"], "Ioc (A)", strictly_positive=True)
    if e:
        errors.append(e)
    P_oc, e = parse_float(p["P_oc"], "Poc (W)", min_val=0.0)
    if e:
        errors.append(e)
    V_sc, e = parse_float(p["V_sc"], "Vsc (V)", strictly_positive=True)
    if e:
        errors.append(e)
    I_sc, e = parse_float(p["I_sc"], "Isc (A)", strictly_positive=True)
    if e:
        errors.append(e)
    P_sc, e = parse_float(p["P_sc"], "Psc (W)", min_val=0.0)
    if e:
        errors.append(e)

    if errors:
        return None, errors

    return compute_equivalent_circuit(
        S_kva, V_hv, V_lv, p["oc_side"], V_oc, I_oc, P_oc, p["sc_side"], V_sc, I_sc, P_sc
    )


# ==============================================================================
# 7. AUTOMATED ROBUSTNESS SELF-TEST SUITE (Rubric 1 Verification)
# ==============================================================================
def run_robustness_self_tests():
    """Executes 7 genuinely different invalid/edge-case tests against the live engine."""
    tests = []

    # Test 1: Non-numeric text input
    v, err = parse_float("abc", "Voc (V)", strictly_positive=True)
    tests.append({
        "Test ID": "T-01",
        "Failure Class": "Non-numeric string ('abc')",
        "Expected": "Rejected cleanly; prompt retry",
        "Actual": err if err else f"Accepted {v}",
        "Status": "PASS" if (v is None and err) else "FAIL",
    })

    # Test 2: Zero division trap
    v, err = parse_float("0", "Isc (A)", strictly_positive=True)
    tests.append({
        "Test ID": "T-02",
        "Failure Class": "Zero value (Isc = 0)",
        "Expected": "Rejected; prevents Zeq = V/0 crash",
        "Actual": err if err else f"Accepted {v}",
        "Status": "PASS" if (v is None and err) else "FAIL",
    })

    # Test 3: Negative rating
    v, err = parse_float("-50", "Rated Power (kVA)", strictly_positive=True)
    tests.append({
        "Test ID": "T-03",
        "Failure Class": "Negative physical input (-50 kVA)",
        "Expected": "Rejected; strictly positive required",
        "Actual": err if err else f"Accepted {v}",
        "Status": "PASS" if (v is None and err) else "FAIL",
    })

    # Test 4: Physically impossible OC data (Poc > Voc * Ioc)
    res, errs = compute_equivalent_circuit(
        10, 2400, 240, "LV", 240, 3.2, 5000, "HV", 96, 4.17, 240
    )
    tests.append({
        "Test ID": "T-04",
        "Failure Class": "OC power violation (Poc > Voc*Ioc)",
        "Expected": "Flag cos(theta0) > 1; no sqrt(-x) crash",
        "Actual": errs[0] if errs else "Uncaught",
        "Status": "PASS" if (res is None and len(errs) > 0) else "FAIL",
    })

    # Test 5: Physically impossible SC data (Psc > Vsc * Isc -> Req > Zeq)
    res, errs = compute_equivalent_circuit(
        10, 2400, 240, "LV", 240, 3.2, 180, "HV", 96, 4.17, 9000
    )
    tests.append({
        "Test ID": "T-05",
        "Failure Class": "SC power violation (Req > Zeq)",
        "Expected": "Flag imaginary Xeq; no crash",
        "Actual": errs[0] if errs else "Uncaught",
        "Status": "PASS" if (res is None and len(errs) > 0) else "FAIL",
    })

    # Test 6: Power factor out of bounds (> 1.0) & zero-load boundary
    v_pf, err_pf = parse_float("1.35", "Power Factor", min_val=0.01, max_val=1.0)
    r_zero = compute_efficiency_and_vr(10, 2400, 240, 180, 0.138, 0.184, 0.0, 0.8, "Lagging")
    ok6 = (v_pf is None and err_pf is not None) and (r_zero["eff_pct"] == 0.0)
    tests.append({
        "Test ID": "T-06",
        "Failure Class": "PF > 1.0 & 0% No-Load boundary",
        "Expected": "Reject PF=1.35; 0% load gives η=0.00%",
        "Actual": f"PF rejected; 0% load η={r_zero['eff_pct']:.2f}%, VR={r_zero['vr_exact']:.2f}%",
        "Status": "PASS" if ok6 else "FAIL",
    })

    # Test 7: Relay singularity (Fault <= Pickup -> M <= 1.0)
    t_trip, M_val, status = relay_trip_time(5.0, 10.0, 1.0, "IEEE Very Inverse")
    tests.append({
        "Test ID": "T-07",
        "Failure Class": "Relay M <= 1.0 singularity",
        "Expected": "Return NO TRIP; avoid M^p - 1 <= 0 error",
        "Actual": f"M={M_val:.2f}, Status={status}, t={t_trip}",
        "Status": "PASS" if (t_trip is None and "NO TRIP" in status) else "FAIL",
    })

    return pd.DataFrame(tests)


# ==============================================================================
# 8. MAIN HUD APPLICATION & MENU ROUTER
# ==============================================================================
init_state()

# Top HUD Banner
st.markdown(
    """
<div class="hud-header">
    <div class="hud-title-main">/// BSEE TRANSFORMER &amp; PROTECTION ADVISOR (EE 322L)</div>
    <div class="hud-status">BICOL UNIVERSITY | SYSTEM: ONLINE | VALIDATION SHIELD: ACTIVE</div>
</div>
""",
    unsafe_allow_html=True,
)

# Preset Dataset Bar (3 Datasets)
st.markdown(
    '<div class="bracket-header">[ QUICK-LOAD VALIDATION DATASETS ]</div>',
    unsafe_allow_html=True,
)
b1, b2, b3 = st.columns(3)
with b1:
    if st.button("LOAD DS1: CHAPMAN EX 2-2 (20 kVA)"):
        load_dataset_into_state("DS1")
with b2:
    if st.button("LOAD DS2: FITZGERALD EX 2.4 (50 kVA)"):
        load_dataset_into_state("DS2")
with b3:
    if st.button("LOAD DS3: BSEE LAB [ASSUMED] (10 kVA)"):
        load_dataset_into_state("DS3")

active_ds_info = DATASETS[st.session_state["active_ds"]]
st.markdown(
    f"<div style='font-size:12px; color:#4B6E8C; margin-bottom:10px;'>"
    f"ACTIVE SOURCE: <span style='color:#00E5FF;'>{active_ds_info['source']}</span></div>",
    unsafe_allow_html=True,
)

# Main Menu Selector (All 3 Required Rubric Options + Verification Console)
menu_choice = st.radio(
    "SELECT ADVISOR MODULE",
    [
        "[01] EQUIVALENT CIRCUIT (LAB 2)",
        "[02] EFFICIENCY & VOLTAGE REG (LAB 3)",
        "[03] PROTECTION COORDINATION (LAB 8)",
        "[04] ROBUSTNESS & DATASET VALIDATION",
    ],
    horizontal=True,
)
st.markdown("<hr style='border-color:#005577; margin:6px 0 14px 0;'>", unsafe_allow_html=True)

p = st.session_state["params"]


# ------------------------------------------------------------------------------
# MENU OPTION 1: EQUIVALENT CIRCUIT (LAB 2 — OC & SC TESTS)
# ------------------------------------------------------------------------------
if menu_choice == "[01] EQUIVALENT CIRCUIT (LAB 2)":
    top_left, top_mid, top_right = st.columns([1.8, 1.1, 1.1])

    with top_mid:
        st.markdown(
            '<div class="bracket-header">[ NAMEPLATE PARAMETERS ]</div>',
            unsafe_allow_html=True,
        )
        hud_text_input("RATED POWER (kVA)", "S_rated")
        hud_text_input("PRIMARY VOLTAGE HV (V)", "V_HV")
        hud_text_input("SECONDARY VOLTAGE LV (V)", "V_LV")

    bot_left, bot_right = st.columns([1.8, 2.2])

    with bot_left:
        st.markdown(
            '<div class="bracket-header">[ LABORATORY SENSOR DATA ENTRY ]</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                "<span style='color:#00E5FF; font-size:12px;'>OPEN CIRCUIT TEST</span>",
                unsafe_allow_html=True,
            )
            p["oc_side"] = st.selectbox(
                "OC Test Side",
                ["LV", "HV"],
                index=0 if p["oc_side"] == "LV" else 1,
                key=f"w_oc_side_{st.session_state['preset_ver']}",
            )
            hud_text_input("Voc (Volts)", "V_oc")
            hud_text_input("Ioc (Amps)", "I_oc")
            hud_text_input("Poc (Watts)", "P_oc")

        with c2:
            st.markdown(
                "<span style='color:#FF8C00; font-size:12px;'>SHORT CIRCUIT TEST</span>",
                unsafe_allow_html=True,
            )
            p["sc_side"] = st.selectbox(
                "SC Test Side",
                ["HV", "LV"],
                index=0 if p["sc_side"] == "HV" else 1,
                key=f"w_sc_side_{st.session_state['preset_ver']}",
            )
            hud_text_input("Vsc (Volts)", "V_sc")
            hud_text_input("Isc (Amps)", "I_sc")
            hud_text_input("Psc (Watts)", "P_sc")

        st.markdown(
            '<div class="live-status">&gt;&gt; REAL-TIME VALIDATION &amp; TELEMETRY ACTIVE &lt;&lt;</div>',
            unsafe_allow_html=True,
        )

    eq_res, eq_errors = validate_module1_inputs(p)

    if eq_errors:
        with top_left:
            st.markdown(
                '<div class="bracket-header">[ MAGNETIC CIRCUIT VISUALIZATION ]</div>',
                unsafe_allow_html=True,
            )
            show_validation_errors(eq_errors)
        with top_right:
            st.markdown(
                metric_hud("SYSTEM STATUS", "FAULT", "CHECK INPUT", "#FF3B5C"),
                unsafe_allow_html=True,
            )
        with bot_right:
            st.markdown(
                '<div class="bracket-header">[ EQUIVALENT CIRCUIT OUTPUT ]</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="hud-panel">Computation paused until all input errors are corrected.</div>',
                unsafe_allow_html=True,
            )
    else:
        with top_left:
            st.markdown(
                '<div class="bracket-header">[ MAGNETIC CIRCUIT VISUALIZATION ]</div>',
                unsafe_allow_html=True,
            )
            fig = draw_magnetic_core(eq_res["V_hv"], eq_res["V_lv"], eq_res["a"])
            st.pyplot(fig)
            plt.close(fig)

        with top_right:
            st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
            st.markdown(
                metric_hud("TURNS RATIO (a = V_HV/V_LV)", f"{eq_res['a']:.2f}", ": 1"),
                unsafe_allow_html=True,
            )
            st.markdown(
                metric_hud("NO-LOAD POWER FACTOR", f"{eq_res['pf0']:.3f}", "lag"),
                unsafe_allow_html=True,
            )
            st.markdown(
                metric_hud("IMPEDANCE (%Z)", f"{eq_res['Z_pu']*100:.2f}", "%"),
                unsafe_allow_html=True,
            )

        with bot_right:
            st.markdown(
                '<div class="bracket-header">[ LAB 2 EQUIVALENT CIRCUIT PARAMETERS ]</div>',
                unsafe_allow_html=True,
            )
            rc_hv_str = f"{eq_res['Rc_hv']:,.2f} Ω" if math.isfinite(eq_res["Rc_hv"]) else "∞ Ω"
            xm_hv_str = f"{eq_res['Xm_hv']:,.2f} Ω" if math.isfinite(eq_res["Xm_hv"]) else "∞ Ω"
            rc_lv_str = f"{eq_res['Rc_lv']:,.2f} Ω" if math.isfinite(eq_res["Rc_lv"]) else "∞ Ω"
            xm_lv_str = f"{eq_res['Xm_lv']:,.2f} Ω" if math.isfinite(eq_res["Xm_lv"]) else "∞ Ω"

            out_html = f"""
            <div class="hud-panel" style="color:#4B6E8C; font-size:13px; line-height:1.6;">
                <span style="color:#00FF00;">&gt;&gt; MATRIX SOLVER OK // RATED I_HV={eq_res['I_hv_rated']:.2f} A | I_LV={eq_res['I_lv_rated']:.2f} A</span><br><br>
                <span style="color:#00E5FF;">[ REFERRED TO HV SIDE (PRIMARY) ]</span><br>
                Core Resistance (Rc_HV) : <span style="color:#FFFFFF;">{rc_hv_str}</span><br>
                Mag Reactance   (Xm_HV) : <span style="color:#FFFFFF;">{xm_hv_str}</span><br>
                Equiv Resist   (Req_HV) : <span style="color:#FFFFFF;">{eq_res['Req_hv']:.4f} Ω</span><br>
                Equiv React    (Xeq_HV) : <span style="color:#FFFFFF;">{eq_res['Xeq_hv']:.4f} Ω</span><br>
                Equiv Imped    (Zeq_HV) : <span style="color:#FFFFFF;">{eq_res['Zeq_hv']:.4f} Ω</span><br><br>
                <span style="color:#FF8C00;">[ REFERRED TO LV SIDE (SECONDARY) ]</span><br>
                Core Resistance (Rc_LV) : <span style="color:#FFFFFF;">{rc_lv_str}</span><br>
                Mag Reactance   (Xm_LV) : <span style="color:#FFFFFF;">{xm_lv_str}</span><br>
                Equiv Resist   (Req_LV) : <span style="color:#FFFFFF;">{eq_res['Req_lv']:.5f} Ω</span><br>
                Equiv React    (Xeq_LV) : <span style="color:#FFFFFF;">{eq_res['Xeq_lv']:.5f} Ω</span><br>
                Equiv Imped    (Zeq_LV) : <span style="color:#FFFFFF;">{eq_res['Zeq_lv']:.5f} Ω</span><br><br>
                <span style="color:#00E5FF;">[ PER-UNIT BASE (Z_base_HV = {eq_res['Z_base_hv']:.2f} Ω) ]</span><br>
                R_pu = <span style="color:#FFFFFF;">{eq_res['R_pu']:.4f} pu</span> |
                X_pu = <span style="color:#FFFFFF;">{eq_res['X_pu']:.4f} pu</span> |
                Z_pu = <span style="color:#FFFFFF;">{eq_res['Z_pu']:.4f} pu</span>
            </div>
            """
            st.markdown(out_html, unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# MENU OPTION 2: EFFICIENCY & VOLTAGE REGULATION (LAB 3)
# ------------------------------------------------------------------------------
elif menu_choice == "[02] EFFICIENCY & VOLTAGE REG (LAB 3)":
    eq_res, eq_errors = validate_module1_inputs(p)

    col_in, col_out = st.columns([1.1, 2.5])

    with col_in:
        st.markdown(
            '<div class="bracket-header">[ LAB 3 LOAD PARAMETERS ]</div>',
            unsafe_allow_html=True,
        )
        hud_text_input("LOAD PERCENTAGE (0 - 200%)", "load_pct")
        hud_text_input("LOAD POWER FACTOR (0.01 - 1.00)", "pf")
        p["pf_type"] = st.selectbox(
            "POWER FACTOR TYPE",
            ["Lagging", "Unity", "Leading"],
            index=["Lagging", "Unity", "Leading"].index(p["pf_type"]),
            key=f"w_pf_type_{st.session_state['preset_ver']}",
        )

        st.markdown(
            """
            <div class="hud-panel" style="font-size:12px; color:#4B6E8C; margin-top:10px;">
                <span style="color:#00E5FF;">[ DATA LINK ]</span><br>
                Automatically inherits validated Req, Xeq, and P_oc from Module [01].
                Core loss P_core = P_oc is ASSUMED constant at rated voltage (standard Lab 3 model).
            </div>
            """,
            unsafe_allow_html=True,
        )

    m2_errors = list(eq_errors)
    load_val, e = parse_float(p["load_pct"], "Load Percentage (%)", min_val=0.0, max_val=200.0)
    if e:
        m2_errors.append(e)
    pf_val, e = parse_float(p["pf"], "Power Factor", min_val=0.01, max_val=1.0)
    if e:
        m2_errors.append(e)
    if p["pf_type"] == "Unity" and pf_val is not None and abs(pf_val - 1.0) > 1e-6:
        pf_val = 1.0

    with col_out:
        st.markdown(
            '<div class="bracket-header">[ EFFICIENCY &amp; VOLTAGE REGULATION TELEMETRY ]</div>',
            unsafe_allow_html=True,
        )
        if m2_errors:
            show_validation_errors(m2_errors)
        else:
            ev = compute_efficiency_and_vr(
                eq_res["S_kva"],
                eq_res["V_hv"],
                eq_res["V_lv"],
                eq_res["P_oc"],
                eq_res["Req_lv"],
                eq_res["Xeq_lv"],
                load_val,
                pf_val,
                p["pf_type"],
            )

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.markdown(metric_hud("EFFICIENCY (η)", f"{ev['eff_pct']:.2f}", "%"), unsafe_allow_html=True)
            with m2:
                st.markdown(metric_hud("MAX EFFICIENCY", f"{ev['eff_max_pct']:.2f}", "%"), unsafe_allow_html=True)
            with m3:
                st.markdown(metric_hud("EXACT VR", f"{ev['vr_exact']:+.2f}", "%"), unsafe_allow_html=True)
            with m4:
                st.markdown(metric_hud("APPROX VR", f"{ev['vr_approx']:+.2f}", "%"), unsafe_allow_html=True)

            fig = draw_efficiency_vr_charts(
                eq_res["S_kva"],
                eq_res["V_hv"],
                eq_res["V_lv"],
                eq_res["P_oc"],
                eq_res["Req_lv"],
                eq_res["Xeq_lv"],
                load_val,
                pf_val,
                p["pf_type"],
            )
            st.pyplot(fig)
            plt.close(fig)

            st.markdown(
                f"""
                <div class="hud-panel" style="font-size:13px; color:#4B6E8C; line-height:1.6;">
                    <span style="color:#00FF00;">&gt;&gt; OPERATING POINT SUMMARY ({load_val:.1f}% LOAD @ PF {pf_val:.2f} {p['pf_type'].upper()})</span><br>
                    Output Power (P_out)      : <span style="color:#FFFFFF;">{ev['P_out']:,.2f} W</span> |
                    Core Loss (P_core)        : <span style="color:#FFFFFF;">{ev['P_core']:,.2f} W</span> |
                    Copper Loss (P_cu)        : <span style="color:#FFFFFF;">{ev['P_cu']:,.2f} W</span><br>
                    No-Load Voltage (|V_nl|)  : <span style="color:#FFFFFF;">{ev['V_nl_mag']:.2f} V (LV ref.)</span> |
                    Max-η Load Point          : <span style="color:#FF8C00;">{ev['x_max_pct']:.1f}% ({ev['S_max_kva']:.2f} kVA)</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ------------------------------------------------------------------------------
# MENU OPTION 3: PROTECTION COORDINATION (LAB 8 — OVERCURRENT RELAYS & TCC)
# ------------------------------------------------------------------------------
elif menu_choice == "[03] PROTECTION COORDINATION (LAB 8)":
    eq_res, eq_errors = validate_module1_inputs(p)

    col_in, col_out = st.columns([1.2, 2.4])

    with col_in:
        st.markdown(
            '<div class="bracket-header">[ RELAY &amp; FAULT SETTINGS ]</div>',
            unsafe_allow_html=True,
        )
        p["curve_name"] = st.selectbox(
            "OVERCURRENT CURVE (51)",
            list(RELAY_CURVES.keys()),
            index=list(RELAY_CURVES.keys()).index(p["curve_name"]),
            key=f"w_curve_{st.session_state['preset_ver']}",
        )

        c_a, c_b = st.columns(2)
        with c_a:
            hud_text_input("SEC PICKUP (LV A)", "sec_pickup_lv")
            hud_text_input("SEC TDS / TMS", "sec_tds")
            hud_text_input("SOURCE Z_src (pu)", "Z_src_pu")
        with c_b:
            hud_text_input("PRI PICKUP (HV A)", "pri_pickup_hv")
            hud_text_input("PRI TDS / TMS", "pri_tds")
            hud_text_input("INRUSH MULT (x FLA)", "inrush_mult")

        hud_text_input("TEST FAULT HV (A or 'AUTO')", "I_fault_hv")
        hud_text_input("REQUIRED CTI (seconds)", "cti_req")

        st.markdown(
            """
            <div class="hud-panel" style="font-size:11.5px; color:#4B6E8C;">
                <span style="color:#FF8C00;">[ ASSUMED DEFAULTS ]</span><br>
                Z_src = 0.00 pu assumes an infinite bus (conservative max through-fault).
                Inrush = 8x FLA @ 0.1 s &amp; ANSI withstand = 2.0 s per IEEE C37.91/C57.109.
            </div>
            """,
            unsafe_allow_html=True,
        )

    m3_errors = list(eq_errors)
    sec_p, e = parse_float(p["sec_pickup_lv"], "Secondary Pickup (LV A)", strictly_positive=True)
    if e:
        m3_errors.append(e)
    sec_tds, e = parse_float(p["sec_tds"], "Secondary TDS/TMS", strictly_positive=True, max_val=20.0)
    if e:
        m3_errors.append(e)
    pri_p, e = parse_float(p["pri_pickup_hv"], "Primary Pickup (HV A)", strictly_positive=True)
    if e:
        m3_errors.append(e)
    pri_tds, e = parse_float(p["pri_tds"], "Primary TDS/TMS", strictly_positive=True, max_val=20.0)
    if e:
        m3_errors.append(e)
    z_src, e = parse_float(p["Z_src_pu"], "Source Impedance Z_src (pu)", min_val=0.0, max_val=5.0)
    if e:
        m3_errors.append(e)
    inrush_m, e = parse_float(p["inrush_mult"], "Inrush Multiplier", min_val=2.0, max_val=25.0)
    if e:
        m3_errors.append(e)
    cti_req, e = parse_float(p["cti_req"], "Required CTI (s)", strictly_positive=True, max_val=5.0)
    if e:
        m3_errors.append(e)

    # Parse fault current (supports 'AUTO' bolted fault or manual HV Amps)
    raw_fault = str(p["I_fault_hv"]).strip().upper()
    I_fault_val = None
    if raw_fault == "AUTO":
        if eq_res and z_src is not None:
            I_fault_val = eq_res["I_hv_rated"] / max(eq_res["Z_pu"] + z_src, 1e-6)
    else:
        I_fault_val, e = parse_float(
            p["I_fault_hv"], "Test Fault Current HV (A)", strictly_positive=True
        )
        if e:
            m3_errors.append(e)

    with col_out:
        st.markdown(
            '<div class="bracket-header">[ PROTECTION COORDINATION ADVISOR ]</div>',
            unsafe_allow_html=True,
        )
        if m3_errors:
            show_validation_errors(m3_errors)
        else:
            pr = compute_protection_coordination(
                eq_res["S_kva"],
                eq_res["V_hv"],
                eq_res["V_lv"],
                eq_res["Z_pu"],
                z_src,
                inrush_m,
                p["curve_name"],
                sec_p,
                sec_tds,
                pri_p,
                pri_tds,
                I_fault_val,
                cti_req,
            )

            # Advisory Verdict Banner
            css_cls = {
                "OK": "hud-alert-ok",
                "WARN": "hud-alert-warn",
                "ERR": "hud-alert-err",
            }[pr["verdict_level"]]
            st.markdown(
                f"<div class='{css_cls}'><b>VERDICT: {pr['verdict']}</b><br>{pr['advisory']}</div>",
                unsafe_allow_html=True,
            )

            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.markdown(
                    metric_hud("BOLTED FAULT (HV)", f"{pr['I_bolted_hv']:.1f}", "A"),
                    unsafe_allow_html=True,
                )
            with k2:
                ts_str = f"{pr['t_sec']:.3f}" if pr["t_sec"] is not None else "NO TRIP"
                st.markdown(metric_hud("SEC TRIP TIME", ts_str, "s"), unsafe_allow_html=True)
            with k3:
                tp_str = f"{pr['t_pri']:.3f}" if pr["t_pri"] is not None else "NO TRIP"
                st.markdown(metric_hud("PRI TRIP TIME", tp_str, "s"), unsafe_allow_html=True)
            with k4:
                dt_str = f"{pr['delta_t']:+.3f}" if pr["delta_t"] is not None else "N/A"
                dt_col = "#00FF00" if (pr["delta_t"] is not None and pr["delta_t"] >= cti_req) else "#FF3B5C"
                st.markdown(metric_hud("MARGIN (Δt)", dt_str, "s", dt_col), unsafe_allow_html=True)

            fig = draw_tcc_plot(pr, pri_p, pri_tds, sec_tds, p["curve_name"], I_fault_val)
            st.pyplot(fig)
            plt.close(fig)

            rec_str = f"{pr['rec_pri_tds']:.2f}" if pr["rec_pri_tds"] is not None else "N/A"
            inrush_tag = "PASS" if pr["inrush_ok"] else "FAIL (NUISANCE TRIP)"
            therm_tag = "PASS" if pr["thermal_ok"] else "FAIL (> 2.0 s)"
            st.markdown(
                f"""
                <div class="hud-panel" style="font-size:13px; color:#4B6E8C; line-height:1.6;">
                    <span style="color:#00E5FF;">[ COORDINATION &amp; PEC ART. 450.3 TELEMETRY ]</span><br>
                    Multiple of Pickup : M_sec = <span style="color:#FFFFFF;">{pr['M_sec']:.2f}x</span> |
                    M_pri = <span style="color:#FFFFFF;">{pr['M_pri']:.2f}x</span> |
                    Recommended Pri TDS (for {cti_req:.2f}s CTI) = <span style="color:#FF8C00;">{rec_str}</span><br>
                    PEC OCPD Limits    : Max Sec (125% FLA) = <span style="color:#FFFFFF;">{pr['pec_sec_max_lv']:.1f} A LV</span> |
                    Max Pri (250% FLA) = <span style="color:#FFFFFF;">{pr['pec_pri_max_hv']:.1f} A HV</span><br>
                    Safety Checks      : Inrush Immunity (@ 0.1s) = <span style="color:#FFFFFF;">{inrush_tag}</span> |
                    ANSI Thermal Withstand (@ 2.0s) = <span style="color:#FFFFFF;">{therm_tag}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ------------------------------------------------------------------------------
# MENU OPTION 4: ROBUSTNESS & 3-DATASET VALIDATION CONSOLE
# ------------------------------------------------------------------------------
else:
    st.markdown(
        '<div class="bracket-header">[ 3-DATASET BENCHMARK VERIFICATION TABLE ]</div>',
        unsafe_allow_html=True,
    )
    rows = []
    for key, ds in DATASETS.items():
        eq, _ = compute_equivalent_circuit(
            float(ds["S_rated"]),
            float(ds["V_HV"]),
            float(ds["V_LV"]),
            ds["oc_side"],
            float(ds["V_oc"]),
            float(ds["I_oc"]),
            float(ds["P_oc"]),
            ds["sc_side"],
            float(ds["V_sc"]),
            float(ds["I_sc"]),
            float(ds["P_sc"]),
        )
        ev = compute_efficiency_and_vr(
            eq["S_kva"], eq["V_hv"], eq["V_lv"], eq["P_oc"],
            eq["Req_lv"], eq["Xeq_lv"], float(ds["load_pct"]), float(ds["pf"]), ds["pf_type"]
        )
        I_flt = eq["I_hv_rated"] / eq["Z_pu"]
        pr = compute_protection_coordination(
            eq["S_kva"], eq["V_hv"], eq["V_lv"], eq["Z_pu"], 0.0, 8.0,
            "IEEE Very Inverse", float(ds["sec_pickup_lv"]), float(ds["sec_tds"]),
            float(ds["pri_pickup_hv"]), float(ds["pri_tds"]), I_flt, float(ds["cti_req"])
        )
        rows.append({
            "Dataset": ds["name"],
            "Rc_HV (Ω)": f"{eq['Rc_hv']:,.1f}",
            "Xm_HV (Ω)": f"{eq['Xm_hv']:,.1f}",
            "Req_HV (Ω)": f"{eq['Req_hv']:.3f}",
            "Xeq_HV (Ω)": f"{eq['Xeq_hv']:.3f}",
            "η @ FL 0.8 lag": f"{ev['eff_pct']:.2f}%",
            "VR Exact": f"{ev['vr_exact']:.2f}%",
            "CTI Δt (s)": f"{pr['delta_t']:.3f}" if pr["delta_t"] is not None else "N/A",
            "Protection Status": pr["verdict"],
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.markdown(
        '<div class="bracket-header">[ LIVE ROBUSTNESS STRESS-TEST RUNNER (7 FAILURE CLASSES) ]</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(run_robustness_self_tests(), use_container_width=True, hide_index=True)

    st.markdown(
        '<div class="bracket-header">[ DATA INTEGRITY &amp; ASSUMPTION DISCLOSURES ]</div>',
        unsafe_allow_html=True,
    )
    for key, ds in DATASETS.items():
        st.markdown(
            f"""
            <div class="hud-panel" style="font-size:12.5px; color:#4B6E8C;">
                <span style="color:#00E5FF;"><b>{ds['name']}</b></span><br>
                <b>Source:</b> <span style="color:#FFFFFF;">{ds['source']}</span><br>
                <b>Assumptions:</b> <span style="color:#FFD08A;">{ds['assumptions']}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )