import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime

def show_dashboard(books, users, issued):
    st.subheader("📊 Analytics Dashboard")

    # ---------- SAFE COPY ----------
    issued_copy = issued.copy()

    total_fine = 0

    # ---------- CALCULATE FINE ----------
    if not issued_copy.empty and "Issue Time" in issued_copy.columns:
        issued_copy["Issue Time"] = pd.to_datetime(issued_copy["Issue Time"], errors='coerce')
        issued_copy["Days Used"] = (datetime.now() - issued_copy["Issue Time"]).dt.days

        issued_copy["Fine"] = issued_copy["Days Used"].apply(
            lambda x: (x - 7) * 5 if x > 7 else 0
        )

        total_fine = issued_copy["Fine"].sum()

    # ---------- METRIC CARDS ----------
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📚 Total Books", len(books))

    with col2:
        st.metric("👨‍🎓 Total Users", len(users))

    with col3:
        st.metric("📦 Issued Books", len(issued))

    with col4:
        st.metric("💰 Total Fine", f"₹{int(total_fine)}")

    st.divider()

    # ---------- CATEGORY GRAPH ----------
    if not books.empty:
        st.subheader("📚 Books by Category")

        cat_count = books["Category"].value_counts()

        fig, ax = plt.subplots()
        ax.bar(cat_count.index, cat_count.values)
        plt.xticks(rotation=45)

        st.pyplot(fig)

    # ---------- TOP USERS ----------
    if not issued.empty:
        st.subheader("🔥 Most Active Users")

        top_users = issued["User ID"].value_counts().head(5)

        fig2, ax2 = plt.subplots()
        ax2.bar(top_users.index, top_users.values)

        st.pyplot(fig2)

    # ---------- RECENT ACTIVITY ----------
    st.subheader("🕒 Recent Activity")

    if not issued_copy.empty:
        st.dataframe(issued_copy.tail(5), use_container_width=True)
    else:
        st.info("No recent activity")