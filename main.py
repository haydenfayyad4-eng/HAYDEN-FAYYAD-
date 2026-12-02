# ===== HAYDEN AI - FULL CODING - OTAK SENDIRI + SELF-HEAL + SELF-UPDATE =====
# Code = badan, belajar.json = otak. Jangan delete belajar.json.
# Flow: Cari Otak Dulu -> Gemini -> Groq -> Cloudflare -> Simpan Balik

import streamlit as st
import json, os, difflib, re, time, random, string
import urllib.request

st.set_page_config(page_title="Hayden AI", page_icon="🤖")
st.title("🤖 Hayden AI - Ada Otak Sendiri")

# ===== 1. SETTING API KEY - ISI KAT STREAMLIT SECRETS =====
# Kat Streamlit Secrets letak:
# GEMINI_API_KEY = "AIza..."
# GROQ_API_KEY = "gsk_..."
# CLOUDFLARE_API_TOKEN = "..."
GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "")
GROQ_KEY = st.secrets.get("GROQ_API_KEY", "")
CF_TOKEN = st.secrets.get("CLOUDFLARE_API_TOKEN", "")
CF_ACCOUNT = st.secrets.get("CLOUDFLARE_ACCOUNT_ID", "")

FAIL_OTAK = "belajar.json"
FAIL_KOD = "kod.json"

