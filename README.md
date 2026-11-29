# GDPR-Compliant Mini Hospital Management System

A role-based hospital governance and patient record management web application built with **Python**, **Streamlit**, and **SQLite**. The system implements the **CIA Triad (Confidentiality, Integrity, Availability)** across its database, cryptographic utilities, and interface while enforcing core **GDPR** privacy controls.

**Live App:** [https://gdpr-hospital-governance.streamlit.app]

---

## Features

### CIA Triad Architecture
* **Confidentiality:**
  * **Symmetric Encryption at Rest:** Patient names, contact numbers, and clinical diagnoses are encrypted using **Fernet** (`cryptography.fernet`, AES-128-CBC + HMAC-SHA256) before storage in SQLite. Plaintext PII is never written to disk, and `secret.key` is excluded from version control.
  * **Authentication & Query Safety:** Staff credentials are hashed with SHA-256 prior to storage, and all SQLite queries use parameterized placeholders (`?`) to prevent SQL injection.
  * **Role-Based Access Control (RBAC):** Enforces separation of duties across `receptionist`, `doctor`, and `admin` accounts.
* **Integrity:**
  * **Tamper-Evident Audit Logs:** Every system event is recorded in the `logs` table via a sequential SHA-256 hash chain (`prev_hash` $\rightarrow$ `entry_hash`) anchored at `HOSPITAL_AUDIT_ROOT`. Any direct alteration or deletion of database rows breaks the chain and triggers an integrity warning on the Admin dashboard.
* **Availability:**
  * **Exception-Safe Persistence:** Database connections are wrapped in `try / except / finally` blocks so failed or locked transactions close cleanly without crashing the interface.
  * **Disaster Recovery & Monitoring:** Admins can export timestamped CSV backups of the `patients` and `logs` tables from the sidebar, and a persistent footer tracks live session uptime and database synchronization.

### GDPR Controls
* **Express Consent Gate:** Users must explicitly accept the GDPR privacy notice before reaching the login screen; declining halts access immediately.
* **Data Minimization:** Receptionists and Doctors interact with anonymized identifiers (`ANON_XXXX`), masked phone numbers, and redacted diagnoses rather than raw patient identities.
* **Storage Limitation & Auto-Deletion:** Each patient record carries a configurable `retention_expires_at` countdown timer (`30 Days`, `7 Days`, or a `2 Minutes` test window). Expired records are automatically purged by `enforce_gdpr_retention()` and logged as `RETENTION_PURGE` events.
* **Accountability:** Every login, logout, record creation, update, anonymization toggle, and raw-data reveal is tied to the staff member's `user_id`, role, and timestamp.

---

## Project Structure

```text
hospital_privacy_system/
├── .streamlit/
│   └── config.toml         # Custom clinical UI theme
├── demo/                   # Walkthrough recording assets
├── diagram/                # System architecture diagram
├── docs/                   # Technical documentation
├── app.py                  # Streamlit UI, GDPR consent gate & RBAC views
├── database.py             # SQLite schema, credential hashing & CSV backups
├── security.py             # Fernet encryption, masking & SHA-256 hash chain
├── Assignment4.ipynb       # Standalone security verification notebook
└── requirements.txt        # Python dependencies