import streamlit as st
import pandas as pd
import os
from utils.logger import log_action

FILE_PATH = "data/books.csv"

# ---------- DEFAULT BOOKS ----------
def load_default_books():
    if not os.path.exists(FILE_PATH) or os.stat(FILE_PATH).st_size == 0:
        books_data = [
            ('B1','Python Basics','John Doe','Programming',5),
            ('B2','Data Science','Jane Smith','AI',3),
            ('B3','Machine Learning','Andrew Ng','AI',4),
            ('B4','Deep Learning','Ian Goodfellow','AI',2),
            ('B5','C Programming','Dennis Ritchie','Programming',6),
            ('B6','Java Basics','James Gosling','Programming',5),
            ('B7','Operating System','Galvin','CS',3),
            ('B8','DBMS','Korth','CS',4),
            ('B9','Computer Networks','Tanenbaum','CS',2),
            ('B10','Algorithms','CLRS','CS',3)
        ]

        df = pd.DataFrame(books_data, columns=[
            "Book ID","Title","Author","Category","Quantity"
        ])

        df.to_csv(FILE_PATH, index=False)

# ---------- ADD BOOK ----------
def add_book(books=None):
    st.subheader("➕ Add Book")

    load_default_books()  # 🔥 ensure default books

    bid = st.text_input("Book ID")
    title = st.text_input("Title")
    author = st.text_input("Author")
    cat = st.text_input("Category")
    qty = st.number_input("Quantity", min_value=1)

    if st.button("Add"):
        df = pd.read_csv(FILE_PATH)

        # check duplicate ID
        if bid in df["Book ID"].values:
            st.error("Book ID already exists!")
        else:
            new = pd.DataFrame([[bid,title,author,cat,qty]],
                               columns=df.columns)

            df = pd.concat([df,new], ignore_index=True)
            df.to_csv(FILE_PATH, index=False)

            log_action("admin","ADD_BOOK",title)
            st.success("Book Added!")

# ---------- VIEW BOOKS ----------
def view_books(books=None):
    st.subheader("📖 Books")

    load_default_books()  # 🔥 ensure default books

    try:
        df = pd.read_csv(FILE_PATH)
        st.dataframe(df, use_container_width=True)
    except:
        st.warning("No books data found")