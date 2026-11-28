import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from database import init_db, get_connection, hash_password, export_table_to_csv
from security import (
    encrypt_data,
    decrypt_data,
    mask_patient_data,
    log_action,
    verify_log_integrity,
)

# Page configuration & DB initialization
st.set_page_config(
    page_title="Community Hospital Management System",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700&display=swap');

    :root {
        --clinical-bg: #DAF1DE;
        --clinical-surface: #F2FAF4;
        --clinical-border: #8EB69B;
        --clinical-ink: #051F20;
        --clinical-pine: #0B2B26;
        --clinical-teal: #163832;
        --clinical-hover: #235347;
    }

    html, body, [data-testid="stAppViewContainer"], .stApp {
        background-color: var(--clinical-bg);
        color: var(--clinical-ink);
        font-family: "Inter", sans-serif;
    }

    header[data-testid="stHeader"], [data-testid="stToolbar"] {
        background-color: var(--clinical-bg);
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3, [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3 {
        color: var(--clinical-ink);
        font-family: "Plus Jakarta Sans", sans-serif;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    p, label, input, textarea, select, [data-testid="stDataFrame"] {
        font-family: "Inter", sans-serif;
    }

    label, [data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] p {
        color: var(--clinical-ink);
    }

    [data-testid="stSidebar"] {
        color: var(--clinical-bg);
        background-color: var(--clinical-pine);
        border-right: 1px solid var(--clinical-border);
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: var(--clinical-bg);
    }

    [data-testid="stForm"] {
        background: var(--clinical-surface);
        border: 1px solid var(--clinical-border);
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
    }

    input, textarea, [data-baseweb="select"] > div {
        border-color: var(--clinical-border) !important;
        border-radius: 8px !important;
        color: var(--clinical-ink) !important;
        background-color: var(--clinical-surface) !important;
    }

    input:focus, textarea:focus {
        border-color: var(--clinical-hover) !important;
        box-shadow: 0 0 0 1px var(--clinical-hover) !important;
    }

    input::placeholder, textarea::placeholder {
        color: var(--clinical-hover);
        opacity: 1;
    }

    [data-baseweb="popover"], [data-baseweb="menu"] {
        color: var(--clinical-ink);
        background-color: var(--clinical-surface);
    }

    [data-testid="stButton"] > button,
    [data-testid="stFormSubmitButton"] > button,
    [data-testid="stDownloadButton"] > button {
        min-height: 2.5rem;
        padding: 0.55rem 1rem;
        border: 1px solid var(--clinical-border);
        border-radius: 8px;
        color: var(--clinical-ink);
        background: var(--clinical-surface);
        font-family: "Inter", sans-serif;
        font-weight: 500;
        transition: background-color 160ms ease, border-color 160ms ease, color 160ms ease;
    }

    [data-testid="stButton"] > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover,
    [data-testid="stDownloadButton"] > button:hover {
        border-color: var(--clinical-hover);
        color: var(--clinical-hover);
    }

    [data-testid="stButton"] > button[kind="primary"],
    [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        border-color: var(--clinical-teal);
        color: #DAF1DE;
        background: var(--clinical-teal);
    }

    [data-testid="stButton"] > button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
        border-color: var(--clinical-hover);
        color: #DAF1DE;
        background: var(--clinical-hover);
    }

    [data-testid="stSidebar"] [data-testid="stButton"] > button,
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] > button {
        border-color: var(--clinical-border);
        color: var(--clinical-bg);
        background: var(--clinical-teal);
    }

    [data-testid="stSidebar"] [data-testid="stButton"] > button:hover,
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] > button:hover {
        border-color: var(--clinical-border);
        color: #FFFFFF;
        background: var(--clinical-hover);
    }

    [data-baseweb="tab-list"] {
        gap: 0.5rem;
        border-bottom: 0;
        padding-bottom: 0.5rem;
    }

    [data-baseweb="tab-list"] [data-baseweb="tab-highlight"] {
        display: none;
    }

    [data-baseweb="tab"] {
        min-height: 2.5rem;
        padding: 8px 18px;
        border: 1px solid var(--clinical-border);
        border-radius: 8px;
        color: var(--clinical-hover);
        background: var(--clinical-surface);
        font-family: "Inter", sans-serif;
        font-weight: 500;
        transition: background-color 160ms ease, border-color 160ms ease, color 160ms ease;
    }

    [data-baseweb="tab"]:hover {
        border-color: var(--clinical-hover);
        color: var(--clinical-hover);
    }

    [data-baseweb="tab"][aria-selected="true"] {
        border-color: var(--clinical-teal);
        color: #DAF1DE;
        background: var(--clinical-teal);
    }

    [data-baseweb="tab"][aria-selected="true"] * {
        color: #DAF1DE;
    }

    [data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid var(--clinical-border);
        border-radius: 10px;
        background: var(--clinical-surface);
        color: var(--clinical-ink);
    }

    [data-testid="stDataFrame"] {
        --gdg-bg-cell: #C4DFCA !important;
        --gdg-bg-cell-medium: #C4DFCA !important;
        --gdg-bg-header: #163832 !important;
        --gdg-bg-header-hovered: #235347 !important;
        --gdg-bg-header-has-focus: #235347 !important;
        --gdg-text-dark: #051F20 !important;
        --gdg-text-medium: #051F20 !important;
        --gdg-text-light: #051F20 !important;
        --gdg-text-header: #DAF1DE !important;
        --gdg-text-group-header: #DAF1DE !important;
        --gdg-border-color: #8EB69B !important;
        --gdg-horizontal-border-color: #8EB69B !important;
        border: 2px solid #235347 !important;
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 4px 14px rgba(5, 31, 32, 0.12) !important;
    }

    .stButton > button[kind="secondary"],
    [data-testid="stBaseButton-secondary"] {
        background-color: #E8F5EC !important;
        color: #0B2B26 !important;
        border: 1.5px solid #235347 !important;
        border-radius: 8px !important;
    }

    .stButton > button[kind="secondary"]:hover,
    [data-testid="stBaseButton-secondary"]:hover {
        background-color: #163832 !important;
        border-color: #051F20 !important;
        color: #DAF1DE !important;
    }

    .stButton > button[kind="secondary"]:hover p,
    .stButton > button[kind="secondary"]:hover span,
    .stButton > button[kind="secondary"]:hover div,
    [data-testid="stBaseButton-secondary"]:hover p,
    [data-testid="stBaseButton-secondary"]:hover span,
    [data-testid="stBaseButton-secondary"]:hover div {
        color: #DAF1DE !important;
    }

    .stButton > button[kind="primary"],
    [data-testid="stBaseButton-primary"],
    [data-testid="stFormSubmitButton"] > button {
        background-color: #163832 !important;
        color: #DAF1DE !important;
        border: 1.5px solid #0B2B26 !important;
        border-radius: 8px !important;
    }

    .stButton > button[kind="primary"]:hover,
    [data-testid="stBaseButton-primary"]:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background-color: #235347 !important;
        border-color: #163832 !important;
        color: #FFFFFF !important;
    }

    [data-testid="stBaseButton-primary"] p,
    [data-testid="stBaseButton-primary"] span,
    [data-testid="stBaseButton-primary"] div,
    [data-testid="stFormSubmitButton"] button p,
    [data-testid="stFormSubmitButton"] button span,
    [data-testid="stFormSubmitButton"] button div,
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span,
    .stButton > button[kind="primary"] div {
        color: #DAF1DE !important;
        font-weight: 600 !important;
    }

    [data-testid="stBaseButton-primary"]:hover p,
    [data-testid="stBaseButton-primary"]:hover span,
    [data-testid="stBaseButton-primary"]:hover div,
    [data-testid="stFormSubmitButton"] button:hover p,
    [data-testid="stFormSubmitButton"] button:hover span,
    [data-testid="stFormSubmitButton"] button:hover div,
    .stButton > button[kind="primary"]:hover p,
    .stButton > button[kind="primary"]:hover span,
    .stButton > button[kind="primary"]:hover div {
        color: #FFFFFF !important;
    }

    /* Sidebar button & download button contrast fix */
    [data-testid="stSidebar"] .stDownloadButton > button,
    [data-testid="stSidebar"] .stButton > button,
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"],
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        background-color: #235347 !important;
        border: 1.5px solid #8EB69B !important;
        border-radius: 8px !important;
        color: #DAF1DE !important;
    }

    [data-testid="stSidebar"] .stDownloadButton > button p,
    [data-testid="stSidebar"] .stDownloadButton > button span,
    [data-testid="stSidebar"] .stDownloadButton > button div,
    [data-testid="stSidebar"] .stButton > button p,
    [data-testid="stSidebar"] .stButton > button span,
    [data-testid="stSidebar"] .stButton > button div {
        color: #DAF1DE !important;
        font-weight: 600 !important;
    }

    [data-testid="stSidebar"] .stDownloadButton > button:hover,
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #163832 !important;
        border-color: #DAF1DE !important;
    }

    [data-testid="stSidebar"] .stDownloadButton > button:hover p,
    [data-testid="stSidebar"] .stDownloadButton > button:hover span,
    [data-testid="stSidebar"] .stButton > button:hover p,
    [data-testid="stSidebar"] .stButton > button:hover span {
        color: #FFFFFF !important;
    }

    [data-testid="stAlert"] {
        border: 1px solid var(--clinical-border);
        border-radius: 10px;
        color: var(--clinical-ink);
        background-color: var(--clinical-bg);
    }

    [data-testid="stSidebar"] [data-testid="stAlert"],
    [data-testid="stSidebar"] [data-testid="stAlert"] p {
        color: var(--clinical-ink);
    }

    [data-testid="stCaptionContainer"] {
        color: var(--clinical-hover);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

init_db()

# Initialize session state variables
if "server_start_time" not in st.session_state:
    st.session_state["server_start_time"] = datetime.now()

if "gdpr_consent" not in st.session_state:
    st.session_state["gdpr_consent"] = False

if "user" not in st.session_state:
    st.session_state["user"] = None

if "show_raw_data" not in st.session_state:
    st.session_state["show_raw_data"] = False

# Helper Functions (DB, RETENTION, AUTH)
def authenticate_user(username: str, password: str):
    # Validates login credentials against the SQLite users table
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        hashed_pw = hash_password(password)
        cursor.execute(
            "SELECT user_id, username, role FROM users WHERE username = ? AND password = ?;",
            (username, hashed_pw),
        )
        return cursor.fetchone() 
    except Exception as e:
        st.error(f"Database authentication error: {e}")
        return None
    finally:
        if conn:
            conn.close()

 # GDPR Storage Limitation (Article 5(1)(e)):
def enforce_gdpr_retention(actor_id: int = 1, actor_role: str = "system") -> int:
    # Checks for patient records whose retention timer has expired and deletes them -> bonus task
    conn = None
    deleted_count = 0
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            "SELECT patient_id, anonymized_name FROM patients WHERE retention_expires_at <= ?;",
            (now_str,),
        )
        expired_rows = cursor.fetchall()

        if expired_rows:
            cursor.execute(
                "DELETE FROM patients WHERE retention_expires_at <= ?;",
                (now_str,),
            )
            conn.commit()
            deleted_count = len(expired_rows)
            expired_ids = ", ".join(row["anonymized_name"] for row in expired_rows)
            log_action(
                actor_id,
                actor_role,
                "RETENTION_PURGE",
                f"Auto-deleted {deleted_count} expired record(s): {expired_ids}",
            )
        return deleted_count
    except Exception as e:
        st.error(f"Retention check error: {e}")
        return 0
    finally:
        if conn:
            conn.close()

