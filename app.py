import sqlite3
from datetime import datetime

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st


# ----------------------------------
# 1. PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="SmartCivic AI",
    page_icon="🏙️",
    layout="wide"
)


# ----------------------------------
# 2. DATABASE CONNECTION
# ----------------------------------

DB_NAME = "smartcivic.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


# ----------------------------------
# 3. AI PRIORITY PREDICTION
# ----------------------------------

def predict_priority(description):
    text = description.lower()

    high_keywords = [
        "fire",
        "accident",
        "sparking",
        "electric shock",
        "emergency",
        "dangerous",
        "gas leak",
        "flood",
        "collapsed"
    ]

    medium_keywords = [
        "pothole",
        "road damage",
        "water leakage",
        "drainage",
        "street light",
        "garbage overflow",
        "sewage"
    ]

    for word in high_keywords:
        if word in text:
            return "High"

    for word in medium_keywords:
        if word in text:
            return "Medium"

    return "Low"


# ----------------------------------
# 4. CREATE DATABASE TABLES
# ----------------------------------

def create_table():
    conn = connect_db()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                created_at TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS complaint_status_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint_id INTEGER NOT NULL,
                old_status TEXT,
                new_status TEXT NOT NULL,
                changed_at TEXT
            )
        """)

        # Add the priority column to older databases, if required.
        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(complaints)"
            ).fetchall()
        ]

        if "priority" not in columns:
            conn.execute("""
                ALTER TABLE complaints
                ADD COLUMN priority TEXT DEFAULT 'Low'
            """)

        conn.commit()

    finally:
        conn.close()


create_table()


# ----------------------------------
# 5. LOAD AI MODEL
# ----------------------------------

@st.cache_resource
def load_model():
    return joblib.load("complaint_model.pkl")


try:
    model = load_model()
except FileNotFoundError:
    st.error(
        "AI model file 'complaint_model.pkl' was not found. "
        "Place it in the same folder as app.py and restart the app."
    )
    st.stop()
except Exception as error:
    st.error(f"Unable to load the AI model: {error}")
    st.stop()


# ----------------------------------
# 6. APPLICATION HEADING
# ----------------------------------

st.title("🏙️ SmartCivic AI")
st.subheader("Smart Public Complaint Management System")
st.write("Report public problems and help build a better city.")
st.divider()


# ----------------------------------
# 7. SUCCESS MESSAGE
# ----------------------------------

if "success_message" in st.session_state:
    st.success(st.session_state.pop("success_message"))


# ----------------------------------
# 8. GET COMPLAINTS FROM DATABASE
# ----------------------------------

def get_complaints():
    conn = connect_db()

    try:
        return pd.read_sql_query(
            "SELECT * FROM complaints ORDER BY id DESC",
            conn
        )
    finally:
        conn.close()


complaints = get_complaints()

def show_dashboard():
    """Civic overview and AI insights dashboard."""
    complaints = get_complaints()

    st.header("📊 SmartCivic AI - Civic Dashboard")

    total = len(complaints)

    if not complaints.empty:
        pending = int((complaints["status"] == "Pending").sum())
        in_progress = int((complaints["status"] == "In Progress").sum())
        resolved = int((complaints["status"] == "Resolved").sum())
    else:
        pending = 0
        in_progress = 0
        resolved = 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Complaints", total)
    col2.metric("Pending Complaints", pending)
    col3.metric("In Progress", in_progress)
    col4.metric("Resolved Complaints", resolved)

    st.divider()


    # ----------------------------------
    # 10. AI INSIGHTS DASHBOARD
    # ----------------------------------

    st.subheader("📈 AI Insights Dashboard")

    if not complaints.empty:
        category_counts = (
            complaints["category"]
            .fillna("Unknown")
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Count")
        )

        category_fig = px.bar(
            category_counts,
            x="Category",
            y="Count",
            color="Category",
            title="Complaints by Category"
        )
        st.plotly_chart(
            category_fig,
            use_container_width=True,
            key="civic_category_chart"
        )

        status_counts = (
            complaints["status"]
            .fillna("Unknown")
            .value_counts()
            .rename_axis("Status")
            .reset_index(name="Count")
        )

        status_fig = px.pie(
            status_counts,
            names="Status",
            values="Count",
            title="Complaint Status Distribution"
        )
        st.plotly_chart(
            status_fig,
            use_container_width=True,
            key="civic_status_chart"
        )

        priority_counts = (
            complaints["priority"]
            .fillna("Low")
            .value_counts()
            .reindex(["High", "Medium", "Low"], fill_value=0)
            .rename_axis("Priority")
            .reset_index(name="Count")
        )

        priority_fig = px.bar(
            priority_counts,
            x="Priority",
            y="Count",
            color="Priority",
            title="Complaints by Priority",
            category_orders={"Priority": ["High", "Medium", "Low"]}
        )
        st.plotly_chart(
            priority_fig,
            use_container_width=True,
            key="civic_priority_chart"
        )

        priority_pie = px.pie(
            priority_counts,
            names="Priority",
            values="Count",
            title="Priority Distribution"
        )
        st.plotly_chart(
            priority_pie,
            use_container_width=True,
            key="civic_priority_pie"
        )
    else:
        st.info("No complaints available for AI insights yet.")

    st.divider()


def show_submit_complaint():
    """Public complaint submission form."""
    st.header("📝 Submit a Public Complaint")

    with st.form("complaint_form"):
        name = st.text_input("Your Name")

        st.info(
            "AI will automatically identify your complaint category and priority."
        )

        location = st.text_input("Complaint Location")
        description = st.text_area("Describe Your Problem")
        submit = st.form_submit_button("Submit Complaint")

        if submit:
            if name.strip() and location.strip() and description.strip():
                try:
                    predicted_category = str(
                        model.predict([description.strip()])[0]
                    )
                    priority = predict_priority(description.strip())
                    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    conn = connect_db()

                    try:
                        cursor = conn.cursor()

                        cursor.execute("""
                            INSERT INTO complaints
                            (
                                name,
                                category,
                                location,
                                description,
                                status,
                                created_at,
                                priority
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            name.strip(),
                            predicted_category,
                            location.strip(),
                            description.strip(),
                            "Pending",
                            created_at,
                            priority
                        ))

                        complaint_id = cursor.lastrowid

                        # Record the initial registration status.
                        cursor.execute("""
                            INSERT INTO complaint_status_history
                            (
                                complaint_id,
                                old_status,
                                new_status,
                                changed_at
                            )
                            VALUES (?, ?, ?, ?)
                        """, (
                            complaint_id,
                            "Not Set",
                            "Pending",
                            created_at
                        ))

                        conn.commit()
                    finally:
                        conn.close()

                    st.session_state["success_message"] = (
                        f"Complaint submitted successfully! "
                        f"Complaint ID: {complaint_id}. "
                        f"AI Category: {predicted_category}. "
                        f"Priority: {priority}"
                    )
                    st.rerun()

                except Exception as error:
                    st.error(f"Unable to submit complaint: {error}")
            else:
                st.error("Please fill in all the fields.")

    st.divider()


