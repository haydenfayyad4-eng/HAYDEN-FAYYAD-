import streamlit as st
import json
import os
import time
import re
import urllib.request
from datetime import date
st.set_page_config(page_title="Hayden AI")
st.title("Hayden AI")
def load_pekerja():
    try:
        import pekerja as m
        if hasattr(m, "DATA_PEKERJA"):
            return m.DATA_PEKERJA
        if hasattr(m, "PEKERJA"):
            return m.PEKERJA
        if hasattr(m, "data"):
            return m.data
    except:
        pass
    return {"jumlah_pekerja": 1000000, "department": []}
DATA = load_pekerja()
if "mood_hayden" not in st.session_state:
    st.session_state.mood_hayden = "gembira"
if "mood_score" not in st.session_state:
    st.session_state.mood_score = 80
st.caption("Hayden rasa: " + st.session_state.mood_hayden)
GEMINI_KEY = ""
ADA_API = False
API_ERROR = ""
GROUP_KOD = "hayden123"
try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "")
    if len(GEMINI_KEY) > 20:
        ADA_API = True
    else:
        API_ERROR = "Key kosong"
    if "GROUP_KOD" in st.secrets:
        GROUP_KOD = st.secrets["GROUP_KOD"]
except:
    API_ERROR = "Secrets tak jumpa"
MODELS = ["Hayden 1.5", "Hayden 2.0", "Hayden 2.5", "Hayden 3.0", "Hayden 3.1", "Hayden 3.5", "Hayden 4.0"]
model = st.sidebar.selectbox("Model:", MODELS)
if ADA_API:
    st.sidebar.success("Gemini Connected!")
else:
    st.sidebar.error("GEMINI TAK CONNECT!")
    st.sidebar.caption(API_ERROR)
if st.sidebar.button("Test Gemini"):
    if not ADA_API:
        st.sidebar.error("Key takde")
    else:
        try:
            u1 = "https://generativelanguage.googleapis.com"
            u2 = "/v1beta/models/gemini-1.5-flash"
            u3 = ":generateContent?key=" + GEMINI_KEY
            url = u1 + u2 + u3
            body = {"contents": [{"parts": [{"text": "Hai"}]}]}
            req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as res:
                st.sidebar.success("GEMINI CONNECT!")
        except Exception as e:
            st.sidebar.error("Key salah: " + str(e))
st.sidebar.info("Kau guna " + model)
st.sidebar.write("Mood: " + st.session_state.mood_hayden)
st.sidebar.progress(st.session_state.mood_score / 100)
if st.sidebar.button("Pujuk Hayden"):
    st.session_state.mood_hayden = "gembira"
    st.session_state.mood_score = 95
    st.rerun()
if "group_ok" not in st.session_state:
    st.session_state.group_ok = False
if not st.session_state.group_ok:
    kod = st.sidebar.text_input("Kod:", type="password")
    if kod == GROUP_KOD:
        st.session_state.group_ok = True
        st.rerun()
    mode = "AI Biasa"
else:
    if st.sidebar.button("Tutup Group Chat"):
        st.session_state.group_ok = False
        st.rerun()
    mode = st.sidebar.radio("Masuk mana?", ["Group Chat", "AI Biasa"])
LIMIT = 5000
HARI = str(date.today())
def load_usage():
    kosong = {"date": HARI, "total": 0, "users": {}}
    if not os.path.exists("usage.json"):
        return kosong
    try:
        with open("usage.json", "r") as f:
            d = json.load(f)
        if d.get("date") != HARI:
            return kosong
        return d
    except:
        return kosong
def save_usage(d):
    with open("usage.json", "w") as f:
        json.dump(d, f)
def boleh_guna(nama):
    d = load_usage()
    g = d["users"].get(nama, {}).get("total", 0)
    return g < LIMIT, LIMIT - g
def tambah_guna(model, nama):
    d = load_usage()
    d["total"] = d.get("total", 0) + 1
    if nama not in d["users"]:
        d["users"][nama] = {"total": 0}
    d["users"][nama]["total"] += 1
    save_usage(d)
usage = load_usage()
st.sidebar.write("Total: " + str(usage["total"]))
for dept in DATA.get("department", []):
    st.sidebar.write(dept["nama"] + ": " + str(dept["pekerja"]))
def betulkan(s0):
    s = s0.lower()
    s = s.replace("we ", "weh ")
    s = s.replace("wehh", "weh")
    s = s.replace("blh", "boleh")
    s = s.replace("bleh", "boleh")
    s = s.replace("nk", "nak")
    s = s.replace("takde", "tak ada")
    s = s.replace("ko", "kau")
    s = s.replace("aq", "aku")
    s = s.replace("ape", "apa")
    s = s.replace("cmne", "macam mana")
    s = s.replace("mcm", "macam")
    s = s.replace("sbb", "sebab")
    s = s.replace("tpi", "tapi")
    s = s.replace("dh", "dah")
    s = s.replace("jgn", "jangan")
    s = s.replace("bkn", "bukan")
    s = s.replace("sape", "siapa")
    s = s.replace("sapa", "siapa")
    s = s.replace("tau ", "tahu ")
    s = s.replace("bos ", "boss ")
    return s
def kesan_emosi(q):
    s = betulkan(q)
    if "bodoh" in s or "benci kau" in s or "aku marah" in s:
        return "marah_user"
    if "sedih" in s or "nangis" in s or "murung" in s or "stress" in s:
        return "sedih_user"
    if "kecewa" in s or "give up" in s or "putus asa" in s:
        return "kecewa_user"
    if "happy" in s or "gembira" in s or "seronok" in s or "syukur" in s:
        return "gembira_user"
    if "takut" in s or "seram" in s or "risau" in s:
        return "takut_user"
    if "sayang" in s or "rindu" in s or "cinta" in s or "love you" in s:
        return "sayang_user"
    if "maaf" in s or "sorry" in s or "ampun" in s:
        return "maaf_user"
    if "bosan" in s or "boring" in s:
        return "bosan_user"
    if "penat" in s or "letih" in s or "mengantuk" in s:
        return "letih_user"
    return None
def ubah_mood(e):
    if e == "marah_user":
        st.session_state.mood_hayden = "merajuk"
        st.session_state.mood_score = 30
    if e == "sedih_user":
        st.session_state.mood_hayden = "sedih"
    if e == "kecewa_user":
        st.session_state.mood_hayden = "kecewa"
    if e == "gembira_user":
        st.session_state.mood_hayden = "teruja"
        st.session_state.mood_score = 100
    if e == "sayang_user":
        st.session_state.mood_hayden = "sayang"
        st.session_state.mood_score = 100
    if e == "maaf_user":
        st.session_state.mood_hayden = "gembira"
        st.session_state.mood_score = 100
    if e == "takut_user":
        st.session_state.mood_hayden = "takut"
    if e == "bosan_user":
        st.session_state.mood_hayden = "bosan"
    if e == "letih_user":
        st.session_state.mood_hayden = "letih"
def gemini_model_untuk(pilihan):
    if pilihan == "Hayden 1.5":
        return "gemini-1.5-flash"
    if pilihan == "Hayden 2.0":
       
