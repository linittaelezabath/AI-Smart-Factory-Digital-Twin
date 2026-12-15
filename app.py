import os
import json
import time
import random
from datetime import datetime

import numpy as np
import pandas as pd
import joblib
import streamlit as st

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(BASE_DIR, "data", "ai4i2020.csv")
MODEL_FILE = os.path.join(BASE_DIR, "random_forest_model.joblib")
# Shared location: the Blender bridge reads the SAME file by default.
STATE_FILE = os.path.join(os.path.expanduser("~"), "machine_state.json")
HISTORY_FILE = os.path.join(BASE_DIR, "simulation_history.csv")

RANDOM_STATE = 42

# Fixed simulation settings (no sidebar sliders needed).
# 1 second per step is slower than Blender's 0.5 s polling,
# so the digital twin sees every single update.
NUMBER_OF_STEPS = 100
STEP_DELAY_SECONDS = 1.0

FEATURE_COLUMNS = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
    "Temperature Difference [K]",
    "Power [W]",
]

# Manual-input presets (verified against this Random Forest):
# type, air temp [K], process temp [K], rpm, torque [Nm], tool wear [min]
MANUAL_KEYS = ["m_type", "m_air", "m_proc", "m_rpm", "m_torque", "m_wear"]
MANUAL_PRESETS = {
    "NORMAL":   ("L", 298.0, 308.5, 1500, 40.0, 50),     # risk ~0%   -> NORMAL
    "WARNING":  ("L", 300.5, 309.0, 1350, 50.0, 190),    # risk ~30%  -> WARNING
    "CRITICAL": ("L", 300.5, 309.0, 1350, 55.0, 200),    # risk ~60%  -> CRITICAL
    "FAILURE":  ("L", 302.0, 310.4, 1290, 62.0, 210),    # risk ~94%  -> FAILURE
}

STATUS_STYLE = {
    "NORMAL":   ("#00A651", "🟢", "Machine is operating normally."),
    "WARNING":  ("#F39C12", "🟠", "Failure risk is increasing."),
    "CRITICAL": ("#E74C3C", "🔴", "Critical condition. Preventive maintenance recommended."),
    "FAILURE":  ("#8B0000", "🚨", "Machine failure detected!"),
}


# ============================================================
# PAGE
# ============================================================

st.set_page_config(
    page_title="AI Smart Factory Digital Twin",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 AI-Powered Smart Factory Digital Twin")
st.markdown(
    "**CNC Milling Machine – Predictive Maintenance Simulation**  \n"
    "AI4I Dataset → Random Forest → Failure Prediction → "
    "Machine Health → Digital Twin State"
)


# ============================================================
# DATA
# ============================================================

@st.cache_data
def load_dataset():
    if not os.path.exists(DATA_FILE):
        st.error(f"Dataset not found. Place `ai4i2020.csv` at:\n\n`{DATA_FILE}`")
        st.stop()
    return pd.read_csv(DATA_FILE)


def preprocess_data(df):
    data = df.copy()

    # identifiers and failure-mode columns are not model inputs
    data = data.drop(
        columns=["UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"],
        errors="ignore"
    )

    data["Type"] = data["Type"].map({"L": 0, "M": 1, "H": 2})

    data["Temperature Difference [K]"] = (
        data["Process temperature [K]"] - data["Air temperature [K]"]
    )

    # P = torque x angular velocity, omega = RPM x 2*pi / 60
    data["Power [W]"] = (
        data["Torque [Nm]"] * data["Rotational speed [rpm]"] * 2 * np.pi / 60
    )

    return data.dropna()


# ============================================================
# MODEL
# ============================================================

def train_model(data):
    X = data[FEATURE_COLUMNS]
    y = data["Machine failure"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y
    )

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", RandomForestClassifier(
            n_estimators=300,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1
        ))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = {
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(y_test, predictions, zero_division=0),
        "Recall": recall_score(y_test, predictions, zero_division=0),
        "F1 score": f1_score(y_test, predictions, zero_division=0),
        "ROC-AUC": roc_auc_score(y_test, probabilities),
    }

    joblib.dump(model, MODEL_FILE)

    return model, metrics


# ============================================================
# MACHINE STATE
# ============================================================

