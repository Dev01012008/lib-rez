# Final Code: Standalone Streamlit UI with Local JSON File Storage

import streamlit as st
import time
import json
import os

# ---------- 1. CONFIG AND FILE SETUP ----------
ROWS = 10
COLS = 15
JSON_FILE_PATH = "seat_reservations.json"  # The local file to store data

st.set_page_config(page_title="Library Seat Reservation", layout="wide")

# ---------- 2. DATA HANDLING FUNCTIONS (Load & Save) ----------

def load_data():
    """Loads reservation data from the local JSON file."""
    if os.path.exists(JSON_FILE_PATH):
        try:
            with open(JSON_FILE_PATH, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            # Handle case where file is empty or corrupted
            return []
    # If the file doesn't exist, start with an empty list
    return [[{"name": None, "reg": None, "until": None} for _ in range(COLS)] for _ in range(ROWS)]

def save_data(data):
    """Saves the current reservation data to the local JSON file."""
    with open(JSON_FILE_PATH, "w") as f:
        json.dump(data, f, indent=4)

# ---------- 3. SESSION STATE AND INITIAL LOAD ----------
# Load data from the file into session_state only once when the app starts.
if "seats" not in st.session_state:
    st.session_state.seats = load_data()

if "selected_seat" not in st.session_state:
    st.session_state.selected_seat = None


# ---------- 4. HELPER FUNCTIONS (State-Based) ----------
def is_reserved(row, col):
    """Checks if a seat is reserved based on the session_state data."""
    seat = st.session_state.seats[row][col]
    if seat and seat.get("until"):
        return seat["until"] > time.time()
    return False

def has_active_reservation(reg_no):
    """Checks if a registration number already has an active reservation."""
    for r in range(ROWS):
        for c in range(COLS):
            seat = st.session_state.seats[r][c]
            if seat and seat.get("reg") == reg_no and is_reserved(r, c):
                return True
    return False

# ---------- 5. STREAMLIT UI CODE ----------

# --- CSS for UI Styling ---
st.markdown(
    """
    <style>
      :root{
        --seat-size: 48px;
        --seat-radius: 10px;
        --seat-font-w: 700;
        --seat-font-size: 0.95rem;
        --seat-border: 1px solid rgba(255,255,255,0.12);
        --green:#2e7d32;
        --red:#c62828;
      }
      .stButton > button {
        width: var(--seat-size) !important; height: var(--seat-size) !important;
        padding: 0 !important; border-radius: var(--seat-radius) !important;
        border: var(--seat-border) !important; font-weight: var(--seat-font-w) !important;
        font-size: var(--seat-font-size) !important; background: var(--green) !important;
        color: #fff !important; display: inline-flex !important;
        align-items: center !important; justify-content: center !important;
        box-shadow: none !important;
      }
      .seat-btn {
        width: var(--seat-size); height: var(--seat-size);
        padding: 0; border-radius: var(--seat-radius);
        border: var(--seat-border); font-weight: var(--seat-font-w);
        font-size: var(--seat-font-size); color: #fff;
        box-shadow: none; display: inline-flex;
        align-items: center; justify-content: center;
        background-color: var(--red);
      }
      .stButton [data-testid="stWidgetTooltipIcon"] { display: none !important; }
      .row{display:flex;align-items:center;gap:12px;margin:8px 0;}
      .lbl{width:140px;min-width:140px;font-weight:700;}
      .box{flex:1;max-width:600px;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- User Input Fields ---
wrap = st.container()
with wrap:
    st.markdown("<div class='row'><div class='lbl'>NAME :</div><div class='box'>", unsafe_allow_html=True)
    name = st.text_input("Name", label_visibility="collapsed", placeholder="Enter your name", key="user_name")
    st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown("<div class='row'><div class='lbl'>REG NO. :</div><div class='box'>", unsafe_allow_html=True)
    reg = st.text_input("Reg No.", label_visibility="collapsed", placeholder="Enter registration number", key="user_reg")
    st.markdown("</div></div>", unsafe_allow_html=True)

# --- Title ---
st.markdown("<h1 style='text-align:center; margin-top:4px;'>Library Seat Reservation</h1>", unsafe_allow_html=True)

# --- Seat Grid ---
for i in range(ROWS):
    cols = st.columns(COLS, gap="small")
    for j in range(COLS):
        # Clear expired reservations on the fly
        if is_reserved(i, j):
            reserved = True
        else:
            # If the seat reservation has expired, clear it
            if st.session_state.seats[i][j] and st.session_state.seats[i][j].get("until"):
                st.session_state.seats[i][j] = {"name": None, "reg": None, "until": None}
            reserved = False

        seat = st.session_state.seats[i][j]
        label = f"{i+1}-{j+1}"

        if reserved:
            title = f"Occupied by {seat['name']} ({seat['reg']})"
            cols[j].markdown(
                f"<button class='seat-btn' title='{title}' disabled>{label}</button>",
                unsafe_allow_html=True,
            )
        else:
            if cols[j].button(label, key=f"seat_{i}_{j}"):
                st.session_state.selected_seat = (i, j)

# --- Reservation Panel ---
if st.session_state.selected_seat:
    r, c = st.session_state.selected_seat
    st.subheader(f"Reserve Seat Row {r+1}, Col {c+1}")
    minutes = st.number_input("Duration (minutes)", 1, 240, 30, key="dur_input")

    col_ok, col_cancel = st.columns(2)
    if col_ok.button("Confirm Reservation", key="confirm_btn"):
        if not name or not reg:
            st.warning("Please fill both Name and Reg No. before reserving.")
        elif has_active_reservation(reg):
            st.warning(f"Registration number '{reg}' already has an active reservation.")
        else:
            # Update the session_state with new reservation
            st.session_state.seats[r][c]["name"] = name
            st.session_state.seats[r][c]["reg"] = reg
            st.session_state.seats[r][c]["until"] = time.time() + minutes * 60
            
            # Save the updated data to the local file
            save_data(st.session_state.seats)
            
            st.session_state.selected_seat = None
            st.rerun()

    if col_cancel.button("Cancel", key="cancel_btn"):
        st.session_state.selected_seat = None
        st.rerun()

# --- Legend ---
st.markdown(
    """
    <div style="margin-top:16px;">
        <span style="display:inline-block;width:18px;height:18px;background:#2e7d32;margin-right:8px;border-radius:4px;"></span>Available
        &nbsp;&nbsp;
        <span style="display:inline-block;width:18px;height:18px;background:#c62828;margin-right:8px;border-radius:4px;"></span>Occupied
    </div>
    """,
    unsafe_allow_html=True,
)