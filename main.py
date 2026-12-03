# ================= HAYDEN AI - main.py - TEST SEMUA API + AUTO LAJU =================
import streamlit as st
import requests, time, json, os, random, string, re
from datetime import datetime, timedelta

CLOUDFLARE_ACCOUNT_ID = "ISI_ACCOUNT_ID"
CLOUDFLARE_TOKEN = "ISI_TOKEN"
GROQ_KEYS = ["GROQ_KEY_1", "GROQ_KEY_2"]
GEMINI_KEYS = ["GEMINI_KEY_1", "GEMINI_KEY_2"]
OWNER_NAMA = "kaisar"
ADMIN_KOD_RAHSIA = "170511"
GROUP_FILE = "hayden_group.json"

HARGA = {
    "BIASA-7": {"label": "BIASA Seminggu", "price": 2, "days": 7, "plan": "biasa"},
    "BIASA-14": {"label": "BIASA 2 Minggu", "price": 4, "days": 14, "plan": "biasa"},
    "BIASA-21": {"label": "BIASA 3 Minggu", "price": 5, "days": 21, "plan": "biasa"},
    "BIASA-30": {"label": "BIASA Sebulan", "price": 8, "days": 30, "plan": "biasa"},
    "PREMIUM-7": {"label": "PREMIUM Seminggu", "price": 5, "days": 7, "plan": "premium"},
    "PREMIUM-14": {"label": "PREMIUM 2 Minggu", "price": 7, "days": 14, "plan": "premium"},
    "PREMIUM-21": {"label": "PREMIUM 3 Minggu", "price": 9, "days": 21, "plan": "premium"},
    "PREMIUM-30": {"label": "PREMIUM Sebulan", "price": 12, "days": 30, "plan": "premium"},
}
if "KOD_MAP" not in st.session_state:
    st.session_state.KOD_MAP = {
        "HAYDEN-B7-TEST1": "BIASA-7", "HAYDEN-B14-TEST1": "BIASA-14",
        "HAYDEN-B21-TEST1": "BIASA-21", "HAYDEN-B30-TEST1": "BIASA-30",
        "HAYDEN-P7-TEST1": "PREMIUM-7", "HAYDEN-P14-TEST1": "PREMIUM-14",
        "HAYDEN-P21-TEST1": "PREMIUM-21", "HAYDEN-P30-TEST1": "PREMIUM-30",
    }
KOD_MAP = st.session_state.KOD_MAP
LIMIT_FREE = 50
LIMIT_BIASA_BAYAR = 100
LIMIT_PREMIUM_TOTAL = 10000
LIMIT_BIASA_TOTAL = 2200

def kesan_mood_auto(text):
    t = text.lower()
    if any(k in t for k in ["sedih","nangis","menangis","stress","penat","letih","down","murung","rindu","kecewa","hampa","marah","benci","geram","tipu","tinggal","putus","sakit hati"]):
        if any(k in t for k in ["kecewa","hampa","tipu","tinggal","putus","sakit hati","marah","benci","geram"]):
            return "Kecewa"
        return "Sedih"
    if any(k in t for k in ["happy","gembira","best","seronok","syok","terbaik","mantap","padu","haha","hahaha","lol","love","suka","sayang","alhamdulillah","syukur","menang","lulus","berjaya"]):
        return "Gembira"
    return "Biasa"

MOOD_PROMPT = {
    "Biasa": "Jawab macam biasa, santai, tolong betul-betul.",
    "Gembira": "Kau tengah sangat gembira sebab user happy, ikut happy, excited, semangat, puji user.",
    "Sedih": "Kau tengah sedih sebab user sedih, perlahan, lembut, memahami, hiburkan user.",
    "Kecewa": "Kau tengah kecewa sebab user kecewa, merajuk sikit, nada kecewa tapi still tolong dan pujuk.",
}

def buat_kod_auto(prefix):
    return f"{prefix}-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}"

