import streamlit as st
import os
from openai import OpenAI
from dotenv import load_dotenv

# ---------- LOAD ENV ----------
load_dotenv()

# ---------- GET API KEY ----------
api_key = os.getenv("OPENAI_API_KEY")

# ---------- API CHECK ----------
if not api_key:
    st.error("⚠️ API key not found. Check your .env file")

# ---------- CREATE CLIENT ----------
client = OpenAI(api_key=api_key)

# ---------- CHAT UI ----------
def chatbot_ui():
    st.subheader("🤖 AI Library Assistant")

    # ---------- INIT CHAT ----------
    if "chat" not in st.session_state:
        st.session_state.chat = [
            {"role": "system", "content": "You are a helpful library assistant. Suggest books and help users."}
        ]

    # ---------- INPUT ----------
    user_input = st.text_input("Ask anything...", key="chat_input")

    if user_input:
        st.session_state.chat.append({"role": "user", "content": user_input})

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=st.session_state.chat
            )

            reply = response.choices[0].message.content

        except Exception as e:
            st.error(f"❌ API Error: {e}")
            reply = "⚠️ AI not working. Check API key / internet."

        st.session_state.chat.append({"role": "assistant", "content": reply})

    # ---------- DISPLAY ----------
    for msg in st.session_state.chat:
        if msg["role"] == "user":
            st.markdown(f"🧑‍💻 **You:** {msg['content']}")
        elif msg["role"] == "assistant":
            st.markdown(f"🤖 **AI:** {msg['content']}")