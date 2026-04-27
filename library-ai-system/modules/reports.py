import streamlit as st
import pandas as pd

def show_logs():
    st.subheader("📜 Activity Logs")

    try:
        df = pd.read_csv("logs/activity_log.csv")
        st.dataframe(df)
    except:
        st.warning("No logs found")