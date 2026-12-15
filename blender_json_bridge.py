"""
AI4I -> Blender Digital Twin bridge (v3, robust)

Run INSIDE the open factory scene:
Scripting > Open > blender_json_bridge.py > Run Script
Then set the 3D viewport to Material Preview (hover viewport, press Z).
"""
import bpy
import json
from pathlib import Path

# ---------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------
# Full path if machine_state.json is not beside the .blend file, e.g.
# STATE_FILE_OVERRIDE = r"D:\7th SEM\Final_Year_Project\machine_state.json"
STATE_FILE_OVERRIDE = ""

# TEST SWITCH: set to "CRITICAL", "WARNING" or "NORMAL" to force a state
# without the app. Leave as "" for normal operation.
FORCE_TEST_STATUS = ""

POLL_INTERVAL_SECONDS = 0.5
BLINK_CRITICAL = False      # True = red lamp blinks (steady red is easier to see)
RPM_DRIVES_SHAFT = True
VESSEL_TRANSPARENT = True     # see-through vessel so the shaft stays visible

# app.py writes to  <your home folder>/machine_state.json  by default,
# and this script reads the same place, so no setup is normally needed.
def candidate_files():
    if STATE_FILE_OVERRIDE:
        return [Path(STATE_FILE_OVERRIDE)]
    paths = [Path.home() / "machine_state.json"]
    if bpy.data.filepath:
        paths.append(Path(bpy.data.filepath).resolve().parent / "machine_state.json")
    return paths


def resolve_state_file():
    """Newest existing machine_state.json among the candidates, else None."""
    existing = [p for p in candidate_files() if p.exists()]
    if not existing:
        return None
    return max(existing, key=lambda p: p.stat().st_mtime)


def show_status_bar(text):
    """Shows text in Blender's bottom status bar (no console needed)."""
    try:
        for window in bpy.context.window_manager.windows:
            window.workspace.status_text_set(text)
    except Exception:
        pass

_NS = bpy.app.driver_namespace
_TIMER_KEY = "AI4I_DIGITAL_TWIN_JSON_TIMER"
_MTIME_KEY = "AI4I_LAST_STATE_MTIME"
_LEVEL_KEY = "AI4I_CURRENT_LEVEL"
_BLINK_KEY = "AI4I_BLINK_STATE"
_WARNED_KEY = "AI4I_MISSING_FILE_WARNED"


# ---------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------
def to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def find_objects(name):
    """Finds NAME and also NAME.001, NAME.002 ... (leftover duplicates)."""
    out = []
    for o in bpy.data.objects:
        if o.name == name:
            out.append(o)
        elif o.name.startswith(name + ".") and o.name[len(name) + 1:].isdigit():
            out.append(o)
    return out


def set_text(name, value):
    for ob in find_objects(name):
        if ob.type == "FONT":
            ob.data.body = str(value)


def set_object_material(name, material):
    """material may be a material name or a Material datablock."""
    mat = bpy.data.materials.get(material) if isinstance(material, str) else material
    if mat is None:
        print("[AI4I Digital Twin] MISSING MATERIAL:", material)
        return
    for ob in find_objects(name):
        if hasattr(ob.data, "materials"):
            ob.data.materials.clear()
            ob.data.materials.append(mat)


def refresh_viewports():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            area.tag_redraw()


def normalize_status(state):
    raw = str(state.get("status", "")).strip().upper()
    if raw:
        if any(w in raw for w in ("NORMAL", "HEALTHY", "NO FAIL", "SAFE", "GOOD", "OK")):
            return "NORMAL"
        if any(w in raw for w in ("CRIT", "FAIL", "DANGER", "SEVERE", "HIGH", "ALERT")):
            return "CRITICAL"
        if any(w in raw for w in ("WARN", "MEDIUM", "CAUTION", "MODERATE")):
            return "WARNING"
    prob = to_float(state.get("failure_probability"), 0.0)
    if prob > 1.0:
        prob /= 100.0
    if prob >= 0.60:
        return "CRITICAL"
    if prob >= 0.30:
        return "WARNING"
    return "NORMAL"


# ---------------------------------------------------------------
# VESSEL (machine body) MATERIALS
# ---------------------------------------------------------------
def get_vessel_material(level):
    source = {"NORMAL": "MAT_STEEL", "WARNING": "MAT_YELLOW", "CRITICAL": "MAT_RED"}[level]
    name = "VESSEL_" + level
    mat = bpy.data.materials.get(name)
    src = bpy.data.materials.get(source)
    if mat is None and src is not None:
        mat = src.copy()
        mat.name = name
        if VESSEL_TRANSPARENT:
            alpha = 0.55
            try:
                mat.surface_render_method = 'BLENDED'
            except Exception:
                pass
            try:
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                if bsdf:
                    if "Alpha" in bsdf.inputs:
                        bsdf.inputs["Alpha"].default_value = alpha
                    if "Emission Strength" in bsdf.inputs:
                        cur = bsdf.inputs["Emission Strength"].default_value
                        bsdf.inputs["Emission Strength"].default_value = min(cur, 1.5)
                mat.diffuse_color = (*mat.diffuse_color[:3], alpha)
            except Exception:
                pass
    return mat or src


