import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# ---------------- Database ----------------
conn = sqlite3.connect("asset_management.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    type TEXT,
    purchase_date TEXT,
    assigned_to TEXT,
    status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS maintenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER,
    description TEXT,
    date TEXT
)
""")

conn.commit()

# ---------------- UI ----------------
st.set_page_config(page_title="IT Asset Management", layout="wide")
st.title("💻 IT Asset Lifecycle Management System")

menu = st.sidebar.selectbox("Menu", 
                            ["Add Asset", "View Assets", "Maintenance Log"])

# ---------------- Add Asset ----------------
if menu == "Add Asset":
    st.subheader("➕ Register New Asset")

    name = st.text_input("Asset Name")
    asset_type = st.selectbox("Asset Type", 
                              ["Computer", "Printer", "Router", "Server", "Software"])
    purchase_date = st.date_input("Purchase Date")
    assigned_to = st.text_input("Assigned To")
    status = st.selectbox("Status", ["Active", "Under Maintenance", "Retired"])

    if st.button("Add Asset"):
        if name and assigned_to:
            cursor.execute("""
                INSERT INTO assets (name, type, purchase_date, assigned_to, status)
                VALUES (?, ?, ?, ?, ?)
            """, (name, asset_type, purchase_date.strftime("%Y-%m-%d"),
                  assigned_to, status))
            conn.commit()
            st.success("✅ Asset Added Successfully!")
        else:
            st.error("⚠ Please fill all required fields")

# ---------------- View Assets ----------------
elif menu == "View Assets":
    st.subheader("📋 All Assets")

    df = pd.read_sql_query("SELECT * FROM assets", conn)

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        st.subheader("🔄 Update Asset Status")
        asset_ids = df["id"].tolist()

        selected_id = st.selectbox("Select Asset ID", asset_ids)
        new_status = st.selectbox("New Status",
                                  ["Active", "Under Maintenance", "Retired"])

        if st.button("Update Status"):
            cursor.execute("UPDATE assets SET status=? WHERE id=?",
                           (new_status, selected_id))
            conn.commit()
            st.success("Status Updated Successfully!")
    else:
        st.info("No assets available.")

# ---------------- Maintenance ----------------
elif menu == "Maintenance Log":
    st.subheader("🛠 Add Maintenance Record")

    df = pd.read_sql_query("SELECT * FROM assets", conn)

    if not df.empty:
        asset_ids = df["id"].tolist()
        selected_asset = st.selectbox("Select Asset ID", asset_ids)
        description = st.text_area("Maintenance Description")

        if st.button("Add Maintenance"):
            if description:
                cursor.execute("""
                    INSERT INTO maintenance (asset_id, description, date)
                    VALUES (?, ?, ?)
                """, (selected_asset, description,
                      datetime.now().strftime("%Y-%m-%d %H:%M")))
                conn.commit()
                st.success("Maintenance Record Added!")
            else:
                st.error("Please enter description")

        st.subheader("📑 Maintenance History")
        history = pd.read_sql_query(
            "SELECT * FROM maintenance WHERE asset_id=?",
            conn,
            params=(selected_asset,)
        )
        if not history.empty:
            st.dataframe(history, use_container_width=True)
        else:
            st.info("No maintenance records.")
    else:
        st.info("No assets available.")