def show_search_complaints():
    """Search and filter submitted complaints."""
    complaints = get_complaints()

    st.header("🔎 Search and Filter Complaints")

    complaints = get_complaints()

    if not complaints.empty:
        search = st.text_input(
            "Search by Name, Location or Description",
            key="complaint_search"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            category_options = ["All"] + sorted(
                complaints["category"].dropna().astype(str).unique().tolist()
            )
            category_filter = st.selectbox(
                "Filter by Category",
                category_options
            )

        with col2:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "Pending", "In Progress", "Resolved"]
            )

        with col3:
            priority_filter = st.selectbox(
                "Filter by Priority",
                ["All", "High", "Medium", "Low"]
            )

        filtered = complaints.copy()

        if search.strip():
            search_mask = (
                filtered["name"].astype(str).str.contains(
                    search, case=False, na=False
                )
                | filtered["location"].astype(str).str.contains(
                    search, case=False, na=False
                )
                | filtered["description"].astype(str).str.contains(
                    search, case=False, na=False
                )
            )
            filtered = filtered[search_mask]

        if category_filter != "All":
            filtered = filtered[filtered["category"] == category_filter]

        if status_filter != "All":
            filtered = filtered[filtered["status"] == status_filter]

        if priority_filter != "All":
            filtered = filtered[filtered["priority"] == priority_filter]

        st.write("Matching Complaints:", len(filtered))
        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No complaints available yet.")

    st.divider()


