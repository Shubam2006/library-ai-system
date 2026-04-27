import streamlit as st
import pandas as pd
from datetime import datetime
from utils.file_handler import save_csv
from utils.logger import log_action

FILE_PATH = "data/issued.csv"

# ---------- ISSUE BOOK ----------
def issue_book(issued):
    st.subheader("📚 Issue Book")

    uid = st.text_input("User ID")
    bid = st.text_input("Book ID")

    if st.button("Issue"):
        issue_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            issued = pd.read_csv(FILE_PATH)
        except:
            issued = pd.DataFrame(columns=["User ID","Book ID","Issue Time"])

        new = pd.DataFrame([[uid, bid, issue_time]],
                           columns=issued.columns)

        issued = pd.concat([issued, new], ignore_index=True)
        save_csv(issued, FILE_PATH)

        log_action(uid, "ISSUE", f"Book {bid} at {issue_time}")
        st.success(f"Book Issued at {issue_time}")

# ---------- RETURN BOOK ----------
def return_book(issued):
    st.subheader("🔄 Return Book")

    uid = st.text_input("User ID")
    bid = st.text_input("Book ID")

    if st.button("Return"):

        try:
            issued = pd.read_csv(FILE_PATH)
        except:
            st.error("No issued records found")
            return

        rec = issued[(issued["User ID"] == uid) & (issued["Book ID"] == bid)]

        if not rec.empty:
            issue_time = datetime.strptime(rec.iloc[0]["Issue Time"], "%Y-%m-%d %H:%M:%S")
            return_time = datetime.now()

            days = (return_time - issue_time).days

            # 🔥 Fine Logic
            fine = 0
            if days > 7:
                fine = (days - 7) * 5   # ₹5 per day

            issued.drop(rec.index, inplace=True)
            save_csv(issued, FILE_PATH)

            log_action(uid, "RETURN", f"Book {bid}, Fine ₹{fine}")

            st.success(f"Returned at {return_time.strftime('%Y-%m-%d %H:%M:%S')}")
            st.info(f"Days Used: {days}")

            if fine > 0:
                st.error(f"Fine: ₹{fine}")
            else:
                st.success("No Fine 🎉")

        else:
            st.error("Record not found")