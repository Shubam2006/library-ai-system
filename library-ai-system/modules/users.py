import streamlit as st
import pandas as pd
from utils.file_handler import save_csv
from utils.logger import log_action

def register_user(users):
    st.subheader("👨‍🎓 Register User")

    uid = st.text_input("User ID")
    name = st.text_input("Name")

    if st.button("Register"):
        new = pd.DataFrame([[uid,name]], columns=users.columns)
        users = pd.concat([users,new], ignore_index=True)
        save_csv(users, "data/users.csv")
        log_action(uid,"REGISTER",name)
        st.success("User Added!")