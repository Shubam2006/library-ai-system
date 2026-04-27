import streamlit as st
import sqlite3
import hashlib
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

from modules.chatbot import chatbot_ui

# ---------- CONFIG ----------
st.set_page_config(page_title="Smart Library", layout="wide")

# ---------- DB ----------
conn = sqlite3.connect("library.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users_auth (
    username TEXT PRIMARY KEY,
    password TEXT,
    role TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id TEXT PRIMARY KEY,
    title TEXT,
    author TEXT,
    category TEXT,
    quantity INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS issued (
    user TEXT,
    book TEXT,
    date TEXT
)
""")

# 🔥 NEW HISTORY TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    user TEXT,
    action TEXT,
    book TEXT,
    time TEXT
)
""")

conn.commit()

# ---------- SAMPLE DATA ----------
cursor.execute("SELECT COUNT(*) FROM books")
count = cursor.fetchone()[0]

if count == 0:
    cursor.execute("INSERT INTO books VALUES ('B1','Python Basics','John Doe','Programming',5)")
    cursor.execute("INSERT INTO books VALUES ('B2','Data Science','Jane Smith','AI',3)")
    conn.commit()

# ---------- HASH ----------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------- SIGNUP ----------
def signup():
    st.subheader("📝 Signup")

    u = st.text_input("Username", key="signup_user")
    p = st.text_input("Password", type="password", key="signup_pass")
    r = st.selectbox("Role", ["user","admin"], key="signup_role")

    if st.button("Create Account", key="signup_btn"):
        try:
            cursor.execute("INSERT INTO users_auth VALUES (?,?,?)",
                           (u, hash_password(p), r))
            conn.commit()
            st.success("Account Created!")
        except:
            st.error("User already exists")

# ---------- LOGIN ----------
def login():
    st.subheader("🔐 Login")

    u = st.text_input("Username", key="login_user")
    p = st.text_input("Password", type="password", key="login_pass")

    if st.button("Login", key="login_btn"):
        cursor.execute("SELECT * FROM users_auth WHERE username=? AND password=?",
                       (u, hash_password(p)))
        res = cursor.fetchone()

        if res:
            st.session_state["login"] = True
            st.session_state["user"] = u
            st.session_state["role"] = res[2]
        else:
            st.error("Invalid credentials")

# ---------- SESSION ----------
if "login" not in st.session_state:
    st.session_state["login"] = False

if not st.session_state["login"]:
    tab1, tab2 = st.tabs(["Login","Signup"])
    with tab1: login()
    with tab2: signup()
    st.stop()

# ---------- UI ----------
st.title("📚 Smart AI Library System")

# 🔥 MENU UPDATED
if st.session_state["role"] == "admin":
    menu = ["Dashboard","Add Book","View Books","Issue","Return","History","AI Chatbot"]
else:
    menu = ["Dashboard","View Books","Issue","Return","History","AI Chatbot"]

choice = st.sidebar.selectbox("Menu", menu)

# ---------- DASHBOARD ----------
if choice == "Dashboard":
    st.subheader("📊 Dashboard")

    books = pd.read_sql("SELECT * FROM books", conn)
    issued = pd.read_sql("SELECT * FROM issued", conn)

    col1, col2 = st.columns(2)
    col1.metric("Books", len(books))
    col2.metric("Issued", len(issued))

# ---------- ADD BOOK ----------
elif choice == "Add Book":
    st.subheader("➕ Add Book")

    id = st.text_input("Book ID")
    t = st.text_input("Title")
    a = st.text_input("Author")
    c = st.text_input("Category")
    q = st.number_input("Quantity", min_value=1)

    if st.button("Add Book"):
        cursor.execute("INSERT INTO books VALUES (?,?,?,?,?)",(id,t,a,c,q))
        conn.commit()

        # 🔥 HISTORY LOG
        cursor.execute("INSERT INTO history VALUES (?,?,?,?)",
                       (st.session_state["user"], "ADD", id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()

        st.success("Book Added")

# ---------- VIEW ----------
elif choice == "View Books":
    st.subheader("📖 Books")
    df = pd.read_sql("SELECT * FROM books", conn)
    st.dataframe(df)

# ---------- ISSUE ----------
elif choice == "Issue":
    st.subheader("📚 Issue Book")

    user = st.session_state["user"]
    book = st.text_input("Book ID")

    if st.button("Issue Book"):
        date = datetime.now().strftime("%Y-%m-%d")

        cursor.execute("INSERT INTO issued VALUES (?,?,?)",(user,book,date))

        # 🔥 HISTORY LOG
        cursor.execute("INSERT INTO history VALUES (?,?,?,?)",
                       (user, "ISSUE", book, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        st.success("Issued")

# ---------- RETURN WITH FINE ----------
elif choice == "Return":
    st.subheader("🔄 Return Book")

    user = st.session_state["user"]
    book = st.text_input("Book ID")

    if st.button("Return Book"):
        cursor.execute("SELECT date FROM issued WHERE user=? AND book=?", (user, book))
        result = cursor.fetchone()

        if result:
            issue_date = datetime.strptime(result[0], "%Y-%m-%d")
            days = (datetime.now() - issue_date).days

            fine = 0
            if days > 7:
                fine = (days - 7) * 5

            cursor.execute("DELETE FROM issued WHERE user=? AND book=?", (user, book))

            # 🔥 HISTORY LOG
            cursor.execute("INSERT INTO history VALUES (?,?,?,?)",
                           (user, "RETURN", book, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

            conn.commit()

            st.success("Book Returned!")

            if fine > 0:
                st.warning(f"Late Fine: ₹{fine}")
            else:
                st.info("No Fine 👍")

        else:
            st.error("Record not found")

# ---------- HISTORY ----------
elif choice == "History":
    st.subheader("📜 Activity History")

    df = pd.read_sql("SELECT * FROM history ORDER BY time DESC", conn)
    st.dataframe(df, use_container_width=True)

# ---------- CHATBOT ----------
elif choice == "AI Chatbot":
    chatbot_ui()

# ---------- LOGOUT ----------
if st.sidebar.button("Logout"):
    st.session_state["login"] = False