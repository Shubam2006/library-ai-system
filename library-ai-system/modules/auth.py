import streamlit as st
from utils.logger import log_action

def login():
    st.sidebar.title("🔐 Login")

    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("Login"):
        if username == "admin" and password == "1234":
            st.session_state["logged_in"] = True
            st.session_state["user"] = username
            log_action(username, "LOGIN", "User logged in")
        else:
            st.error("Invalid credentials")