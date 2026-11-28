import streamlit as st
import json
import os
import time
from datetime import datetime

st.set_page_config(page_title="Hayden AI", page_icon="🤖")
st.title("🤖 Hayden AI")

# --- PILIH MODE ---
mode = st.sidebar.radio("Kau nak masuk mana?", ["💬 Group Chat", "🤖 AI Biasa (Sorang)"])

# --- OTAK HAYDEN ---
def hayden_reply(soalan, nama):
    s = soalan.lower()
    if "hai" in s or "hello" in s or "hi" in s:
        return f"Hai {nama}! Aku Hayden."
    elif "siapa" in s:
        return "Aku Hayden, AI korang."
    elif "acap" in s:
        return "Acap tu member kau kan? Dia pun boleh masuk group chat ni."
    else:
        return f"Ok {nama}, aku faham kau tanya pasal '{soalan}'."

# ===============================
# 1. GROUP CHAT
# ===============================
if mode == "💬 Group Chat":
    st.subheader("💬 Group Chat - Kau + Acap + Hayden")

    if "nama" not in st.session_state:
        st.session_state.nama = ""
    if st.session_state.nama == "":
        nama = st.text_input("Tulis nama kau (Acap / Aku)")
        if st.button("Masuk Group"):
            if nama.strip() != "":
                st.session_state.nama = nama.strip()
                st.rerun()
        st.stop()

    st.write(f"Hai, **{st.session_state.nama}** 👋")

    FILE_CHAT = "chat.json"
    def load_chat():
        if not os.path.exists(FILE_CHAT):
            return []
        try:
            with open(FILE_CHAT, "r") as f:
                return json.load(f)
        except:
            return []
    def save_chat(c):
        with open(FILE_CHAT, "w") as f:
            json.dump(c, f)

    chat = load_chat()
    for m in chat:
        if m["nama"] == "Hayden":
            st.chat_message("assistant").write(f"**Hayden:** {m['text']}")
        else:
            label = "Kau" if m["nama"] == st.session_state.nama else m["nama"]
            st.chat_message("user").write(f"**{label}:** {m['text']}")

    soalan = st.chat_input("Tulis kat group...")
    if soalan:
        chat = load_chat()
        chat.append({"nama": st.session_state.nama, "text": soalan})
        chat.append({"nama": "Hayden", "text": hayden_reply(soalan, st.session_state.nama)})
        save_chat(chat)
        st.rerun()

    time.sleep(3)
    st.rerun()

# ===============================
# 2. AI BIASA
# ===============================
else:
    st.subheader("🤖 AI Biasa - Chat sorang dengan Hayden")

    if "chat_biasa" not in st.session_state:
        st.session_state.chat_biasa = []

    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]):
            st.write(m["text"])

    tanya = st.chat_input("Tanya Hayden apa-apa...")
    if tanya:
        st.session_state.chat_biasa.append({"role": "user", "text": tanya})
        jawapan = hayden_reply(tanya, "Kau")
        st.session_state.chat_biasa.append({"role": "assistant", "text": jawapan})
        st.rerun()
