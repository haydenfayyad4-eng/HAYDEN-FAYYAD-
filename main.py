import streamlit as st
import urllib.request
import urllib.parse
import json
import base64
import random
import re

st.set_page_config(page_title="Hayden", page_icon="🤖")
st.title("Hayden 🤖")

# --- SECRETS ---
try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "").strip()
    GROQ_KEY = st.secrets.get("GROQ_API_KEY", "").strip()
except:
    GEMINI_KEY = ""
    GROQ_KEY = ""

ADA_API = len(GEMINI_KEY) > 10

# --- SESSION ---
if "chat" not in st.session_state:
    st.session_state.chat = []
if "gambar_backup" not in st.session_state:
    st.session_state.gambar_backup = {}

# --- PELUKIS 1 : NANO BANANA PRO (LAJU) ---
def buat_gambar_nano(prompt_gambar):
    if not ADA_API:
        return None
    try:
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key=" + GEMINI_KEY
        teks = "Lukis cantik, real, HD, tanpa watermark: " + prompt_gambar
        body = {}
        body["contents"] = []
        body["contents"].append({"parts": [{"text": teks}]})
        data_body = json.dumps(body).encode("utf-8")
        headers = {}
        headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data_body, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            for part in parts:
                if "inlineData" in part:
                    img_bytes = base64.b64decode(part["inlineData"]["data"])
                    nama_fail = "nano_" + str(random.randint(1, 999999)) + ".png"
                    with open(nama_fail, "wb") as f:
                        f.write(img_bytes)
                    return nama_fail
    except:
        return None
    return None

# --- PELUKIS 2 : FLUX FREE (CANTIK, TAK PAYAH KEY) ---
def buat_gambar_gpt_high(prompt_gambar):
    try:
        teks = urllib.parse.quote("Beautiful, high quality, realistic, HD, no watermark: " + prompt_gambar)
        url = "https://image.pollinations.ai/prompt/" + teks + "?width=1024&height=1024&model=flux&nologo=true"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as res:
            img_bytes = res.read()
            nama_fail = "flux_" + str(random.randint(1, 999999)) + ".png"
            with open(nama_fail, "wb") as f:
                f.write(img_bytes)
            return nama_fail
    except:
        return None
    return None

def buat_gambar_gemini(prompt_gambar):
    fail = buat_gambar_nano(prompt_gambar)
    if fail:
        return fail
    fail2 = buat_gambar_gpt_high(prompt_gambar)
    if fail2:
        return fail2
    return None

# --- TUNJUK GAMBAR ---
def tunjuk_gambar(prompt_gambar, key_unik):
    if key_unik in st.session_state.gambar_backup:
        st.image(st.session_state.gambar_backup[key_unik], caption="Hayden lukis")
    else:
        st.write("Pilih pelukis:")
        c1, c2 = st.columns(2)
        if c1.button("Laju - Nano", key="nano_" + key_unik):
            with st.spinner("Nano tengah lukis... 5-8 saat..."):
                fail = buat_gambar_nano(prompt_gambar)
                if fail:
                    st.session_state.gambar_backup[key_unik] = fail
                    st.rerun()
                else:
                    st.error("Nano busy, try Flux.")
        if c2.button("Cantik - Flux Free", key="gpt_" + key_unik):
            with st.spinner("Flux tengah lukis... 10-20 saat..."):
                fail = buat_gambar_gpt_high(prompt_gambar)
                if fail:
                    st.session_state.gambar_backup[key_unik] = fail
                    st.rerun()
                else:
                    st.error("Flux busy. Tekan Nano je.")

# --- CHAT GROQ ---
def tanya_groq(pesan):
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        body = {}
        body["model"] = "llama-3.1-8b-instant"
        body["messages"] = [{"role": "user", "content": pesan}]
        body["temperature"] = 0.7
        data_body = json.dumps(body).encode("utf-8")
        headers = {}
        headers["Content-Type"] = "application/json"
        headers["Authorization"] = "Bearer " + GROQ_KEY
        req = urllib.request.Request(url, data=data_body, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except:
        return "Sorry, Hayden busy sikit. Try lagi."

# --- PAPAR CHAT LAMA ---
for i, mesej in enumerate(st.session_state.chat):
    with st.chat_message(mesej["role"]):
        st.write(mesej["content"])
        if mesej.get("gambar_prompt"):
            tunjuk_gambar(mesej["gambar_prompt"], "lama_" + str(i))

# --- INPUT BARU ---
pesan_user = st.chat_input("Cakap dengan Hayden... taip 'lukis kucing' untuk lukis")
if pesan_user:
    st.session_state.chat.append({"role": "user", "content": pesan_user})
    with st.chat_message("user"):
        st.write(pesan_user)

    teks_bawah = pesan_user.lower()
    nak_lukis = "lukis" in teks_bawah or "gambar" in teks_bawah or "draw" in teks_bawah

    if nak_lukis:
        prompt_bersih = pesan_user
        prompt_bersih = prompt_bersih.replace("lukis", "").replace("Lukis", "").strip()
        if len(prompt_bersih) < 2:
            prompt_bersih = "kucing comel"
        key_baru = "baru_" + str(len(st.session_state.chat)) + "_" + str(random.randint(1, 999999))
        st.session_state.chat.append({"role": "assistant", "content": "Ok, Hayden lukiskan: " + prompt_bersih, "gambar_prompt": prompt_bersih})
        with st.chat_message("assistant"):
            st.write("Ok, Hayden lukiskan: " + prompt_bersih)
            tunjuk_gambar(prompt_bersih, key_baru)
    else:
        jawapan = tanya_groq(pesan_user)
        st.session_state.chat.append({"role": "assistant", "content": jawapan})
        with st.chat_message("assistant"):
            st.write(jawapan)