def check_nama_pelik(nama):
    nama = nama.strip()
    if len(nama) < 3: return "Nama terlalu pendek. Tulis nama betul."
    if len(nama) > 20: return "Nama terlalu panjang."
    if not re.match(r"^[A-Za-z ]+$", nama): return "Nama hanya huruf je. Tak boleh ada nombor / simbol / emoji."
    if len(set(nama.replace(" ", "").lower())) < 2: return "Nama tak boleh huruf sama je."
    if nama.lower().replace(" ", "") in ["asdf","qwer","zxcv","xxx","test","123","hahaha","aaaa","zzzz"]: return "Nama tu pelik. Tulis nama betul."
    if re.search(r"(.)\1{3,}", nama.lower()): return "Nama pelik. Tulis nama betul."
    return None

# ============ TEST SEMUA API - NI YANG KAU NAK BAGI MEMBER TEST ============
def test_satu_api(nama_api, func):
    mula = time.time()
    try:
        hasil = func()
        masa = int((time.time() - mula) * 1000)
        if hasil and len(hasil.strip()) > 0:
            return {"nama": nama_api, "ok": True, "ms": masa, "reply": hasil[:80], "err": ""}
        else:
            return {"nama": nama_api, "ok": False, "ms": masa, "reply": "", "err": "Balas kosong"}
    except Exception as e:
        masa = int((time.time() - mula) * 1000)
        return {"nama": nama_api, "ok": False, "ms": masa, "reply": "", "err": str(e)[:100]}

def panggil_cloudflare_raw():
    url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/@cf/meta/llama-3.1-8b-instruct"
    r = requests.post(url, headers={"Authorization": f"Bearer {CLOUDFLARE_TOKEN}", "Content-Type": "application/json"}, json={"messages": [{"role": "user", "content": "Hi"}]}, timeout=15)
    j = r.json()
    if "result" in j and j["result"] and "response" in j["result"]:
        return j["result"]["response"]
    raise Exception(str(j)[:120])

def panggil_groq_raw(model, key):
    r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, json={"model": model, "messages": [{"role": "user", "content": "Hi"}], "max_tokens": 30}, timeout=15)
    j = r.json()
    if "choices" in j and len(j["choices"]) > 0:
        return j["choices"][0]["message"]["content"]
    raise Exception(str(j)[:120])

def panggil_gemini_raw(model, key):
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}", json={"contents": [{"parts": [{"text": "Hi"}]}]}, timeout=15)
    j = r.json()
    if "candidates" in j and len(j["candidates"]) > 0 and "content" in j["candidates"][0]:
        return j["candidates"][0]["content"]["parts"][0].get("text", "")
    raise Exception(str(j)[:120])

