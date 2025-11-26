import streamlit as st
import subprocess
import sys
import os

st.set_page_config(page_title="LocalVault Authentication", page_icon="🔐", layout="centered")
st.markdown("<h1 style='text-align:center; margin-top: 20px;'>🔐 LocalVault</h1>", unsafe_allow_html=True)

# --- Session state setup ---
if "mode" not in st.session_state:
    st.session_state.mode = None
if "name" not in st.session_state:
    st.session_state.name = ""

# --- Button Layout ---
col1, col2, col3 = st.columns([1, 1, 1])
with col1:
    if st.button("🆕 New User"):
        st.session_state.mode = "new"
with col3:
    if st.button("👤 Existing User"):
        st.session_state.mode = "existing"

# --- Helper to run script ---
def run_script(script, args=None):
    script_path = os.path.join(os.getcwd(), script)
    if not os.path.exists(script_path):
        st.error(f"Script not found: {script_path}")
        return

    cmd = [sys.executable, script_path]
    if args:
        cmd.extend(args)

    st.info(f"Running {script}... Please wait.")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.stdout:
        st.code(result.stdout, language="text")
    if result.stderr:
        st.error(result.stderr)
    if result.returncode == 0:
        st.success(f"{script} executed successfully ✅")
    else:
        st.error(f"{script} exited with code {result.returncode}")

# --- NEW USER FLOW ---
if st.session_state.mode == "new":
    st.subheader("Register a New User")
    st.session_state.name = st.text_input("Enter your name:", st.session_state.name)

    if st.session_state.name:
        st.info(f"Hello, **{st.session_state.name}**! Please place your finger on the sensor to enroll.")
        if st.button("Start Enrollment"):
            run_script("Enroll.py", [st.session_state.name])
    else:
        st.warning("Please enter your name to continue.")

# --- EXISTING USER FLOW ---
elif st.session_state.mode == "existing":
    st.subheader("Authenticate Existing User")
    st.session_state.name = st.text_input("Enter your name:", st.session_state.name)

    # ✅ fixed typo (was st.seesion_state)
    if st.session_state.name:
        st.info("Please place your finger on the sensor for verification.")
        if st.button("Start Verification"):
            run_script("Search.py", [st.session_state.name])
    else:
        st.warning("Please enter your name to continue.")