def calculate_health(failure_probability):
    if failure_probability < 0.20:
        status = "NORMAL"
    elif failure_probability < 0.50:
        status = "WARNING"
    elif failure_probability < 0.80:
        status = "CRITICAL"
    else:
        status = "FAILURE"

    health_score = max(0.0, min(100.0, 100 * (1 - failure_probability)))
    return status, round(health_score, 2)


def generate_machine_state(row, model, step, source="simulation"):
    model_input = pd.DataFrame([row[FEATURE_COLUMNS]])

    failure_probability = float(model.predict_proba(model_input)[0][1])
    status, health_score = calculate_health(failure_probability)

    return {
        "step": int(step),
        "source": source,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "machine": "CNC Milling Machine",
        "air_temperature": round(float(row["Air temperature [K]"]), 2),
        "process_temperature": round(float(row["Process temperature [K]"]), 2),
        "rotational_speed": round(float(row["Rotational speed [rpm]"]), 2),
        "torque": round(float(row["Torque [Nm]"]), 2),
        "tool_wear": round(float(row["Tool wear [min]"]), 2),
        "temperature_difference": round(float(row["Temperature Difference [K]"]), 2),
        "power": round(float(row["Power [W]"]), 2),
        "failure_probability": round(failure_probability, 4),
        "predicted_failure": int(failure_probability >= 0.50),
        "health_score": health_score,
        "status": status,
    }


def save_machine_state(state):
    """Write via a temp file so Blender never reads a half-written JSON."""
    temp_file = STATE_FILE + ".tmp"
    with open(temp_file, "w") as f:
        json.dump(state, f, indent=4)
    try:
        os.replace(temp_file, STATE_FILE)
    except PermissionError:
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=4)


def save_history(state):
    row = pd.DataFrame([state])
    row.to_csv(
        HISTORY_FILE,
        mode="a" if os.path.exists(HISTORY_FILE) else "w",
        header=not os.path.exists(HISTORY_FILE),
        index=False
    )


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return pd.DataFrame()
    try:
        return pd.read_csv(HISTORY_FILE)
    except Exception:
        return pd.DataFrame()


def delete_files(*paths):
    for path in paths:
        if os.path.exists(path):
            os.remove(path)


def load_preset(name):
    for key, value in zip(MANUAL_KEYS, MANUAL_PRESETS[name]):
        st.session_state[key] = value


def build_manual_row():
    s = st.session_state
    return pd.Series({
        "Type": {"L": 0, "M": 1, "H": 2}[s.m_type],
        "Air temperature [K]": s.m_air,
        "Process temperature [K]": s.m_proc,
        "Rotational speed [rpm]": s.m_rpm,
        "Torque [Nm]": s.m_torque,
        "Tool wear [min]": s.m_wear,
        "Temperature Difference [K]": s.m_proc - s.m_air,
        "Power [W]": s.m_torque * s.m_rpm * 2 * np.pi / 60,
    })


def create_simulation_sequence(data):
    """Evenly spaced samples ordered by tool wear -> shows gradual degradation."""
    sorted_data = data.sort_values("Tool wear [min]").reset_index(drop=True)
    indexes = np.linspace(0, len(sorted_data) - 1, NUMBER_OF_STEPS).astype(int)
    return sorted_data.iloc[indexes].copy()


# ---- LIVE RANDOM MODE: values come from machining_parameter_limits.xlsx ----
LIMITS_FILE = os.path.join(BASE_DIR, "machining_parameter_limits.xlsx")
LIVE_HISTORY_ROWS = 300           # keep history/charts to the last N readings

LIVE_MODES = ["NORMAL", "WARNING", "CRITICAL", "FAILURE"]
LIVE_PARAMS = {                   # Excel parameter name -> key used in the app
    "Air temperature [K]": "air",
    "Process temperature [K]": "proc",
    "Rotational speed [rpm]": "rpm",
    "Torque [Nm]": "torque",
    "Tool wear [min]": "wear",
}