# Fungsi chat sebenar - pakai hasil test, yang laju dulu
def chat_dengan_api_terbaik(msgs_api, prompt, q, mode):
    # Susun ikut test terakhir - yang hidup + laju dulu, kalau takde test lagi, ikut default
    urutan = st.session_state.get("api_urutan", ["cloudflare", "groq-llama-3.3", "groq-llama-3.1", "gemini-2.0", "gemini-1.5"])
    if mode == "biasa":
        # Biasa jangan pakai Cloudflare dulu, pakai Groq / Gemini yang free
        urutan = [x for x in urutan if x != "cloudflare"] + ["cloudflare"]
    for nama in urutan:
        try:
            if nama == "cloudflare":
                r = panggil_cloudflare_raw()
                # Cloudflare test pakai Hi je, untuk chat sebenar kena panggil balik dengan msgs penuh
                url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/@cf/meta/llama-3.1-8b-instruct"
                rr = requests.post(url, headers={"Authorization": f"Bearer {CLOUDFLARE_TOKEN}", "Content-Type": "application/json"}, json={"messages": msgs_api}, timeout=30)
                jj = rr.json()
                if "result" in jj and jj["result"] and "response" in jj["result"]:
                    return jj["result"]["response"], "Cloudflare"
            elif nama == "groq-llama-3.3":
                key = GROQ_KEYS[q["groq_used"] % len(GROQ_KEYS)]
                r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, json={"model": "llama-3.3-70b-versatile", "messages": msgs_api, "max_tokens": 800}, timeout=30)
                j = r.json()
                if "choices" in j: return j["choices"][0]["message"]["content"], "Groq 3.3"
            elif nama == "groq-llama-3.1":
                key = GROQ_KEYS[q["groq_used"] % len(GROQ_KEYS)]
                r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, json={"model": "llama-3.1-8b-instant", "messages": msgs_api, "max_tokens": 800}, timeout=30)
                j = r.json()
                if "choices" in j: return j["choices"][0]["message"]["content"], "Groq 3.1"
            elif nama == "gemini-2.0":
                key = GEMINI_KEYS[q["gemini_used"] % len(GEMINI_KEYS)]
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}", json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
                j = r.json()
                if "candidates" in j and len(j["candidates"]) > 0:
                    return j["candidates"][0]["content"]["parts"][0].get("text", ""), "Gemini 2.0"
            elif nama == "gemini-1.5":
                key = GEMINI_KEYS[q["gemini_used"] % len(GEMINI_KEYS)]
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}", json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
                j = r.json()
                if "candidates" in j and len(j["candidates"]) > 0:
                    return j["candidates"][0]["content"]["parts"][0].get("text", ""), "Gemini 1.5"
        except:
            continue
    return "", ""

if "user" not in st.session_state: st.session_state.user = None
if "chats" not in st.session_state: st.session_state.chats = []
if "current" not in st.session_state: st.session_state.current = None
if "mode" not in st.session_state: st.session_state.mode = "biasa"
if "mood" not in st.session_state: st.session_state.mood = "Biasa"
if "quota" not in st.session_state: st.session_state.quota = {"date": datetime.now().strftime("%Y-%m-%d"), "premium_used": 0, "biasa_used": 0, "groq_used": 0, "gemini_used": 0, "my_biasa_used": 0}
if "kod_used" not in st.session_state: st.session_state.kod_used = []
if "last_send" not in st.session_state: st.session_state.last_send = 0
if "kod_terbaru" not in st.session_state: st.session_state.kod_terbaru = ""
if "api_hasil" not in st.session_state: st.session_state.api_hasil = []
if "api_urutan" not in st.session_state: st.session_state.api_urutan = ["cloudflare", "groq-llama-3.3", "groq-llama-3.1", "gemini-2.0", "gemini-1.5"]
if st.session_state.quota["date"] != datetime.now().strftime("%Y-%m-%d"):
    st.session_state.quota = {"date": datetime.now().strftime("%Y-%m-%d"), "premium_used": 0, "biasa_used": 0, "groq_used": 0, "gemini_used": 0, "my_biasa_used": 0}

def load_group():
    if os.path.exists(GROUP_FILE):
        try:
            with open(GROUP_FILE, "r") as f: return json.load(f)
        except: return []
    return []
def save_group(msg):
    data = load_group(); data.append(msg); data = data[-100:]
    with open(GROUP_FILE, "w") as f: json.dump(data, f)

st.set_page_config(page_title="Hayden AI", layout="wide")