def show_admin():
    """Admin authentication and complaint management."""
    complaints = get_complaints()

    st.header("🔐 Admin Login")

    # Demo credentials for local development only.
    # Change these before deploying the application publicly.
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "SmartCivic@123"

    if "admin_logged_in" not in st.session_state:
        st.session_state["admin_logged_in"] = False

    if not st.session_state["admin_logged_in"]:
        with st.form("admin_login_form"):
            username = st.text_input("Admin Username")
            password = st.text_input(
                "Admin Password",
                type="password"
            )
            login_button = st.form_submit_button("Login")

            if login_button:
                if (
                    username == ADMIN_USERNAME
                    and password == ADMIN_PASSWORD
                ):
                    st.session_state["admin_logged_in"] = True
                    st.success("Admin Login Successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
    else:
        st.success("Welcome, Administrator!")

        if st.button("Logout", key="admin_logout"):
            st.session_state["admin_logged_in"] = False
            st.rerun()

        st.divider()


        # ----------------------------------
        # 14. ADMIN DASHBOARD
        # ----------------------------------

        st.header("🛠️ Admin Dashboard")

        admin_data = get_complaints()

        if not admin_data.empty:
            total_admin = len(admin_data)
            pending_admin = int(
                (admin_data["status"] == "Pending").sum()
            )
            progress_admin = int(
                (admin_data["status"] == "In Progress").sum()
            )
            resolved_admin = int(
                (admin_data["status"] == "Resolved").sum()
            )

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Complaints", total_admin)
            col2.metric("Pending", pending_admin)
            col3.metric("In Progress", progress_admin)
            col4.metric("Resolved", resolved_admin)

            st.divider()

            st.subheader("📋 All Complaints")
            st.dataframe(
                admin_data,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("✏️ Update Complaint Status")

            complaint_options = {
                f"Complaint ID: {int(row['id'])} - {row['category']}":
                int(row["id"])
                for _, row in admin_data.iterrows()
            }

            with st.form("admin_update_form"):
                selected_complaint = st.selectbox(
                    "Select Complaint",
                    list(complaint_options.keys())
                )

                new_status = st.selectbox(
                    "Select New Status",
                    ["Pending", "In Progress", "Resolved"]
                )

                update_button = st.form_submit_button(
                    "Update Complaint"
                )

                if update_button:
                    complaint_id = complaint_options[selected_complaint]
                    conn = connect_db()

                    try:
                        cursor = conn.cursor()

                        cursor.execute(
                            "SELECT status FROM complaints WHERE id = ?",
                            (complaint_id,)
                        )
                        result = cursor.fetchone()

                        if result is None:
                            st.error("Complaint not found.")
                        else:
                            old_status = result[0]

                            if old_status == new_status:
                                st.info(
                                    "The complaint already has this status."
                                )
                            else:
                                changed_at = datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                )

                                cursor.execute("""
                                    UPDATE complaints
                                    SET status = ?
                                    WHERE id = ?
                                """, (new_status, complaint_id))

                                cursor.execute("""
                                    INSERT INTO complaint_status_history
                                    (
                                        complaint_id,
                                        old_status,
                                        new_status,
                                        changed_at
                                    )
                                    VALUES (?, ?, ?, ?)
                                """, (
                                    complaint_id,
                                    old_status,
                                    new_status,
                                    changed_at
                                ))

                                conn.commit()
                                st.success(
                                    f"Complaint {complaint_id} updated successfully!"
                                )
                                st.rerun()

                    except Exception as error:
                        conn.rollback()
                        st.error(f"Error updating complaint: {error}")
                    finally:
                        conn.close()

            st.divider()

            st.subheader("🚨 Complaint Priority Analysis")

            priority_admin = (
                admin_data["priority"]
                .fillna("Low")
                .value_counts()
                .reindex(["High", "Medium", "Low"], fill_value=0)
                .rename_axis("Priority")
                .reset_index(name="Count")
            )

            admin_priority_fig = px.bar(
                priority_admin,
                x="Priority",
                y="Count",
                color="Priority",
                title="Admin Complaint Priority Overview",
                category_orders={"Priority": ["High", "Medium", "Low"]}
            )

            st.plotly_chart(
                admin_priority_fig,
                use_container_width=True,
                key="admin_priority_chart"
            )
        else:
            st.info("No complaints available in Admin Dashboard.")


def show_tracking():
    """Public complaint tracking and status timeline."""
    st.divider()
    st.header("🔎 Track Your Complaint")

    st.write(
        "Enter your Complaint ID below to check the latest status "
        "and complaint status history."
    )

    with st.form("public_tracking_form"):
        tracking_id = st.number_input(
            "Enter Complaint ID",
            min_value=1,
            step=1,
            value=1
        )
        track_button = st.form_submit_button("Track Complaint")

    if track_button:
        tracking_conn = connect_db()

        try:
            complaint_data = pd.read_sql_query(
                """
                SELECT *
                FROM complaints
                WHERE id = ?
                """,
                tracking_conn,
                params=(int(tracking_id),)
            )

            if complaint_data.empty:
                st.error("Complaint ID not found. Please check your ID.")
            else:
                complaint = complaint_data.iloc[0]

                st.success("Complaint Found!")
                st.subheader(
                    f"Complaint ID: {int(complaint['id'])}"
                )

                col1, col2 = st.columns(2)
                col1.metric(
                    "Current Status",
                    str(complaint["status"])
                )
                col2.metric(
                    "Priority",
                    str(complaint.get("priority", "Low"))
                )

                st.write("**Category:**", complaint["category"])
                st.write("**Location:**", complaint["location"])
                st.write("**Description:**", complaint["description"])
                st.write("**Submitted On:**", complaint["created_at"])

                st.divider()
                st.subheader("📜 Complaint Status Timeline")

                history_data = pd.read_sql_query(
                    """
                    SELECT old_status, new_status, changed_at
                    FROM complaint_status_history
                    WHERE complaint_id = ?
                    ORDER BY changed_at ASC, id ASC
                    """,
                    tracking_conn,
                    params=(int(tracking_id),)
                )

                if not history_data.empty:
                    for _, history in history_data.iterrows():
                        st.write(
                            f"**{history['old_status']} → "
                            f"{history['new_status']}**"
                        )
                        st.caption(
                            f"Updated on: {history['changed_at']}"
                        )
                else:
                    st.info(
                        "No status changes recorded yet. "
                        "Your complaint is registered."
                    )

        except Exception as error:
            st.error(
                f"Unable to retrieve complaint details: {error}"
            )
        finally:
            tracking_conn.close()


# ----------------------------------
# 16. SIDEBAR NAVIGATION
# ----------------------------------

st.sidebar.title("🏙️ SmartCivic AI")
st.sidebar.caption("Smart Public Complaint Management")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "📝 Submit Complaint",
        "🔎 Search Complaints",
        "📍 Track Complaint",
        "🔐 Admin Panel"
    ],
    key="main_navigation"
)

st.sidebar.divider()
st.sidebar.caption("Report public problems. Build a better city.")

if page == "📊 Dashboard":
    show_dashboard()
elif page == "📝 Submit Complaint":
    show_submit_complaint()
elif page == "🔎 Search Complaints":
    show_search_complaints()
elif page == "📍 Track Complaint":
    show_tracking()
elif page == "🔐 Admin Panel":
    show_admin()


# ----------------------------------
# 17. PROFESSIONAL UI STYLING
# ----------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #101827;
}

h1, h2, h3 {
    color: #60A5FA !important;
    font-weight: 700;
}

[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #334155;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

[data-testid="stMetricValue"] {
    color: #38BDF8 !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #1D4ED8;
    color: white;
    border: none;
}

[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

.stTextInput input,
.stTextArea textarea {
    border-radius: 8px;
}

hr {
    border-color: #334155;
}
</style>
""", unsafe_allow_html=True)
