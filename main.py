import streamlit as st
import json
import os
import time
from datetime import datetime

st.set_page_config(page_title="Hayden Group Chat", page_icon="💬")
st.title("💬 Hayden Group Chat")

# --- 1. NAMA SIAPA CHAT ---
if "nama" not in st.session_state:
    st.session_state.nama = ""

if st.session_state.nama == "":
    st.write("Siapa kau?")
    nama = st.text_input("Tulis nama kau (contoh: Acap / Aku)")
    if st.button("Masuk Chat"):
        if nama.strip() != "":
            st.session_state.nama = nama.strip()
            st.rerun()
    st.stop()

st.write(f"Hai, **{st.session_state.nama}** 👋 | Hayden ada dalam ni jugak")

# --- 2. TEMPAT SIMPAN CHAT KONGSI ---
FILE_CHAT = "chat.json"

def load_chat():
    if not os.path.exists(FILE_CHAT):
        return []
    try:
        with open(FILE_CHAT, "r") as f:
            return json.load(f)
    except:
        return []

def save_chat(chat):
    with open(FILE_CHAT, "w") as f:
        json.dump(chat, f)

# --- 3. OTAK HAYDEN (CONTOH) ---
def hayden_reply(soalan, nama):
    soalan = soalan.lower()
    if "hai" in soalan or "hello" in soalan or "hi" in soalan:
        return f"Hai {nama}! Aku Hayden. Acap dengan kau dua-dua boleh nampak chat ni."
    elif "siapa" in soalan:
        return "Aku Hayden, AI korang."
    else:
        return f"Ok {nama}, aku faham. Kau tanya pasal '{soalan}'. Nanti Acap pun boleh baca ni."

# --- 4. PAPAR CHAT ---
chat = load_chat()
for m in chat:
    if m["nama"] == "Hayden":
        st.chat_message("assistant").write(f"**Hayden:** {m['text']}")
    else:
        label = "Kau" if m["nama"] == st.session_state.nama else m["nama"]
        st.chat_message("user").write(f"**{label}:** {m['text']}")

# --- 5. HANTAR MESEJ ---
soalan = st.chat_input("Tulis kat Hayden...")

if soalan:
    chat = load_chat()
    chat.append({"nama": st.session_state.nama, "text": soalan, "masa": str(datetime.now())})
    jawapan = hayden_reply(soalan, st.session_state.nama)
    chat.append({"nama": "Hayden", "text": jawapan, "masa": str(datetime.now())})
    save_chat(chat)
    st.rerun()

# Auto refresh 3 saat supaya kalau Acap tulis, kau nampak
time.sleep(3)
st.rerun()