# ---------------------------------------------------------------
# ALARM TOWER
# ---------------------------------------------------------------
ALARM_LAMPS = {
    "ALARM_GREEN": "MAT_GREEN",
    "ALARM_ORANGE": "MAT_ORANGE",
    "ALARM_RED": "MAT_RED",
}
LEVEL_TO_LAMP = {"NORMAL": "ALARM_GREEN", "WARNING": "ALARM_ORANGE", "CRITICAL": "ALARM_RED"}


def set_alarm(level, lamp_on=True):
    active = LEVEL_TO_LAMP.get(level, "ALARM_GREEN")
    for lamp_name, lit_material in ALARM_LAMPS.items():
        for ob in find_objects(lamp_name):
            try:
                ob.hide_viewport = False
                ob.hide_render = False
                ob.hide_set(False)
            except Exception:
                pass
        if lamp_name == active and lamp_on:
            set_object_material(lamp_name, lit_material)
        else:
            set_object_material(lamp_name, "MAT_BLACK")


# ---------------------------------------------------------------
# CLEAN-UP
# ---------------------------------------------------------------
def remove_hardware_visuals():
    exact_names = {
        "IOT_CONTROL_CABINET", "PLC_PANEL", "PLC_TEXT",
        "IOT_GATEWAY", "IOT_GATEWAY_LABEL",
        "TEMP_SENSOR", "TEMP_LABEL",
        "VIBRATION_SENSOR", "VIBRATION_LABEL",
        "PRESSURE_SENSOR", "RPM_SENSOR", "POWER_SENSOR",
    }
    for ob in list(bpy.data.objects):
        base_name = ob.name.split(".")[0] if ob.name.split(".")[-1].isdigit() else ob.name
        if base_name in exact_names or ob.name.startswith("IOT_CABLE_"):
            bpy.data.objects.remove(ob, do_unlink=True)

    scene = bpy.context.scene
    scene["DATA_SOURCE"] = "AI4I 2020 dataset-driven software simulation"
    scene["COMMUNICATION"] = "Local JSON file"
    scene["PHYSICAL_HARDWARE"] = False
    scene["DIGITAL_TWIN_STATUS"] = "WAITING FOR APP DATA"


def remove_old_handlers():
    """Remove ANY leftover digital-twin handler from the first script."""
    removed = 0
    for handlers in (bpy.app.handlers.frame_change_post,
                     bpy.app.handlers.frame_change_pre,
                     bpy.app.handlers.depsgraph_update_post):
        for handler in list(handlers):
            if "digital_twin" in getattr(handler, "__name__", ""):
                handlers.remove(handler)
                removed += 1
    return removed


# ---------------------------------------------------------------
# MAIN UPDATE
# ---------------------------------------------------------------
def update_from_state(state):
    scene = bpy.context.scene

    rpm = to_float(state.get("rotational_speed"))
    air_temp = to_float(state.get("air_temperature"))
    process_temp = to_float(state.get("process_temperature"))
    torque = to_float(state.get("torque"))
    tool_wear = to_float(state.get("tool_wear"))
    power_w = to_float(state.get("power"))
    health = to_float(state.get("health_score"))
    prob = to_float(state.get("failure_probability"))
    risk = prob * 100.0 if prob <= 1.0 else prob
    step = int(to_float(state.get("step"), 0))

    level = normalize_status(state)
    _NS[_LEVEL_KEY] = level

    # dashboard text
    set_text("DASHBOARD_MACHINE", "MACHINE: BLENDER-01 | AI4I SIMULATION")
    set_text("DASHBOARD_STATUS", f"STATUS: {level}")
    set_text("DASHBOARD_RPM", f"RPM: {rpm:.0f}")
    set_text("DASHBOARD_TEMP", f"TEMP: {air_temp:.1f}/{process_temp:.1f} K")
    set_text("DASHBOARD_VIB", f"TORQUE: {torque:.1f} Nm")
    set_text("DASHBOARD_PRESSURE", f"TOOL WEAR: {tool_wear:.0f} min")
    set_text("DASHBOARD_POWER", f"POWER: {power_w:.0f} W")
    set_text("AI_HEALTH_TEXT", f"AI HEALTH: {health:.1f}%")
    set_text("AI_ANOMALY_TEXT", f"AI STATUS: {level}")
    set_text("PREDICTIVE_MAINTENANCE", f"FAILURE RISK: {risk:.1f}%")
    set_text("RUL_TEXT", f"SIMULATION STEP: {step}")

    status_mat = {"NORMAL": "MAT_GREEN", "WARNING": "MAT_ORANGE", "CRITICAL": "MAT_RED"}[level]

    # machine body: force SOLID (undo the wireframe from add_animation.py)
    for ob in find_objects("BLENDER_01"):
        ob.display_type = 'SOLID'
    set_object_material("BLENDER_01", get_vessel_material(level))

    for name in ("DASHBOARD_STATUS", "AI_HEALTH_TEXT",
                 "AI_ANOMALY_TEXT", "PREDICTIVE_MAINTENANCE"):
        set_object_material(name, status_mat)

    # alarm tower
    _NS[_BLINK_KEY] = True
    set_alarm(level, lamp_on=True)

    # shaft speed
    if RPM_DRIVES_SHAFT:
        for shaft in find_objects("MIXING_SHAFT"):
            if shaft.animation_data:
                for fcurve in shaft.animation_data.drivers:
                    if fcurve.data_path == "rotation_euler" and fcurve.array_index == 2:
                        fcurve.driver.expression = (
                            f"frame * {max(0.0, rpm) / 1450.0 * 0.6:.6f}"
                        )

    # custom properties
    scene["SIMULATION_STEP"] = step
    scene["ROTATIONAL_SPEED_RPM"] = rpm
    scene["TORQUE_NM"] = torque
    scene["TOOL_WEAR_MIN"] = tool_wear
    scene["POWER_W"] = power_w
    scene["HEALTH_SCORE"] = health
    scene["FAILURE_RISK_PERCENT"] = risk
    scene["MACHINE_STATUS"] = level
    scene["DIGITAL_TWIN_STATUS"] = "CONNECTED - LOCAL JSON"

    print(f"[AI4I Digital Twin] raw status={state.get('status')!r} -> {level} "
          f"| health={health:.1f} | risk={risk:.1f}%")