# Built-in copy of the Excel defaults. Used only if the Excel file is
# missing or has a mistake in it.
DEFAULT_LIVE_CONFIG = {
    "limits": {
        "NORMAL":   {"air": (298.0, 300.5), "proc": (309.5, 311.0), "rpm": (1400, 1600), "torque": (30, 50), "wear": (0, 150)},
        "WARNING":  {"air": (300.5, 301.0), "proc": (308.6, 309.0), "rpm": (1250, 1370), "torque": (40, 52), "wear": (100, 190)},
        "CRITICAL": {"air": (298.0, 300.5), "proc": (309.5, 311.0), "rpm": (1560, 1700), "torque": (53, 58), "wear": (220, 250)},
        "FAILURE":  {"air": (301.0, 302.5), "proc": (310.0, 310.8), "rpm": (1250, 1360), "torque": (62, 72), "wear": (200, 240)},
    },
    "schedule": {
        "NORMAL":   {"weight": 50, "min_s": 12, "max_s": 25},
        "WARNING":  {"weight": 20, "min_s": 8,  "max_s": 15},
        "CRITICAL": {"weight": 18, "min_s": 8,  "max_s": 15},
        "FAILURE":  {"weight": 12, "min_s": 6,  "max_s": 12},
    },
    "types": {"L": 60, "M": 30, "H": 10},
    "start_mode": "NORMAL",
    "smoothing": 0.5,
    "avoid_repeat": True,
    "source": "built-in defaults",
}


def load_live_config():
    """
    Read machining_parameter_limits.xlsx.
    Returns (config, message). On any problem the built-in defaults are
    used and the message says what to fix.
    """
    if not os.path.exists(LIMITS_FILE):
        return DEFAULT_LIVE_CONFIG, "Excel file not found - using built-in values."

    try:
        import openpyxl
        wb = openpyxl.load_workbook(LIMITS_FILE, data_only=True)

        limits = {m: {} for m in LIVE_MODES}
        for row in wb["Parameter_Limits"].iter_rows(values_only=True):
            mode, param = row[0], row[1]
            if mode in limits and param in LIVE_PARAMS:
                lo, hi = row[2], row[3]
                if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
                    raise ValueError(f"{mode} / {param}: Min and Max must be numbers")
                if lo > hi:
                    raise ValueError(f"{mode} / {param}: Min is bigger than Max")
                limits[mode][LIVE_PARAMS[param]] = (float(lo), float(hi))
        for mode in LIVE_MODES:
            missing = set(LIVE_PARAMS.values()) - set(limits[mode])
            if missing:
                raise ValueError(f"{mode}: missing parameters {sorted(missing)}")

        schedule, types = {}, {}
        start_mode, smoothing, avoid_repeat = "NORMAL", 0.5, True
        for row in wb["Live_Schedule"].iter_rows(values_only=True):
            name = row[0]
            if name in LIVE_MODES and all(isinstance(v, (int, float)) for v in row[1:4]):
                if row[1] < 0 or row[2] < 1 or row[3] < row[2]:
                    raise ValueError(f"Live_Schedule {name}: check Weight / Min seconds / Max seconds")
                schedule[name] = {"weight": float(row[1]), "min_s": int(row[2]), "max_s": int(row[3])}
            elif name in ("L", "M", "H") and isinstance(row[1], (int, float)):
                types[name] = float(row[1])
            elif name == "Start mode" and str(row[1]).strip().upper() in LIVE_MODES:
                start_mode = str(row[1]).strip().upper()
            elif name == "Smoothing" and isinstance(row[1], (int, float)):
                smoothing = max(0.0, min(0.95, float(row[1])))
            elif name == "Avoid repeating same mode":
                avoid_repeat = str(row[1]).strip().upper() != "NO"
        if set(schedule) != set(LIVE_MODES) or sum(v["weight"] for v in schedule.values()) <= 0:
            raise ValueError("Live_Schedule: every condition needs numbers and at least one Weight above 0")
        if set(types) != {"L", "M", "H"} or sum(types.values()) <= 0:
            types = DEFAULT_LIVE_CONFIG["types"]

        return {
            "limits": limits, "schedule": schedule, "types": types,
            "start_mode": start_mode, "smoothing": smoothing,
            "avoid_repeat": avoid_repeat, "source": "Excel file",
        }, "Using values from machining_parameter_limits.xlsx"

    except Exception as exc:
        return DEFAULT_LIVE_CONFIG, f"Excel problem ({exc}) - using built-in values."