def fetch_all_patients():
    # Retrieves all patient records safely
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients ORDER BY patient_id ASC;")
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Error fetching patient records: {e}")
        return []
    finally:
        if conn:
            conn.close()

def fetch_all_logs():
    # Retrieves all audit log entries in reverse chronological order
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM logs ORDER BY log_id DESC;")
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Error fetching audit logs: {e}")
        return []
    finally:
        if conn:
            conn.close()


def format_remaining_time(expires_at_str: str) -> str: 
    # Calculates a human-readable countdown for the GDPR retention timer -> BONUS
    try:
        expires_dt = datetime.strptime(expires_at_str, "%Y-%m-%d %H:%M:%S")
        remaining = expires_dt - datetime.now()
        if remaining.total_seconds() <= 0:
            return "Expired (Pending Purge)"
        days = remaining.days
        hours, remainder = divmod(remaining.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        if days > 0:
            return f"{days}d {hours}h {minutes}m left"
        return f"{hours}h {minutes}m left"
    except Exception:
        return expires_at_str


# 1. GDPR FEATURE USER CONSENT BANNER -> BONUS
if not st.session_state["gdpr_consent"]:
    st.title("Community Hospital Management System")
    st.warning(
        "**GDPR Privacy & Express Consent Notice (Articles 5, 6 & 13)**\n\n"
        "In accordance with GDPR data minimization and transparency principles:\n"
        "- Patient PII (names, contacts, diagnoses) is encrypted at rest using Fernet (AES-128-CBC + HMAC).\n"
        "- Access is strictly enforced via Role-Based Access Control (Admin, Doctor, Receptionist).\n"
        "- All user sessions and record actions are recorded in a tamper-evident audit log.\n"
        "- Patient records are automatically purged once their GDPR retention period expires."
    )
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Accept and Continue", type="primary"):
            st.session_state["gdpr_consent"] = True
            st.rerun()
    with col2:
        if st.button("Decline"):
            st.error("Access denied. Express consent is required to use this system.")
    st.stop()


# 2. LOGIN AUTHENTICATION VIEW
if st.session_state["user"] is None:
    st.title("Community Hospital Management Portal")
    st.subheader("Staff Access Portal")

    with st.form("login_form"):
        username_input = st.text_input("Username", placeholder="e.g., admin, Dr. Bob, Alice_recep")
        password_input = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary")

        if submitted:
            if not username_input.strip() or not password_input:
                st.error("Please enter both username and password.")
            else:
                user_row = authenticate_user(username_input.strip(), password_input)
                if user_row:
                    st.session_state["user"] = dict(user_row)
                    st.session_state["show_raw_data"] = False
                    log_action(
                        user_row["user_id"],
                        user_row["role"],
                        "LOGIN",
                        f"User '{user_row['username']}' logged in successfully.",
                    )
                    st.rerun()
                else:
                    st.error("Invalid username or password. Access denied.")


# 3. AUTHENTICATED RBAC DASHBOARD
else:
    user = st.session_state["user"]
    role = user["role"]

    # Run GDPR retention cleanup automatically on dashboard load
    purged = enforce_gdpr_retention(user["user_id"], role)
    if purged > 0:
        st.toast(f"GDPR Retention Timer: {purged} expired record(s) automatically purged.")

    # Sidebar Profile & Availability Controls
    st.sidebar.title("Session and RBAC Information")
    st.sidebar.success(f"**User:** {user['username']}\n\n**Role:** `{role.upper()}`")

    st.sidebar.markdown("---")
    if role == "admin":
        st.sidebar.subheader("Availability and Backup")
        patients_csv = export_table_to_csv("patients")
        logs_csv = export_table_to_csv("logs")
        st.sidebar.download_button(
            label="Export Patients CSV",
            data=patients_csv,
            file_name=f"patients_backup_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
        )
        st.sidebar.download_button(
            label="Export Audit Logs CSV",
            data=logs_csv,
            file_name=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
        )

    st.sidebar.markdown("---")
    if st.sidebar.button("Logout"):
        log_action(
            user["user_id"],
            role,
            "LOGOUT",
            f"User '{user['username']}' logged out.",
        )
        st.session_state["user"] = None
        st.session_state["show_raw_data"] = False
        st.rerun()

    st.title("Patient Data & Privacy Governance")

    # ------------------------------------------
    # ROLE 1: ADMIN VIEW (Full Access + Audit Logs + Reversible Anonymization)
    # ------------------------------------------
    if role == "admin":
        tab_patients, tab_audit, tab_analytics = st.tabs(
            ["Patient Records and Anonymization", "Integrity Audit Logs", "Activity Analytics"]
        )

        with tab_patients:
            st.subheader("Patient Data Governance")
            col_a, col_b, col_c = st.columns([2, 2, 2])

            with col_a:
                if st.button("Anonymize All Records"):
                    conn = None
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE patients SET is_anonymized = 1;")
                        conn.commit()
                        st.session_state["show_raw_data"] = False
                        log_action(
                            user["user_id"],
                            role,
                            "ANONYMIZE_DATA",
                            "Admin enforced masked/anonymized state across all patient records.",
                        )
                        st.success("All patient records are now masked.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to anonymize records: {e}")
                    finally:
                        if conn:
                            conn.close()

            with col_b:
                # Bonus: Reversible Anonymization via Fernet Decryption
                if not st.session_state["show_raw_data"]:
                    if st.button("Reveal Decrypted Raw Data"):
                        st.session_state["show_raw_data"] = True
                        log_action(
                            user["user_id"],
                            role,
                            "REVEAL_RAW_DATA",
                            "Admin decrypted raw patient PII via Fernet key.",
                        )
                        st.rerun()
                else:
                    if st.button("Hide Raw Data (Re-Mask)"):
                        st.session_state["show_raw_data"] = False
                        log_action(
                            user["user_id"],
                            role,
                            "MASK_DATA",
                            "Admin re-masked patient PII view.",
                        )
                        st.rerun()

            with col_c:
                if st.button("Refresh and Check Retention"):
                    log_action(user["user_id"], role, "VIEW_RECORDS", "Admin refreshed patient records.")
                    st.rerun()

            patients = fetch_all_patients()
            if not patients:
                st.info("No patient records found. Switch to Receptionist or add a test patient below.")
            else:
                display_rows = []
                for p in patients:
                    row_dict = {
                        "Patient ID": p["patient_id"],
                        "Anonymized Name": p["anonymized_name"],
                        "Anonymized Contact": p["anonymized_contact"],
                        "Anonymized Diagnosis": p["anonymized_diagnosis"],
                        "Date Added": p["date_added"],
                        "GDPR Retention Timer": format_remaining_time(p["retention_expires_at"]),
                    }
                    if st.session_state["show_raw_data"]:
                        row_dict["Decrypted Name"] = decrypt_data(p["name"])
                        row_dict["Decrypted Contact"] = decrypt_data(p["contact"])
                        row_dict["Decrypted Diagnosis"] = decrypt_data(p["diagnosis"])
                    else:
                        row_dict["Encrypted Name (Ciphertext)"] = p["name"][:22] + "..."
                    display_rows.append(row_dict)

                st.dataframe(pd.DataFrame(display_rows), use_container_width=True)

        with tab_audit: 
            st.subheader("Tamper-Evident Integrity Audit Log (SHA-256 Hash Chain)")
            is_valid, status_msg = verify_log_integrity()
            if is_valid:
                st.success(f"Integrity verified: {status_msg}")
            else:
                st.error(f"Integrity alert: {status_msg}")

            logs = fetch_all_logs()
            if logs:
                df_logs = pd.DataFrame([dict(row) for row in logs])
                st.dataframe(df_logs, use_container_width=True)
            else:
                st.info("No audit logs recorded yet.")

        with tab_analytics: # BONUS
            st.subheader("Real-Time System Activity & Compliance Metrics")
            logs = fetch_all_logs()
            if logs:
                df_logs = pd.DataFrame([dict(row) for row in logs])
                df_logs["date"] = pd.to_datetime(df_logs["timestamp"]).dt.date

                col_chart1, col_chart2 = st.columns(2)
                with col_chart1:
                    st.markdown("**User Actions Per Day**")
                    daily_counts = df_logs.groupby("date").size().rename("Actions")
                    st.bar_chart(daily_counts)

                with col_chart2:
                    st.markdown("**Actions Breakdown by Event Type**")
                    action_counts = df_logs["action"].value_counts().rename("Count")
                    st.bar_chart(action_counts)
            else:
                st.info("Activity graphs will populate as users interact with the system.")

    # ROLE 2: DOCTOR VIEW (Anonymized Data Only)
    elif role == "doctor":
        st.subheader("Clinical Consultation View (Anonymized Patient Records)")
        st.info(
            "**Confidentiality Enforcement:** Under GDPR Data Minimization, Doctors only access "
            "anonymized patient identifiers (`ANON_XXXX`) and masked contacts."
        )

        if st.button("Refresh Clinical List"):
            log_action(user["user_id"], role, "VIEW_RECORDS", "Doctor viewed anonymized patient records.")
            st.rerun()

        patients = fetch_all_patients()
        if not patients:
            st.warning("No patient records available.")
        else:
            doc_rows = []
            for p in patients:
                doc_rows.append({
                    "Patient ID": p["patient_id"],
                    "Patient Code": p["anonymized_name"],
                    "Masked Contact": p["anonymized_contact"],
                    "Clinical Note / Diagnosis": p["anonymized_diagnosis"],
                    "Date Added": p["date_added"],
                    "GDPR Retention": format_remaining_time(p["retention_expires_at"]),
                })
            st.dataframe(pd.DataFrame(doc_rows), use_container_width=True)

    # ROLE 3: RECEPTIONIST VIEW (Add/Edit Records Only — Cannot View Sensitive Data)
    elif role == "receptionist":
        st.subheader("Patient Registration and Record Updates")
        st.info(
            "**Role Restriction:** Receptionists can register new patients and update existing entries. "
            "All PII is encrypted with Fernet before storage, and sensitive medical data cannot be viewed."
        )

        tab_add, tab_edit = st.tabs(["Register New Patient", "Update Existing Patient"])

        with tab_add:
            with st.form("add_patient_form", clear_on_submit=True):
                p_name = st.text_input("Patient Full Name")
                p_contact = st.text_input("Contact Number (e.g., 555-123-4592)")
                p_diagnosis = st.text_input("Initial Diagnosis / Reason for Visit")
                retention_choice = st.selectbox(
                    "GDPR Data Retention Period",
                    options=[
                        ("30 Days (Standard Outpatient)", 30 * 24 * 60),
                        ("7 Days (Short-Term Lab Visit)", 7 * 24 * 60),
                        ("2 Minutes (Live Demo Expiry Test)", 2),
                    ],
                    format_func=lambda x: x[0],
                )
                submit_add = st.form_submit_button("Encrypt & Save Patient", type="primary")

                if submit_add:
                    if not p_name.strip() or not p_contact.strip() or not p_diagnosis.strip():
                        st.error("All patient fields are required.")
                    else:
                        conn = None
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()

                            # Determine next index for ANON_100X code
                            cursor.execute("SELECT COALESCE(MAX(patient_id), 0) + 1 AS next_id FROM patients;")
                            next_id = cursor.fetchone()["next_id"]

                            anon_name, anon_contact, anon_diag = mask_patient_data(
                                next_id, p_contact.strip(), p_diagnosis.strip()
                            )
                            enc_name = encrypt_data(p_name.strip())
                            enc_contact = encrypt_data(p_contact.strip())
                            enc_diag = encrypt_data(p_diagnosis.strip())

                            now = datetime.now()
                            date_added = now.strftime("%Y-%m-%d %H:%M:%S")
                            expires_at = (now + timedelta(minutes=retention_choice[1])).strftime(
                                "%Y-%m-%d %H:%M:%S"
                            )

                            cursor.execute(
                                """
                                INSERT INTO patients (
                                    name, contact, diagnosis,
                                    anonymized_name, anonymized_contact, anonymized_diagnosis,
                                    is_anonymized, date_added, retention_expires_at
                                ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?);
                                """,
                                (
                                    enc_name,
                                    enc_contact,
                                    enc_diag,
                                    anon_name,
                                    anon_contact,
                                    anon_diag,
                                    date_added,
                                    expires_at,
                                ),
                            )
                            conn.commit()
                            log_action(
                                user["user_id"],
                                role,
                                "ADD_PATIENT",
                                f"Registered patient {anon_name} with retention until {expires_at}.",
                            )
                            st.success(f"Patient registered and encrypted as **{anon_name}**!")
                        except Exception as e:
                            st.error(f"Failed to add patient: {e}")
                        finally:
                            if conn:
                                conn.close()

        with tab_edit:
            patients = fetch_all_patients()
            if not patients:
                st.warning("No patient records exist yet to update.")
            else:
                patient_options = {
                    f"ID {p['patient_id']} — {p['anonymized_name']} (Added: {p['date_added']})": p["patient_id"]
                    for p in patients
                }
                selected_label = st.selectbox("Select Patient Record (Masked View)", list(patient_options.keys()))
                selected_id = patient_options[selected_label]

                with st.form("edit_patient_form", clear_on_submit=True):
                    new_name = st.text_input("Updated Full Name")
                    new_contact = st.text_input("Updated Contact Number")
                    new_diagnosis = st.text_input("Updated Diagnosis")
                    submit_edit = st.form_submit_button("Encrypt & Update Record")

                    if submit_edit:
                        if not new_name.strip() or not new_contact.strip() or not new_diagnosis.strip():
                            st.error("Please fill in all fields to update the record.")
                        else:
                            conn = None
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()
                                anon_name, anon_contact, anon_diag = mask_patient_data(
                                    selected_id, new_contact.strip(), new_diagnosis.strip()
                                )
                                cursor.execute(
                                    """
                                    UPDATE patients
                                    SET name = ?, contact = ?, diagnosis = ?,
                                        anonymized_name = ?, anonymized_contact = ?, anonymized_diagnosis = ?
                                    WHERE patient_id = ?;
                                    """,
                                    (
                                        encrypt_data(new_name.strip()),
                                        encrypt_data(new_contact.strip()),
                                        encrypt_data(new_diagnosis.strip()),
                                        anon_name,
                                        anon_contact,
                                        anon_diag,
                                        selected_id,
                                    ),
                                )
                                conn.commit()
                                log_action(
                                    user["user_id"],
                                    role,
                                    "UPDATE_PATIENT",
                                    f"Updated encrypted details for {anon_name} (ID {selected_id}).",
                                )
                                st.success(f"Record **{anon_name}** updated and re-encrypted successfully.")
                            except Exception as e:
                                st.error(f"Update failed: {e}")
                            finally:
                                if conn:
                                    conn.close()

        # Receptionist sees only non-sensitive masked directory (no raw names, contacts, or diagnoses)
        st.markdown("### Registered Patient Directory (Masked Non-Sensitive View)")
        patients = fetch_all_patients()
        if patients:
            recep_rows = [
                {
                    "Patient ID": p["patient_id"],
                    "Assigned Code": p["anonymized_name"],
                    "Date Registered": p["date_added"],
                    "GDPR Retention": format_remaining_time(p["retention_expires_at"]),
                }
                for p in patients
            ]
            st.dataframe(pd.DataFrame(recep_rows), use_container_width=True)


# 4. AVAILABILITY FOOTER (UPTIME & LAST SYNC)
st.divider()
uptime = datetime.now() - st.session_state["server_start_time"]
uptime_str = str(uptime).split(".")[0]
st.caption(
    f"🟢 Status: Online | Uptime: `{uptime_str}` | "
    f"Last Sync: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`"
)