# ---------------------------------------------------------------
# TIMER
# ---------------------------------------------------------------
def poll_machine_state():
    try:
        updated = False
        if not FORCE_TEST_STATUS:
            path = resolve_state_file()
            if path is not None:
                stamp = (str(path), path.stat().st_mtime_ns)
                if stamp != _NS.get(_MTIME_KEY):
                    with path.open("r", encoding="utf-8") as f:
                        state = json.load(f)
                    update_from_state(state)
                    updated = True
                    _NS[_MTIME_KEY] = stamp
                    show_status_bar(
                        f"AI4I Digital Twin: {_NS.get(_LEVEL_KEY)}  |  reading {path}"
                    )
            elif not _NS.get(_WARNED_KEY):
                places = ", ".join(str(c) for c in candidate_files())
                print("[AI4I Digital Twin] FILE NOT FOUND. Looked in:", places)
                show_status_bar("AI4I Digital Twin: machine_state.json NOT FOUND - looked in: " + places)
                _NS[_WARNED_KEY] = True

        if BLINK_CRITICAL and not updated and _NS.get(_LEVEL_KEY) == "CRITICAL":
            on = not _NS.get(_BLINK_KEY, True)
            _NS[_BLINK_KEY] = on
            set_alarm("CRITICAL", lamp_on=on)

        refresh_viewports()

    except (json.JSONDecodeError, OSError, ValueError, TypeError) as exc:
        print("[AI4I Digital Twin] Waiting for valid machine_state.json:", exc)
    except Exception as exc:
        print("[AI4I Digital Twin] Update error:", repr(exc))

    return POLL_INTERVAL_SECONDS


# ---------------------------------------------------------------
# START UP + DIAGNOSTIC REPORT
# ---------------------------------------------------------------
removed_handlers = remove_old_handlers()
remove_hardware_visuals()

_NS.pop(_MTIME_KEY, None)
_NS.pop(_LEVEL_KEY, None)
_NS.pop(_WARNED_KEY, None)

old_timer = _NS.get(_TIMER_KEY)
if old_timer and bpy.app.timers.is_registered(old_timer):
    bpy.app.timers.unregister(old_timer)

print("=" * 60)
print("[AI4I Digital Twin] DIAGNOSTIC REPORT")
print("  Old handlers removed :", removed_handlers)
for c in candidate_files():
    print("  Looking for          :", c, "(exists)" if c.exists() else "(not there)")
for key in ("BLENDER_01", "ALARM_RED", "ALARM_ORANGE", "ALARM_GREEN",
            "DASHBOARD_STATUS", "MIXING_SHAFT"):
    found = [o.name for o in find_objects(key)]
    print(f"  {key:18s}:", found if found else "NOT FOUND  <-- problem")
for m in ("MAT_RED", "MAT_GREEN", "MAT_ORANGE", "MAT_BLACK", "MAT_STEEL", "MAT_YELLOW"):
    print(f"  material {m:11s}:", "ok" if bpy.data.materials.get(m) else "MISSING  <-- problem")
print("=" * 60)

if FORCE_TEST_STATUS:
    print("[AI4I Digital Twin] TEST MODE: forcing", FORCE_TEST_STATUS)
    update_from_state({
        "status": FORCE_TEST_STATUS, "rotational_speed": 1500,
        "air_temperature": 300, "process_temperature": 310,
        "torque": 45, "tool_wear": 200, "power": 7000,
        "health_score": 20, "failure_probability": 0.9, "step": 1,
    })

_NS[_TIMER_KEY] = poll_machine_state
bpy.app.timers.register(poll_machine_state, first_interval=0.2, persistent=True)
print("[AI4I Digital Twin] JSON bridge active.")