def _pick_mode(config, current):
    modes = list(LIVE_MODES)
    if config["avoid_repeat"] and current in modes:
        modes.remove(current)
    weights = [config["schedule"][m]["weight"] for m in modes]
    if sum(weights) <= 0:
        return current or modes[0]
    return random.choices(modes, weights=weights)[0]


def next_live_parameters(p, config):
    """
    One second of live data.
    The machine stays in one condition (NORMAL / WARNING / CRITICAL / FAILURE)
    for a random number of seconds. Every second each machining parameter is
    picked randomly between the Min and Max written in the Excel sheet for
    that condition.
    """
    p = dict(p) if p else {}

    if not p or p.get("seconds_left", 0) <= 0:
        mode = config["start_mode"] if not p else _pick_mode(config, p.get("mode"))
        sched = config["schedule"][mode]
        p["mode"] = mode
        p["seconds_left"] = random.randint(sched["min_s"], sched["max_s"])
        p["type"] = random.choices(list(config["types"]), weights=list(config["types"].values()))[0]
    p["seconds_left"] -= 1

    smooth = config["smoothing"]
    for key, (low, high) in config["limits"][p["mode"]].items():
        target = random.uniform(low, high)
        p[key] = target if key not in p or smooth == 0 else smooth * p[key] + (1 - smooth) * target

    if p["proc"] <= p["air"]:                 # process must be hotter than air
        p["proc"] = p["air"] + 0.5
    return p


def build_live_row(p):
    return pd.Series({
        "Type": {"L": 0, "M": 1, "H": 2}[p["type"]],
        "Air temperature [K]": p["air"],
        "Process temperature [K]": p["proc"],
        "Rotational speed [rpm]": p["rpm"],
        "Torque [Nm]": p["torque"],
        "Tool wear [min]": p["wear"],
        "Temperature Difference [K]": p["proc"] - p["air"],
        "Power [W]": p["torque"] * p["rpm"] * 2 * np.pi / 60,
    })


def trim_history(max_rows=LIVE_HISTORY_ROWS):
    """Live mode runs for as long as you like, so keep the history file small."""
    if not os.path.exists(HISTORY_FILE):
        return
    try:
        df = pd.read_csv(HISTORY_FILE)
        if len(df) > max_rows:
            df.tail(max_rows).to_csv(HISTORY_FILE, index=False)
    except Exception:
        pass


# ============================================================
# SESSION STATE
# ============================================================