def set_background(mode):
    if mode == "premium":
        st.markdown("""
        <style>
        .stApp { background: linear-gradient(135deg, #7B1FA2 0%, #1A237E 55%, #4A148C 100%) !important; background-color: #4A148C !important; }
        .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp span, .stApp div { color: #FFD700 !important; }
        .stApp .stButton > button { background-color: #000000 !important; color: #FFD700 !important; border: 1px solid #FFD700 !important; border-radius: 12px !important; }
        .stApp input, .stApp textarea { background-color: #1a1a1a !important; color: #FFD700 !important; }
        [data-testid="stSidebar"] { background: #2A0A4A !important; }
        [data-testid="stSidebar"] * { color: #FFD700 !important; }
        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
        .stApp { background: #0077B6 !important; background-color: #0077B6 !important; }
        .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp span, .stApp div { color: #FFFFFF !important; }
        .stApp .stButton > button { background-color: #000000 !important; color: #FFFFFF !important; border: 1px solid #FFFFFF !important; border-radius: 12px !important; }
        .stApp input, .stApp textarea { background-color: #005f8f !important; color: #FFFFFF !important; }
        [data-testid="stSidebar"] { background: #005f8f !important; }
        [data-testid="stSidebar"] * { color: #FFFFFF !important; }
        </style>
        """, unsafe_allow_html=True)

if st.session_state.user is None:
    st.title("✨ Hayden AI")
    nama = st.text_input("👤 Nama Kau", placeholder="Contoh: Amir", key="open_nama")
    umur = st.number_input("🎂 Umur Kau", min_value=5, max_value=100, value=17, key="open_umur")
    kod = st.text_input("🎟️ Kod Pembayaran", placeholder="Contoh: HAYDEN-B7-A8K2 - Kosongkan kalau FREE", key="open_kod")
    if st.button("Masuk Hayden AI", use_container_width=True):
        err_nama = check_nama_pelik(nama)
        if err_nama: st.error(err_nama)
        else:
            kod2 = kod.strip().upper()
            if kod2 == ADMIN_KOD_RAHSIA:
                st.session_state.user = {"nama": nama, "umur": umur, "plan": "premium", "pakej": "OWNER", "expiry": None, "is_admin": True}
                st.session_state.mode = "premium"; st.success("Selamat Datang Admin!"); st.rerun()
            elif nama.strip().lower() == OWNER_NAMA.lower():
                st.session_state.user = {"nama": nama, "umur": umur, "plan": "premium", "pakej": "OWNER", "expiry": None, "is_admin": True}
                st.session_state.mode = "premium"; st.rerun()
            elif not kod2:
                st.session_state.user = {"nama": nama, "umur": umur, "plan": "free", "pakej": "FREE", "expiry": None, "is_admin": False}
                st.session_state.mode = "biasa"; st.rerun()
            elif kod2 in st.session_state.kod_used: st.error("Kod ni dah guna. Minta kod baru kat owner.")
            elif kod2 not in KOD_MAP: st.error("Kod salah. Check balik kod yang owner bagi.")
            else:
                info = HARGA[KOD_MAP[kod2]]
                expiry = datetime.now() + timedelta(days=info["days"])
                st.session_state.kod_used.append(kod2)
                st.session_state.user = {"nama": nama, "umur": umur, "plan": info["plan"], "pakej": info["label"], "expiry": expiry.isoformat(), "is_admin": False}
                st.session_state.mode = info["plan"]; st.success(f"Ngam {nama}! {info['label']} ON sampai {expiry.strftime('%d/%m/%Y')}"); st.rerun()
    st.stop()

user = st.session_state.user
is_owner = user.get("is_admin") or (user["nama"].strip().lower() == OWNER_NAMA.lower())
if user.get("expiry") and not is_owner:
    if datetime.now() > datetime.fromisoformat(user["expiry"]):
        st.warning("Pakej kau dah habis. Kau balik ke FREE.")
        user["plan"] = "free"; user["pakej"] = "FREE"; user["expiry"] = None; st.session_state.mode = "biasa"

set_background(st.session_state.mode)

