import streamlit as st
import time
import hmac
import hashlib
from datetime import datetime, timezone

# -----------------------------
# Configuration
# -----------------------------
SLOT_ID = "NK27-0440-0505"
SECRET_SEED = "demo_daily_seed_value"

# Different seeds for invalid states (forces mismatch)
UNSYNCED_SEED = "unsynced_mode_seed"
OUTSIDE_SLOT_SEED = "outside_slot_seed"

SYNC_THRESHOLD_SECONDS = 60  # allowed drift

# Slot window (example: 04:40–05:05)
SLOT_START_HHMM = "04:40"
SLOT_END_HHMM = "05:05"

st.set_page_config(layout="wide")

# -----------------------------
# Helpers
# -----------------------------
def generate_frame(slot_id: str, seed: str, corrected_time: int):
    """
    Deterministic per-second frame:
    HMAC(seed, slot_id || corrected_time) -> hex digest -> colors
    """
    message = f"{slot_id}|{corrected_time}".encode()
    key = seed.encode()

    digest = hmac.new(key, message, hashlib.sha256).hexdigest()

    bg_hex = digest[:6]  # background
    grid_colors = []
    for i in range(9):
        start = 6 + (i * 6)
        grid_colors.append(digest[start:start + 6])

    return bg_hex, grid_colors, digest


def hhmm_to_hour_min(hhmm: str):
    hh, mm = hhmm.split(":")
    return int(hh), int(mm)


def is_within_slot(corrected_dt: datetime, start_hhmm: str, end_hhmm: str) -> bool:
    """
    Checks if corrected_dt time-of-day is inside [start, end).
    Assumes start < end on same day (true for 04:40–05:05).
    """
    sh, sm = hhmm_to_hour_min(start_hhmm)
    eh, em = hhmm_to_hour_min(end_hhmm)

    start_dt = corrected_dt.replace(hour=sh, minute=sm, second=0, microsecond=0)
    end_dt = corrected_dt.replace(hour=eh, minute=em, second=0, microsecond=0)

    return start_dt <= corrected_dt < end_dt


# -----------------------------
# Sidebar Controls
# -----------------------------
st.sidebar.title("Simulation Controls")

reference_mode = st.sidebar.toggle(
    "Reference Display (Police Mode)",
    value=False,
    help="Simulates the gate's official reference screen. Always synced; no drift.",
)

if reference_mode:
    drift = 0
else:
    drift = st.sidebar.slider(
        "Simulated Clock Drift (seconds)",
        min_value=-120,
        max_value=120,
        value=0,
    )

# Device time (possibly drifted)
device_time = int(time.time()) + drift

# Sync logic (prototype simulation)
is_synced = abs(drift) <= SYNC_THRESHOLD_SECONDS

# If reference screen, treat as always synced and accurate
if reference_mode:
    is_synced = True

# Compute corrected_time and choose seed
if is_synced:
    # Simulated beacon offset: if we are synced, we have a trusted offset
    offset = -drift
    corrected_time = device_time + offset  # effectively true time
    seed_to_use = SECRET_SEED
else:
    # No trusted offset -> cannot generate valid token
    corrected_time = device_time           # drifted time
    seed_to_use = UNSYNCED_SEED

corrected_dt = datetime.fromtimestamp(corrected_time)

# Slot enforcement
in_slot = is_within_slot(corrected_dt, SLOT_START_HHMM, SLOT_END_HHMM)

# If not in slot, force invalid pattern (even if synced)
if not in_slot:
    seed_to_use = OUTSIDE_SLOT_SEED

# -----------------------------
# Generate Frame
# -----------------------------
bg_color, grid, digest = generate_frame(SLOT_ID, seed_to_use, corrected_time)

# -----------------------------
# Full-Screen Style
# -----------------------------
st.markdown(
    f"""
    <style>
    .main {{
        background-color: #{bg_color};
    }}
    .grid {{
        display: grid;
        grid-template-columns: repeat(3, 120px);
        gap: 20px;
        justify-content: center;
        margin-top: 70px;
    }}
    .cell {{
        width: 120px;
        height: 120px;
        border-radius: 12px;
        border: 2px solid rgba(255,255,255,0.40);
    }}
    .status {{
        text-align: center;
        font-size: 26px;
        font-weight: 800;
        margin-top: 22px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}
    .badge {{
        display: inline-block;
        padding: 6px 10px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 700;
        margin-top: 10px;
        background: rgba(0,0,0,0.35);
        color: white;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Display Grid (single HTML block so CSS grid works)
# -----------------------------
grid_html = '<div class="grid">'
for color in grid:
    grid_html += f'<div class="cell" style="background-color: #{color};"></div>'
grid_html += '</div>'
st.markdown(grid_html, unsafe_allow_html=True)

# -----------------------------
# Status Display
# -----------------------------
if reference_mode:
    header = "REFERENCE DISPLAY (POLICE)"
    header_color = "white"
else:
    header = "PILGRIM DEVICE"
    header_color = "white"

# Validity status logic
if not in_slot:
    status_text = "NOT IN SLOT (INVALID)"
    status_color = "orange"
elif not is_synced:
    status_text = "UNSYNCED (INVALID)"
    status_color = "red"
else:
    status_text = "SYNCED + IN SLOT (VALID)"
    status_color = "lime"

st.markdown(
    f'<div class="status" style="color:{header_color};">{header}</div>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="status" style="color:{status_color};">{status_text}</div>',
    unsafe_allow_html=True,
)

# -----------------------------
# Info Panel
# -----------------------------
st.markdown("---")
st.write("**Slot ID:**", SLOT_ID)
st.write("**Slot Window:**", f"{SLOT_START_HHMM}–{SLOT_END_HHMM}")
st.write("**Corrected Time (epoch):**", corrected_time)
st.write("**Corrected Time:**", corrected_dt)
st.write("**Drift Applied:**", drift, "seconds")
st.write("**In Slot:**", in_slot)
st.write("**Synced:**", is_synced)
st.write("**Digest (first 16):**", digest[:16] + "...")

# Auto refresh every second
time.sleep(1)
st.rerun()