import sqlite3
from datetime import date
import streamlit as st

DB = "travel_requests.db"

def connect():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee TEXT NOT NULL,
                destination TEXT NOT NULL,
                departure TEXT NOT NULL,
                return_date TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                manager_comment TEXT DEFAULT ''
            )
        """)

init_db()
st.set_page_config(page_title="Staff Travel Request Portal", page_icon="✈️", layout="centered")
st.title("✈️ Airline Staff Travel Request Portal")
st.caption("Learning project / fictional simulation — not an airline's real system.")

role = st.sidebar.selectbox("Choose demo role", ["Employee", "Manager"])
if role == "Employee":
    employee = st.sidebar.text_input("Employee name", "Harshith")
    st.header("Submit a travel request")
    with st.form("request_form"):
        destination = st.text_input("Destination")
        departure = st.date_input("Departure date", min_value=date.today())
        return_date = st.date_input("Return date", min_value=date.today())
        reason = st.text_area("Reason for travel")
        submitted = st.form_submit_button("Submit request")
    if submitted:
        if not destination.strip() or not reason.strip():
            st.error("Please complete destination and reason.")
        elif return_date < departure:
            st.error("Return date must be the same as or later than departure date.")
        else:
            with connect() as con:
                cur = con.execute(
                    "INSERT INTO requests(employee,destination,departure,return_date,reason) VALUES(?,?,?,?,?)",
                    (employee.strip() or "Harshith", destination.strip(), str(departure), str(return_date), reason.strip())
                )
                request_id = cur.lastrowid
            st.success(f"Request submitted. Your request ID is {request_id}.")
    st.subheader("My requests")
    with connect() as con:
        rows = con.execute(
            "SELECT id,destination,departure,return_date,status,manager_comment FROM requests WHERE employee=? ORDER BY id DESC",
            (employee.strip() or "Harshith",)
        ).fetchall()
    if rows:
        st.dataframe([{"Request ID":r[0],"Destination":r[1],"Departure":r[2],"Return":r[3],"Status":r[4],"Manager comment":r[5]} for r in rows], use_container_width=True)
    else:
        st.info("No requests yet.")
else:
    st.header("Manager review")
    with connect() as con:
        rows = con.execute("SELECT id,employee,destination,departure,return_date,reason,status,manager_comment FROM requests ORDER BY id DESC").fetchall()
    if not rows:
        st.info("No requests have been submitted.")
    for r in rows:
        with st.expander(f"Request #{r[0]} — {r[1]} — {r[2]} ({r[6]})"):
            st.write(f"**Travel dates:** {r[3]} to {r[4]}")
            st.write(f"**Reason:** {r[5]}")
            comment = st.text_area("Manager comment", value=r[7] or "", key=f"comment_{r[0]}")
            c1, c2 = st.columns(2)
            if c1.button("Approve", key=f"approve_{r[0]}"):
                with connect() as con:
                    con.execute("UPDATE requests SET status='Approved', manager_comment=? WHERE id=?", (comment, r[0]))
                st.success("Approved. Refresh the page to see the updated status.")
            if c2.button("Reject", key=f"reject_{r[0]}"):
                with connect() as con:
                    con.execute("UPDATE requests SET status='Rejected', manager_comment=? WHERE id=?", (comment, r[0]))
                st.warning("Rejected. Refresh the page to see the updated status.")