with st.sidebar:
    st.title("✨ Hayden")
    exp = f" • Sampai {datetime.fromisoformat(user['expiry']).strftime('%d/%m/%Y')}" if user.get("expiry") else ""
    st.write(f"👤 {user['nama']} • {user['umur']} thn • {user['pakej']}{exp}")
    if st.button("+ Chat Baru", use_container_width=True):
        st.session_state.current = None; st.rerun()
    st.write("**Mode:**")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("BIASA", use_container_width=True): st.session_state.mode = "biasa"; st.rerun()
    with c2:
        if st.button("PREMIUM", use_container_width=True):
            if is_owner or user.get("plan") == "premium":
                st.session_state.mode = "premium"; st.rerun()
            else:
                st.warning("Nak PREMIUM? Bayar dulu, masuk Kod.")
                kod_baru = st.text_input("Kod Premium", key="up_kod")
                if st.button("Aktifkan Premium"):
                    k2 = kod_baru.strip().upper()
                    if k2 in st.session_state.kod_used: st.error("Kod dah guna.")
                    elif k2 not in KOD_MAP or HARGA[KOD_MAP[k2]]["plan"] != "premium": st.error("Kod ni bukan Premium / salah.")
                    else:
                        info = HARGA[KOD_MAP[k2]]; expiry = datetime.now() + timedelta(days=info["days"])
                        st.session_state.kod_used.append(k2)
                        user["plan"] = "premium"; user["pakej"] = info["label"]; user["expiry"] = expiry.isoformat()
                        st.session_state.mode = "premium"; st.success("Premium ON"); st.rerun()
    q = st.session_state.quota
    if is_owner:
        st.write(f"👑 OWNER | PREMIUM: {LIMIT_PREMIUM_TOTAL - q['premium_used']:,} / 10,000 | BIASA: {LIMIT_BIASA_TOTAL - q['biasa_used']:,} / 2,200")
    elif st.session_state.mode == "premium":
        st.write(f"💎 PREMIUM - {user['nama']} | {user['pakej']} | Unlimited")
    else:
        limit = LIMIT_BIASA_BAYAR if user.get("plan")=="biasa" else LIMIT_FREE
        left = limit - q["my_biasa_used"]
        st.write(f"⚡ {user['pakej']} - {user['nama']} | {left} / {limit} lagi hari ni")
        st.progress(max(0, left/limit))

    # Status API untuk semua orang nampak - member test boleh tengok
    if len(st.session_state.api_hasil) > 0:
        st.write("**📡 Status API:**")
        for h in st.session_state.api_hasil:
            ikon = "✅" if h["ok"] else "❌"
            st.write(f"{ikon} {h['nama']} - {h['ms']}ms")

    st.write(f"**Recents - {user['nama']}**")
    if len(st.session_state.chats) == 0: st.write("Belum ada chat lagi.")
    for idx, ch in enumerate(reversed(st.session_state.chats)):
        real_idx = len(st.session_state.chats)-1-idx
        if st.button(ch.get("title", "Chat Baru"), key=f"recent_{user['nama']}_{real_idx}", use_container_width=True):
            st.session_state.current = real_idx; st.rerun()

    if is_owner:
        st.divider()
        st.write("🔒 **PRIVATE - ADMIN SAHAJA**")
        # ============ TEST SEMUA API - ADMIN JE ============
        st.write("🧪 **TEST SEMUA API**")
        st.write("Tekan ni, Hayden test Cloudflare, Groq, Gemini semua. Yang laju dia pakai dulu.")
        if st.button("🚀 TEST SEMUA API SEKARANG", use_container_width=True):
            hasil = []
            with st.spinner("Tengah test semua API..."):
                hasil.append(test_satu_api("cloudflare", panggil_cloudflare_raw))
                # Groq key 1
                hasil.append(test_satu_api("groq-llama-3.3", lambda: panggil_groq_raw("llama-3.3-70b-versatile", GROQ_KEYS[0])))
                hasil.append(test_satu_api("groq-llama-3.1", lambda: panggil_groq_raw("llama-3.1-8b-instant", GROQ_KEYS[0])))
                hasil.append(test_satu_api("gemini-2.0", lambda: panggil_gemini_raw("gemini-2.0-flash", GEMINI_KEYS[0])))
                hasil.append(test_satu_api("gemini-1.5", lambda: panggil_gemini_raw("gemini-1.5-flash", GEMINI_KEYS[0])))
                # Susun yang hidup dulu, yang laju dulu
                hidup = [h for h in hasil if h["ok"]]
                mati = [h for h in hasil if not h["ok"]]
                hidup_sorted = sorted(hidup, key=lambda x: x["ms"])
                st.session_state.api_hasil = hasil
                st.session_state.api_urutan = [h["nama"] for h in hidup_sorted] + [h["nama"] for h in mati]
            for h in hasil:
                if h["ok"]:
                    st.success(f"✅ {h['nama']} HIDUP - {h['ms']}ms - Balas: {h['reply']}")
                else:
                    st.error(f"❌ {h['nama']} MATI - {h['err']}")
            if hidup_sorted:
                st.success(f"🏆 Paling laju: {hidup_sorted[0]['nama']} - {hidup_sorted[0]['ms']}ms. Hayden akan pakai ni dulu.")
            else:
                st.error("Semua API mati! Check key kat atas main.py tu, mesti ada yang tulis ISI_... lagi.")
            st.rerun()

        st.write("💬 **GROUP CHAT - Semua User**")
        group = load_group()
        if len(group) == 0: st.write("Belum ada orang borak lagi.")
        else:
            for g in group[-20:]: st.write(f"**{g.get('nama','?')}** ({g.get('mode','')}): {g.get('text','')[:80]}")
        if st.button("Clear Group Chat"):
            if os.path.exists(GROUP_FILE): os.remove(GROUP_FILE)
            st.rerun()
        st.divider()
        st.write("💰 **PAKEJ**")
        st.write("**BIASA** - Seminggu RM2 | 2 Minggu RM4 | 3 Minggu RM5 | Sebulan RM8")
        st.write("**PREMIUM** - Seminggu RM5 | 2 Minggu RM7 | 3 Minggu RM9 | Sebulan RM12")
        st.divider()
        st.write("🎟️ **BUAT KOD BIASA - AI Buat Auto**")
        pakej_biasa = st.selectbox("Pilih Pakej Biasa", ["BIASA-7", "BIASA-14", "BIASA-21", "BIASA-30"], key="admin_biasa_pakej")
        if st.button("✨ Generate Kod Biasa"):
            prefix = "HAYDEN-B7" if pakej_biasa=="BIASA-7" else "HAYDEN-B14" if pakej_biasa=="BIASA-14" else "HAYDEN-B21" if pakej_biasa=="BIASA-21" else "HAYDEN-B30"
            kod_baru = buat_kod_auto(prefix); KOD_MAP[kod_baru] = pakej_biasa; st.session_state.kod_terbaru = kod_baru
            st.success(f"Kod Biasa baru: {kod_baru} untuk {HARGA[pakej_biasa]['label']}"); st.code(kod_baru)
        st.write("👑 **BUAT KOD PREMIUM - AI Buat Auto**")
        pakej_prem = st.selectbox("Pilih Pakej Premium", ["PREMIUM-7", "PREMIUM-14", "PREMIUM-21", "PREMIUM-30"], key="admin_prem_pakej")
        if st.button("✨ Generate Kod Premium"):
            prefix = "HAYDEN-P7" if pakej_prem=="PREMIUM-7" else "HAYDEN-P14" if pakej_prem=="PREMIUM-14" else "HAYDEN-P21" if pakej_prem=="PREMIUM-21" else "HAYDEN-P30"
            kod_baru = buat_kod_auto(prefix); KOD_MAP[kod_baru] = pakej_prem; st.session_state.kod_terbaru = kod_baru
            st.success(f"Kod Premium baru: {kod_baru} untuk {HARGA[pakej_prem]['label']}"); st.code(kod_baru)
        if st.session_state.kod_terbaru: st.write(f"Kod terakhir: {st.session_state.kod_terbaru}")
        st.write("**Senarai Kod:**")
        for k, v in KOD_MAP.items():
            status = "✅ DAH GUNA" if k in st.session_state.kod_used else "🟢 BELUM GUNA"
            st.write(f"{k} = {HARGA[v]['label']} - {status}")