for key, default in {
    "simulation_running": False,
    "simulation_step": 0,
    "simulation_sequence": None,
    "live_running": False,
    "live_step": 0,
    "live_params": None,
    "live_config": None,
    "live_config_msg": "",
    "current_state": None,
    "metrics": None,
    "m_type": "L",
    "m_air": 300.5,
    "m_proc": 309.0,
    "m_rpm": 1350,
    "m_torque": 55.0,
    "m_wear": 200,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

data = preprocess_data(load_dataset())


# ============================================================
# MODEL LOADING
# ============================================================

if "model" not in st.session_state:
    loaded = False
    if os.path.exists(MODEL_FILE):
        try:
            st.session_state.model = joblib.load(MODEL_FILE)
            loaded = True
        except Exception:
            pass
    if not loaded:
        with st.spinner("Training initial model..."):
            st.session_state.model, st.session_state.metrics = train_model(data)

model = st.session_state.model


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header("⚙ Simulation Control")

if st.sidebar.button("▶ Start Simulation", use_container_width=True):
    delete_files(HISTORY_FILE)
    st.session_state.simulation_sequence = create_simulation_sequence(data)
    st.session_state.simulation_step = 0
    st.session_state.live_running = False
    st.session_state.simulation_running = True

if st.sidebar.button("⏹ Stop Simulation", use_container_width=True):
    st.session_state.simulation_running = False
    st.session_state.live_running = False

if st.sidebar.button("🔄 Reset Simulation", use_container_width=True):
    st.session_state.simulation_running = False
    st.session_state.simulation_step = 0
    st.session_state.simulation_sequence = None
    st.session_state.live_running = False
    st.session_state.live_params = None
    st.session_state.live_step = 0
    st.session_state.current_state = None
    delete_files(STATE_FILE, HISTORY_FILE)
    st.rerun()

st.sidebar.divider()

with st.sidebar:
    tab_manual, tab_live = st.tabs(["🎛 Manual modes", "🎲 Live random"])

with tab_manual:
    with st.expander("🎛 Manual machine parameters", expanded=True):
        st.caption("Load an example, or type your own values:")
        b1, b2 = st.columns(2)
        b1.button("Normal", on_click=load_preset, args=("NORMAL",), use_container_width=True)
        b2.button("Warning", on_click=load_preset, args=("WARNING",), use_container_width=True)
        b3, b4 = st.columns(2)
        b3.button("Critical", on_click=load_preset, args=("CRITICAL",), use_container_width=True)
        b4.button("Failure", on_click=load_preset, args=("FAILURE",), use_container_width=True)

        st.selectbox("Product type", ["L", "M", "H"], key="m_type")
        st.number_input("Air temperature [K]", min_value=290.0, max_value=310.0, step=0.5, key="m_air")
        st.number_input("Process temperature [K]", min_value=300.0, max_value=320.0, step=0.5, key="m_proc")
        st.number_input("Rotational speed [rpm]", min_value=1000, max_value=3000, step=10, key="m_rpm")
        st.number_input("Torque [Nm]", min_value=1.0, max_value=100.0, step=1.0, key="m_torque")
        st.number_input("Tool wear [min]", min_value=0, max_value=300, step=5, key="m_wear")

        send_manual = st.button("📡 Send to Digital Twin", type="primary", use_container_width=True)


with tab_live:
    st.caption(
        "Like a real CNC machine, temperature, rpm, torque and tool wear "
        "change on their own every second. Each value is picked randomly "
        "between the Min and Max in machining_parameter_limits.xlsx. "
        "The AI reads them, the dashboard updates and the Blender alarm follows."
    )
    live_col1, live_col2 = st.columns(2)
    start_live = live_col1.button("▶ Start", key="live_start", type="primary", use_container_width=True)
    stop_live = live_col2.button("⏹ Stop", key="live_stop", use_container_width=True)

    if start_live:
        st.session_state.live_config, st.session_state.live_config_msg = load_live_config()
        delete_files(HISTORY_FILE)
        st.session_state.simulation_running = False
        st.session_state.live_params = None
        st.session_state.live_step = 0
        st.session_state.live_running = True
    if stop_live:
        st.session_state.live_running = False

    if st.session_state.live_running:
        st.success("🟢 Live monitoring is ON")
        lp = st.session_state.live_params
        if lp:
            st.caption(f"Excel range in use: **{lp['mode']}** ({lp['seconds_left']} s left)")
    else:
        st.caption("Live monitoring is stopped.")
    if st.session_state.live_config_msg:
        st.caption("📄 " + st.session_state.live_config_msg)

st.sidebar.divider()

if st.sidebar.button("🧠 Retrain ML Model", use_container_width=True):
    with st.spinner("Training Random Forest..."):
        st.session_state.model, st.session_state.metrics = train_model(data)
    model = st.session_state.model
    st.sidebar.success("Model trained successfully!")

st.sidebar.caption("Random Forest · 300 trees · balanced class weights")

if st.session_state.metrics:
    with st.sidebar.expander("Model performance"):
        for name, value in st.session_state.metrics.items():
            st.write(f"{name}: **{value:.3f}**")


# ============================================================
# MANUAL PARAMETERS -> AI -> DIGITAL TWIN
# ============================================================

if send_manual:
    if st.session_state.m_proc <= st.session_state.m_air:
        st.sidebar.error("Process temperature must be higher than air temperature.")
    else:
        st.session_state.simulation_running = False
        st.session_state.live_running = False
        manual_step = len(load_history()) + 1
        state = generate_machine_state(
            build_manual_row(), st.session_state.model, manual_step, source="manual"
        )
        st.session_state.current_state = state
        save_machine_state(state)
        save_history(state)


# ============================================================
# SIMULATION STEP
# (one step per script run; the loop at the bottom triggers the next run
#  AFTER the dashboard has been drawn, so every step is visible)
# ============================================================

if (
    st.session_state.simulation_running
    and st.session_state.simulation_sequence is not None
):
    sequence = st.session_state.simulation_sequence
    step_index = st.session_state.simulation_step

    if step_index < len(sequence):
        state = generate_machine_state(sequence.iloc[step_index], model, step_index + 1)
        st.session_state.current_state = state
        save_machine_state(state)
        save_history(state)
        st.session_state.simulation_step += 1
    else:
        st.session_state.simulation_running = False


# ============================================================
# LIVE RANDOM STEP
# (machining parameters change on their own, like a real CNC machine)
# ============================================================

if st.session_state.live_running:
    if st.session_state.live_config is None:
        st.session_state.live_config, st.session_state.live_config_msg = load_live_config()
    st.session_state.live_params = next_live_parameters(
        st.session_state.live_params, st.session_state.live_config
    )
    st.session_state.live_step += 1
    state = generate_machine_state(
        build_live_row(st.session_state.live_params),
        model,
        st.session_state.live_step,
        source="live",
    )
    st.session_state.current_state = state
    save_machine_state(state)
    save_history(state)
    trim_history()


# ============================================================
# DASHBOARD
# ============================================================

state = st.session_state.current_state

if state is None:
    st.info("Press 'Start Simulation', or enter values under 'Manual machine parameters' "
            "and press 'Send to Digital Twin'.")
    st.stop()

color, icon, message = STATUS_STYLE.get(state["status"], STATUS_STYLE["FAILURE"])

st.markdown(
    f"""
<div style="background-color:{color};padding:20px;border-radius:15px;
            color:white;text-align:center;margin-bottom:10px;">
    <h1>{icon} {state["status"]}</h1>
    <h3>{state["machine"]}</h3>
    <p>{message}</p>
</div>
""",
    unsafe_allow_html=True
)

if state.get("source") == "simulation":
    st.progress(
        min(state["step"] / NUMBER_OF_STEPS, 1.0),
        text=f'Simulation step {state["step"]} of {NUMBER_OF_STEPS}'
    )
elif state.get("source") == "live":
    st.caption("Source: live machining parameters (random values within the Excel limits)")
else:
    st.caption("Source: manual machine parameters")

# ---- key indicators ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Health Score", f'{state["health_score"]:.1f}%')
c2.metric("Failure Risk", f'{state["failure_probability"]:.2%}')
c3.metric("RPM", f'{state["rotational_speed"]:.0f}')
c4.metric("Tool Wear", f'{state["tool_wear"]:.0f} min')

# ---- remaining machine parameters ----
st.subheader("🔧 Machine Parameters")
p1, p2, p3, p4, p5 = st.columns(5)
p1.metric("Air Temp", f'{state["air_temperature"]:.1f} K')
p2.metric("Process Temp", f'{state["process_temperature"]:.1f} K')
p3.metric("Temp Difference", f'{state["temperature_difference"]:.1f} K')
p4.metric("Torque", f'{state["torque"]:.1f} Nm')
p5.metric("Power", f'{state["power"]:.0f} W')

# ---- history ----
history = load_history()

if len(history) > 1:
    st.subheader("📊 Machine History")
    chart_data = history.set_index("step")

    st.caption("Failure probability")
    st.line_chart(chart_data["failure_probability"])

    left, right = st.columns(2)
    with left:
        st.caption("Temperature (K)")
        st.line_chart(chart_data[["air_temperature", "process_temperature"]])
    with right:
        st.caption("Torque (Nm)")
        st.line_chart(chart_data["torque"])

# ---- digital twin communication ----
with st.expander("🌐 Digital Twin state (machine_state.json)"):
    st.caption(f"Writing to: {STATE_FILE}")
    st.code(json.dumps(state, indent=4), language="json")

st.caption(
    "Dataset-driven simulation. "
    "No physical sensors, ESP32, PLC or MQTT are used in this prototype."
)


# ============================================================
# NEXT STEP
# ============================================================

if st.session_state.simulation_running or st.session_state.live_running:
    time.sleep(STEP_DELAY_SECONDS)
    st.rerun()