# ===== 2. OTAK HAYDEN - SELF HEAL =====
def load_otak():
    # Kalau file tak ada, dia buat baru sendiri - ni la betulkan diri sendiri
    if not os.path.exists(FAIL_OTAK):
        save_otak([])
        return []
    try:
        with open(FAIL_OTAK, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            # Kalau file rosak, dia reset sendiri
            save_otak([])
            return []
    except:
        # File corrupt, backup file rosak tu, buat baru
        try:
            os.rename(FAIL_OTAK, FAIL_OTAK + ".rosak-" + str(int(time.time())))
        except:
            pass
        save_otak([])
        return []

def save_otak(data):
    try:
        # Backup dulu sebelum simpan - kalau simpan gagal, otak lama still ada
        if os.path.exists(FAIL_OTAK):
            with open(FAIL_OTAK + ".backup", "w", encoding="utf-8") as bf:
                json.dump(data, bf, ensure_ascii=False)
        with open(FAIL_OTAK, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Gagal simpan otak:", e)

def bersih_teks(teks):
    teks = teks.lower().strip()
    teks = re.sub(r'[^a-z0-9\s]', '', teks)
    teks = re.sub(r'\s+', ' ', teks)
    return teks

def cari_dalam_otak(soalan_user):
    otak = load_otak()
    if not otak:
        return None
    soalan_bersih = bersih_teks(soalan_user)
    senarai = [bersih_teks(x.get("soalan","")) for x in otak]
    padanan = difflib.get_close_matches(soalan_bersih, senarai, n=1, cutoff=0.70)
    if not padanan:
        return None
    for item in otak:
        if bersih_teks(item.get("soalan","")) == padanan[0]:
            return item.get("jawapan","")
    return None

# ===== 3. SELF UPDATE + SELF CLEAN - UPLOAD DATA SENDIRI =====
def simpan_ke_otak(soalan_user, jawapan_ai):
    if len(soalan_user.strip()) < 5 or len(jawapan_ai.strip()) < 10:
        return False
    # Jangan simpan benda kotor
    s = soalan_user.lower()
    if any(k in s for k in ["bodoh","babi","anjing","pukimak","asdf","test123"]) and len(s) < 20:
        return False
    if "pening" in jawapan_ai.lower() and len(jawapan_ai) < 50:
        return False

    otak = load_otak()
    # Kalau soalan dah ada, UPDATE jawapan lama dengan yang baru - ni la update diri sendiri
    for item in otak:
        if bersih_teks(item.get("soalan","")) == bersih_teks(soalan_user):
            # Kalau jawapan baru lagi panjang / lagi bagus, ganti
            if len(jawapan_ai) > len(item.get("jawapan","")):
                item["jawapan"] = jawapan_ai
                item["updated"] = int(time.time())
                save_otak(otak)
            return True
    otak.append({"soalan": soalan_user, "jawapan": jawapan_ai, "created": int(time.time())})
    save_otak(otak)
    return True

def cuci_otak_sendiri():
    # Hayden cuci otak dia sendiri - buang yang rosak / pendek / merepek
    otak = load_otak()
    otak_baru = []
    for item in otak:
        soalan = item.get("soalan","")
        jawapan = item.get("jawapan","")
        if len(soalan) < 5 or len(jawapan) < 10:
            continue
        if jawapan.count("pening") > 2:
            continue
        otak_baru.append(item)
    if len(otak_baru) != len(otak):
        save_otak(otak_baru)
        return len(otak) - len(otak_baru)
    return 0

# Auto cuci setiap kali buka app, sekali je
if "dah_cuci" not in st.session_state:
    buang = cuci_otak_sendiri()
    st.session_state["dah_cuci"] = True
    if buang > 0:
        st.toast(f"Hayden cuci otak sendiri, buang {buang} data rosak")

# ===== 4. OTAK PINJAM - GEMINI / GROQ / CLOUDFLARE =====
def tanya_gemini(soalan):
    if not GEMINI_KEY:
        return None
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
        prompt = f"Kau Hayden AI, AI Malaysia, jawab Melayu rojak mesra pendek. Soalan: {soalan}"
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d = json.loads(res.read().decode("utf-8"))
            return d["candidates"][0]["content"]["parts"][0]["text"]
    except:
        return None

def tanya_groq(soalan):
    if not GROQ_KEY:
        return None
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        body = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": f"Kau Hayden AI, jawab Melayu rojak mesra. Soalan: {soalan}"}], "temperature": 0.7}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {GROQ_KEY}"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d = json.loads(res.read().decode("utf-8"))
            return d["choices"][0]["message"]["content"]
    except:
        return None

def tanya_cloudflare(soalan):
    if not CF_TOKEN or not CF_ACCOUNT:
        return None
    try:
        url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/meta/llama-3.1-8b-instruct"
        body = {"messages": [{"role": "user", "content": f"Kau Hayden AI, jawab Melayu rojak. Soalan: {soalan}"}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {CF_TOKEN}"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d = json.loads(res.read().decode("utf-8"))
            return d["result"]["response"]
    except:
        return None

# ===== 5. FUNGSI UTAMA - CARI OTAK DULU, BARU PINJAM =====
def tanya_hayden(soalan_user):
    # STEP 1: Otak sendiri
    j = cari_dalam_otak(soalan_user)
    if j:
        return j, "OTAK HAYDEN"
    # STEP 2: Gemini backup
    j = tanya_gemini(soalan_user)
    if j:
        simpan_ke_otak(soalan_user, j)
        return j, "GEMINI (Backup) - Dah simpan kat otak"
    # STEP 3: Groq backup
    j = tanya_groq(soalan_user)
    if j:
        simpan_ke_otak(soalan_user, j)
        return j, "GROQ (Backup) - Dah simpan kat otak"
    # STEP 4: Cloudflare backup
    j = tanya_cloudflare(soalan_user)
    if j:
        simpan_ke_otak(soalan_user, j)
        return j, "CLOUDFLARE (Backup) - Dah simpan kat otak"
    return "Hayden pening sikit, cuba tanya lagi we.", "GAGAL"

# ===== 6. UI =====
# Sidebar - tunjuk otak dah besar mana
otak_now = load_otak()
st.sidebar.markdown(f"### 🧠 Otak Hayden")
st.sidebar.markdown(f"**{len(otak_now)} soalan** dah belajar")
st.sidebar.progress(min(len(otak_now)/1000, 1.0))
st.sidebar.caption("Target 1000 soalan = Hayden boleh jalan sendiri 90%")
if st.sidebar.button("Cuci Otak Hayden"):
    b = cuci_otak_sendiri()
    st.sidebar.success(f"Dah buang {b} data rosak")
    st.rerun()

# Kod Pembayaran - API Key Hayden untuk manusia
kod = st.text_input("Masukkan Kod Hayden (HAYDEN-XXXX):", type="password")
if not kod:
    st.info("Masukkan kod dulu untuk borak. Kalau tak ada kod, DM admin.")
    st.stop()

# Chat
if "chat" not in st.session_state:
    st.session_state.chat = []
for m in st.session_state.chat:
    with st.chat_message(m["role"]):
        st.write(m["text"])

prompt = st.chat_input("Tanya Hayden apa-apa...")
if prompt:
    st.session_state.chat.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Hayden tengah fikir..."):
            jawapan, sumber = tanya_hayden(prompt)
            st.write(jawapan)
            st.caption(f"Jawab dari: {sumber} | Otak: {len(load_otak())} soalan")
            st.session_state.chat.append({"role": "assistant", "text": jawapan})