st.title(f"Hayden - {st.session_state.mode.upper()}")
st.write(f"Hai {user['nama']}, aku Hayden.")
st.write(f"🎭 Mood Hayden: {st.session_state.mood} (Auto - ikut apa kau cakap)")
if len(st.session_state.api_hasil) > 0:
    hidup_count = sum(1 for h in st.session_state.api_hasil if h["ok"])
    st.write(f"📡 API Hidup: {hidup_count} / {len(st.session_state.api_hasil)} - Hayden pakai yang paling laju dulu")

if st.session_state.current is not None:
    chat = st.session_state.chats[st.session_state.current]
    for m in chat["messages"]:
        if m["role"] == "user":
            st.write(f"**Kau:** {m['text']}")
        else:
            st.write(f"**Hayden:** {m['text']}")
        st.write("---")

prompt = st.chat_input("Tanya Hayden apa-apa...")
if prompt:
    now = time.time()
    if now - st.session_state.last_send < 2:
        st.warning("Slow sikit, 2 saat."); st.stop()
    st.session_state.last_send = now
    st.session_state.mood = kesan_mood_auto(prompt)
    q = st.session_state.quota
    if not is_owner:
        if st.session_state.mode == "biasa":
            limit = LIMIT_BIASA_BAYAR if user.get("plan")=="biasa" else LIMIT_FREE
            if q["my_biasa_used"] >= limit: st.error(f"Kuota {limit} dah habis hari ni."); st.stop()
            if q["biasa_used"] >= LIMIT_BIASA_TOTAL: st.error("Kuota Biasa total habis."); st.stop()
        if st.session_state.mode == "premium" and user.get("plan") != "premium":
            st.error("Kau belum beli Premium."); st.stop()
    if st.session_state.current is None:
        st.session_state.chats.append({"title": prompt[:35], "messages": []})
        st.session_state.current = len(st.session_state.chats)-1
    chat = st.session_state.chats[st.session_state.current]
    chat["messages"].append({"role": "user", "text": prompt})
    save_group({"nama": user["nama"], "mode": st.session_state.mode, "text": prompt, "time": datetime.now().strftime("%H:%M")})
    if st.session_state.mode == "premium": q["premium_used"] += 1
    else: q["biasa_used"] += 1; q["my_biasa_used"] += 1
    with st.spinner("Hayden tengah fikir..."):
        mood_text = MOOD_PROMPT.get(st.session_state.mood, MOOD_PROMPT["Biasa"])
        msgs_api = [{"role": "system", "content": f"Kau Hayden AI. Mood kau sekarang: {st.session_state.mood}. {mood_text} Cakap Bahasa Melayu santai macam kawan."}]
        for m in chat["messages"]:
            msgs_api.append({"role": "assistant" if m["role"] in ["assistant","ai"] else "user", "content": m["text"]})
        # Pakai API terbaik yang dah test - paling laju dulu, kalau fail try next
        reply, guna_api = chat_dengan_api_terbaik(msgs_api, f"[{st.session_state.mood}] {prompt}", q, st.session_state.mode)
        if not reply:
            reply = "Alamak semua API down. Kau tekan TEST SEMUA API kat Sidebar Admin, tengok mana yang ❌, ganti key yang tu je."
        else:
            q["groq_used"] += 1
            q["gemini_used"] += 1
        chat["messages"].append({"role": "assistant", "text": reply + f"\n\n_(via {guna_api})_", "mode_saat_jawab": st.session_state.mode})
    st.rerun()
