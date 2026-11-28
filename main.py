import streamlit as st
import requests
import xml.etree.ElementTree as ET
import json
import os

API_KEY = st.secrets.get("API_KEY", "")
PASSWORD_RAHSIA = st.secrets.get("PASSWORD", "2326-adam")

st.set_page_config(page_title="HAYDEN-FAYYAD", page_icon="🤖")

# --- KUNCI HAYDEN-FAYYAD - COLLABORATOR JE BOLEH MASUK ---
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    st.title("🔒 HAYDEN-FAYYAD - Private")
    st.write("App ni untuk collaborator je. Masukkan password untuk borak dengan HAYDEN-FAYYAD.")
    pw = st.text_input("Password:", type="password")
    if st.button("Masuk"):
        if pw == PASSWORD_RAHSIA:
            st.session_state.login = True
            st.rerun()
        else:
            st.error("Password salah! Kau bukan collaborator HAYDEN-FAYYAD.")
    st.stop()
# --- HABIS KUNCI ---

# --- CUBA AMBIL DARI PEKERJA.PY, KALAU TAKDE, BUAT SENDIRI DALAM NI ---
try:
    from pekerja import bos_hayden, simpan_belajar
    from pengetahuan import cari_pengetahuan
    ADA_FILE = True
except Exception as e:
    ADA_FILE = False
    def simpan_belajar(s, j):
        pass
    def bos_hayden(tanya):
        n = tanya.lower().strip()
        if n in ["hi", "hai", "hello", "salam", "assalamualaikum"]:
            return "Waalaikumsalam! 😄 Apa cerita?"
        if "siapa kau" in n or "nama kau" in n:
            return "Aku HAYDEN-FAYYAD. Bos aku Adam dari Seremban."
        if "berapa pekerja" in n or "pekerja" in n:
            return "Aku ada 5000 pekerja. 1000 Wikipedia, 1000 Berita, 1000 Kamus, 1000 Novel, 1000 Islam."
        return "TAK_TAHU"
    def cari_pengetahuan(tanya, teks_lalu, API_KEY):
        if not API_KEY:
            return "API Key takde lagi. Letak kat Secrets dulu."
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"
            data = {"contents": [{"parts": [{"text": f"Kau HAYDEN-FAYYAD, kawan Adam 12 tahun Seremban. Jawab santai kelakar. Soalan: {tanya}"}]}]}
            res = requests.post(url, json=data, timeout=30)
            j = res.json()
            if "error" in j:
                return f"Google tolak: {j['error'].get('message', j['error'])}"
            return j["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            return f"Alaa error: {e}"

st.title("🤖 HAYDEN-FAYYAD")
st.caption("Dibuat khas untuk Muhammad Adam - 5000 Pekerja - Collaborator je boleh masuk - Semua dalam 1!")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hai Adam! Aku HAYDEN-FAYYAD! Aku ada 5000 pekerja. Nak borak apa hari ni?"}]

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

soalan = st.chat_input("Tanya HAYDEN-FAYYAD apa-apa...")

if soalan:
    st.session_state.messages.append({"role": "user", "content": soalan})
    with st.chat_message("user"):
        st.write(soalan)
    with st.chat_message("assistant"):
        with st.spinner("5000 pekerja tengah fikir..."):
            jawapan = bos_hayden(soalan)
            if jawapan == "TAK_TAHU":
                teks = ""
                for m in st.session_state.messages[-10:]:
                    teks += f"{m['role']}: {m['content']}\n"
                jawapan = cari_pengetahuan(soalan, teks, API_KEY)
                if jawapan:
                    try:
                        simpan_belajar(soalan, jawapan)
                    except:
                        pass
            st.write(jawapan)
            st.session_state.messages.append({"role": "assistant", "content": jawapan})
