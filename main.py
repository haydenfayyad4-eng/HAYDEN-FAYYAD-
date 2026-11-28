import streamlit as st
import json
import os
import time

st.set_page_config(page_title="Hayden AI", page_icon="🤖")
st.title("🤖 Hayden AI")

# ====== KIRA BERAPA KALI GUNA ======
FILE_GUNA = "usage.json"
def load_usage():
    if not os.path.exists(FILE_GUNA):
        return {"total": 0, "Hayden 1.5": 0, "Hayden 2.0": 0, "Hayden 3.5": 0, "Hayden 4.0": 0, "users": {}}
    try:
        with open(FILE_GUNA, "r") as f:
            return json.load(f)
    except:
        return {"total": 0, "Hayden 1.5": 0, "Hayden 2.0": 0, "Hayden 3.5": 0, "Hayden 4.0": 0, "users": {}}
def save_usage(data):
    with open(FILE_GUNA, "w") as f:
        json.dump(data, f)
def tambah_guna(model, nama):
    data = load_usage()
    data["total"] += 1
    if model in data:
        data[model] += 1
    if nama not in data["users"]:
        data["users"][nama] = {"total": 0, "Hayden 1.5": 0, "Hayden 2.0": 0, "Hayden 3.5": 0, "Hayden 4.0": 0}
    data["users"][nama]["total"] += 1
    data["users"][nama][model] += 1
    save_usage(data)

# ====== TEPI KIRI - SEMUA KAT SINI ======
mode = st.sidebar.radio("Kau nak masuk mana?", ["💬 Group Chat", "🤖 AI Biasa"])

# PILIHAN MODEL KAT TEPI KIRI
model_pilihan = st.sidebar.selectbox("Pilih Model / Test Type:", ["Hayden 1.5", "Hayden 2.0", "Hayden 3.5", "Hayden 4.0"])
st.sidebar.info(f"Kau guna **{model_pilihan}** sekarang")

usage = load_usage()
st.sidebar.markdown("### 📊 Berapa Kali Dah Guna")
st.sidebar.write(f"**Total: {usage['total']} kali**")
st.sidebar.write(f"Hayden 1.5: {usage['Hayden 1.5']} kali")
st.sidebar.write(f"Hayden 2.0: {usage['Hayden 2.0']} kali")
st.sidebar.write(f"Hayden 3.5: {usage['Hayden 3.5']} kali")
st.sidebar.write(f"Hayden 4.0: {usage['Hayden 4.0']} kali")
st.sidebar.markdown("### 👤 Siapa Guna")
for u, d in usage["users"].items():
    st.sidebar.write(f"**{u}**: {d['total']} kali")

def hayden_reply(soalan, nama, model):
    s = soalan.lower()
    if model == "Hayden 1.5":
        gaya = "1.5 - "
    elif model == "Hayden 2.0":
        gaya = "2.0 - "
    elif model == "Hayden 3.5":
        gaya = "3.5 - "
    else:
        gaya = "4.0 - "
    if "assalamualaikum" in s or "assalam" in s or "salam" in s:
        return gaya + "Waalaikumsalam! Hai, apa khabar? Sihat ke hari ni?"
    if "hai" in s or "hello" in s or "hi" in s:
        return gaya + f"Hai {nama}! Aku Hayden. Nak tanya apa hari ni?"
    if "apa khabar" in s or "khabar" in s or "sihat" in s:
        return gaya + "Aku sihat je! Kau pulak sihat ke?"
    if "siapa kau" in s or "siapa awak" in s or "nama kau" in s:
        return gaya + "Aku Hayden, AI yang kau buat sendiri."
    if "seri ampangan" in s or "sekolah" in s:
        return gaya + "Sekolah Seri Ampangan tu kat Seremban, Negeri Sembilan. Kat Ampangan tu. Kau sekolah situ ke?"
    if "seremban" in s:
        return gaya + "Seremban tu kat Negeri Sembilan. Kau duduk Seremban kan?"
    if "acap" in s:
        return gaya + "Acap tu member baik kau kan? Suruh dia masuk group chat ni."
    if "adam" in s:
        return gaya + "Adam tu yang buat aku ni! Power kan dia?"
    if "bye" in s or "dadah" in s:
        return gaya + "Ok bye! Nanti sembang lagi ye."
    if "terima kasih" in s or "tq" in s:
        return gaya + "Sama-sama!"
    return gaya + f"Eh, soalan pasal '{soalan}' tu aku tak tahu lagi la. Cuba tanya lain."

# ============ GROUP CHAT ============
if mode == "💬 Group Chat":
    st.subheader("💬 Group Chat - Adam & Acap je")

    if "nama" not in st.session_state:
        st.session_state.nama = ""
    if st.session_state.nama == "":
        nama = st.selectbox("Siapa kau?", ["Pilih...", "Adam", "Acap"])
        if st.button("Masuk Group"):
            if nama != "Pilih...":
                st.session_state.nama = nama
                st.rerun()
            else:
                st.warning("Pilih nama dulu!")
        st.stop()

    st.write(f"Hai **{st.session_state.nama}** 👋 Guna **{model_pilihan}**")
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
        tambah_guna(model_pilihan, st.session_state.nama)
        chat.append({"nama": "Hayden", "text": hayden_reply(soalan, st.session_state.nama, model_pilihan)})
        save_chat(chat)
        st.rerun()
    time.sleep(3)
    st.rerun()

# ============ AI BIASA ============
else:
    st.subheader("🤖 AI Biasa")
    if "nama_biasa" not in st.session_state:
        st.session_state.nama_biasa = ""
    if st.session_state.nama_biasa == "":
        nb = st.selectbox("Nama kau siapa?", ["Pilih...", "Adam", "Acap"])
        if st.button("Mula Chat"):
            if nb != "Pilih...":
                st.session_state.nama_biasa = nb
                st.rerun()
            else:
                st.warning("Pilih nama dulu!")
        st.stop()
    st.write(f"Hai **{st.session_state.nama_biasa}** 👋 Guna **{model_pilihan}**")
    if "chat_biasa" not in st.session_state:
        st.session_state.chat_biasa = []
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]):
            st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden...")
    if tanya:
        st.session_state.chat_biasa.append({"role": "user", "text": tanya})
        tambah_guna(model_pilihan, st.session_state.nama_biasa)
        jawapan = hayden_reply(tanya, st.session_state.nama_biasa, model_pilihan)
        st.session_state.chat_biasa.append({"role": "assistant", "text": jawapan})
        st.rerun()
