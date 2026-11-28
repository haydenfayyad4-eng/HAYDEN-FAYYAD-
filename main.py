import streamlit as st
from pekerja import bos_hayden, simpan_belajar
from pengetahuan import cari_pengetahuan

# API Key ambik dari Secrets, JANGAN tulis kat sini
API_KEY = st.secrets.get("API_KEY", "")

st.set_page_config(page_title="HAYDEN-FAYYAD", page_icon="🤖")
st.title("🤖 HAYDEN-FAYYAD")
st.caption("Dibuat khas untuk Muhammad Adam - 5000 Pekerja - Borak, Belajar, Wikipedia, Berita, Kamus, Novel & Islam - Semua dalam 1!")

if st.button("🗑️ Padam Semua Borak"):
    st.session_state.messages = []
    st.rerun()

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
                    simpan_belajar(soalan, jawapan)
            st.write(jawapan)
            st.session_state.messages.append({"role": "assistant", "content": jawapan})
