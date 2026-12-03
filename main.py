# ================= HAYDEN AI - main.py UNTUK STREAMLIT =================
# Copy semua ni, paste ganti main.py lama kau
# Jangan pakai Flask dah, Streamlit je

import streamlit as st
import requests, json, os
from datetime import datetime, timedelta

# ============ 1. SETTING API KAU ============
CLOUDFLARE_ACCOUNT_ID = "ISI_ACCOUNT_ID"
CLOUDFLARE_TOKEN = "ISI_TOKEN"
GROQ_KEYS = ["GROQ_KEY_1", "GROQ_KEY_2"]
GEMINI_KEYS = ["GEMINI_KEY_1", "GEMINI_KEY_2"]
OWNER_NAMA = "kaisar"  # Nama kau = owner, auto premium free
# =================================================

# ============ 2. HARGA ============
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

KOD_MAP = {
    "HAYDEN-B7-TEST1": "BIASA-7",
    "HAYDEN-B14-TEST1": "BIASA-14",
    "HAYDEN-B21-TEST1": "BIASA-21",
    "HAYDEN-B30-TEST1": "BIASA-30",
    "HAYDEN-P7-TEST1": "PREMIUM-7",
    "HAYDEN-P14-TEST1": "PREMIUM-14",
    "HAYDEN-P21-TEST1": "PREMIUM-21",
    "HAYDEN-P30-TEST1": "PREMIUM-30",
}

LIMIT_FREE = 50
LIMIT_BIASA_BAYAR = 100
LIMIT_PREMIUM_TOTAL = 10000
LIMIT_BIASA_TOTAL = 2200

# ============ 3. SESSION STATE ============
if "user" not in st.session_state:
    st.session_state.user = None
if "chats" not in st.session_state:
    st.session_state.chats = []  # list of {title, messages}
if "current" not in st.session_state:
    st.session_state.current = None
if "mode" not in st.session_state:
    st.session_state.mode = "biasa"
if "quota" not in st.session_state:
    st.session_state.quota = {"date": datetime.now().strftime("%Y-%m-%d"), "premium_used": 0, "biasa_used": 0, "groq_used": 0, "gemini_used": 0, "my_biasa_used": 0}
if "kod_used" not in st.session_state:
    st.session_state.kod_used = []
if "last_send" not in st.session_state:
    st.session_state.last_send = 0

# Reset harian
if st.session_state.quota["date"] != datetime.now().strftime("%Y-%m-%d"):
    st.session_state.quota = {"date": datetime.now().strftime("%Y-%m-%d"), "premium_used": 0, "biasa_used": 0, "groq_used": 0, "gemini_used": 0, "my_biasa_used": 0}

st.set_page_config(page_title="Hayden AI", layout="wide")

# ============ 4. OPENING - NAMA, UMUR, KOD ============
if st.session_state.user is None:
    st.title("✨ Hayden AI")
    st.write("Isi dulu sebelum masuk. Sekali je.")
    nama = st.text_input("Nama Kau", placeholder="Contoh: Amir")
    umur = st.number_input("Umur Kau", min_value=1, max_value=100, value=17)
    pakej = st.selectbox("Pilih Pakej Kau Nak", ["FREE - 50 chat sehari",
        "BIASA-7 - BIASA Seminggu RM2", "BIASA-14 - BIASA 2 Minggu RM4", "BIASA-21 - BIASA 3 Minggu RM5", "BIASA-30 - BIASA Sebulan RM8",
        "PREMIUM-7 - PREMIUM Seminggu RM5", "PREMIUM-14 - PREMIUM 2 Minggu RM7", "PREMIUM-21 - PREMIUM 3 Minggu RM9", "PREMIUM-30 - PREMIUM Sebulan RM12"])
    kod = st.text_input("Kod Pembayaran (Kalau Beli Pakej)", placeholder="Contoh: HAYDEN-B7-XXXX")

    st.markdown("""
    | Pakej | Seminggu | 2 Minggu | 3 Minggu | Sebulan |
    | :--- | :--- | :--- | :--- | :--- |
    | **BIASA** | RM2 | RM4 | RM5 | RM8 |
    | **PREMIUM** | RM5 | RM7 | RM9 | RM12 |
    """)
    st.info("BIASA bayar = 100 chat sehari. PREMIUM bayar = Unlimited, Laju. FREE = 50 chat sehari.\nBayar: TnG / Bank ke ISI NO KAU. Lepas bayar, WhatsApp owner, owner bagi Kod.")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Masuk FREE", use_container_width=True):
            if not nama:
                st.error("Isi Nama dulu bos.")
            else:
                is_owner = (nama.strip().lower() == OWNER_NAMA.lower())
                st.session_state.user = {"nama": nama, "umur": umur, "plan": "premium" if is_owner else "free", "pakej": "OWNER" if is_owner else "FREE", "expiry": None}
                st.session_state.mode = "premium" if is_owner else "biasa"
                st.rerun()
    with col2:
        if st.button("Saya Dah Bayar - Aktifkan Pakej", use_container_width=True):
            if not nama:
                st.error("Isi Nama dulu.")
            elif pakej.startswith("FREE"):
                st.error("Kau pilih FREE, tekan Masuk FREE je.")
            else:
                pakej_code = pakej.split(" - ")[0]
                kod2 = kod.strip().upper()
                if not kod2:
                    st.error("Masukkan Kod Pembayaran.")
                elif kod2 in st.session_state.kod_used:
                    st.error("Kod ni dah guna.")
                elif kod2 not in KOD_MAP:
                    st.error("Kod salah.")
                elif KOD_MAP[kod2] != pakej_code:
                    st.error(f"Kod ni untuk {HARGA[KOD_MAP[kod2]]['label']}, bukan {HARGA[pakej_code]['label']}.")
                else:
                    info = HARGA[pakej_code]
                    expiry = datetime.now() + timedelta(days=info["days"])
                    st.session_state.kod_used.append(kod2)
                    st.session_state.user = {"nama": nama, "umur": umur, "plan": info["plan"], "pakej": info["label"], "expiry": expiry.isoformat()}
                    st.session_state.mode = info["plan"]
                    st.success(f"Ngam {nama}! {info['label']} ON sampai {expiry.strftime('%d/%m/%Y')}")
                    st.rerun()
    st.stop()

# ============ 5. CHECK EXPIRED ============
user = st.session_state.user
is_owner = (user["nama"].strip().lower() == OWNER_NAMA.lower())
if user.get("expiry") and not is_owner:
    if datetime.now() > datetime.fromisoformat(user["expiry"]):
        st.warning("Pakej kau dah habis. Kau balik ke FREE 50 chat sehari.")
        user["plan"] = "free"; user["pakej"] = "FREE"; user["expiry"] = None
        st.session_state.mode = "biasa"

# ============ 6. SIDEBAR ============
with st.sidebar:
    st.title("✨ Hayden")
    exp = ""
    if user.get("expiry"):
        exp = f" • Sampai {datetime.fromisoformat(user['expiry']).strftime('%d/%m/%Y')}"
    st.write(f"👤 {user['nama']} • {user['umur']} thn • {user['pakej']}{exp}")
    if st.button("+ Chat Baru", use_container_width=True):
        st.session_state.current = None
        st.rerun()

    # TUKAR MODE - ADMIN FREE, USER IKUT RULE
    st.write("**Mode:**")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("BIASA", type="primary" if st.session_state.mode=="biasa" else "secondary", use_container_width=True):
            # Premium -> Biasa = FREE
            st.session_state.mode = "biasa"
            st.rerun()
    with c2:
        if st.button("PREMIUM", type="primary" if st.session_state.mode=="premium" else "secondary", use_container_width=True):
            if is_owner:
                st.session_state.mode = "premium"; st.rerun()
            elif user.get("plan") == "premium":
                st.session_state.mode = "premium"; st.rerun()
            else:
                st.warning("Nak naik PREMIUM? Pilih pakej bawah ni, bayar, masuk kod.")
                pakej_baru = st.selectbox("Pilih Pakej Premium", ["PREMIUM-7 - Seminggu RM5", "PREMIUM-14 - 2 Minggu RM7", "PREMIUM-21 - 3 Minggu RM9", "PREMIUM-30 - Sebulan RM12"], key="upgrade_pakej")
                kod_baru = st.text_input("Kod Pembayaran", key="upgrade_kod")
                if st.button("Aktifkan Premium"):
                    pc = pakej_baru.split(" - ")[0]
                    k2 = kod_baru.strip().upper()
                    if k2 in st.session_state.kod_used:
                        st.error("Kod dah guna.")
                    elif k2 not in KOD_MAP or KOD_MAP[k2] != pc:
                        st.error("Kod salah untuk pakej ni.")
                    else:
                        info = HARGA[pc]
                        expiry = datetime.now() + timedelta(days=info["days"])
                        st.session_state.kod_used.append(k2)
                        user["plan"] = "premium"; user["pakej"] = info["label"]; user["expiry"] = expiry.isoformat()
                        st.session_state.mode = "premium"
                        st.success(f"Premium ON sampai {expiry.strftime('%d/%m/%Y')}")
                        st.rerun()

    # KUOTA
    q = st.session_state.quota
    if is_owner:
        st.info(f"👑 OWNER\nPREMIUM: {LIMIT_PREMIUM_TOTAL - q['premium_used']:,} / 10,000\nBIASA TOTAL: {LIMIT_BIASA_TOTAL - q['biasa_used']:,} / 2,200")
    elif st.session_state.mode == "premium":
        st.info(f"💎 PREMIUM - {user['nama']}\n{user['pakej']}\nUnlimited")
    else:
        limit = LIMIT_BIASA_BAYAR if user.get("plan")=="biasa" else LIMIT_FREE
        left = limit - q["my_biasa_used"]
        st.info(f"⚡ {user['pakej']} - {user['nama']}\n{left} / {limit} lagi hari ni")
        st.progress(max(0, left/limit))

    st.write("**Recents**")
    for idx, ch in enumerate(reversed(st.session_state.chats)):
        real_idx = len(st.session_state.chats)-1-idx
        if st.button(ch["title"], key=f"recent_{real_idx}", use_container_width=True):
            st.session_state.current = real_idx
            st.rerun()

# ============ 7. CHAT ============
st.title(f"Hayden - {st.session_state.mode.upper()}")

# Papar chat sekarang
if st.session_state.current is not None:
    chat = st.session_state.chats[st.session_state.current]
    for m in chat["messages"]:
        with st.chat_message(m["role"]):
            st.write(m["text"])
else:
    st.write(f"Hai {user['nama']}, aku Hayden. Tanya la apa-apa.")

# Input
prompt = st.chat_input("Tanya Hayden apa-apa...")
if prompt:
    import time
    now = time.time()
    if now - st.session_state.last_send < 2:
        st.warning("Slow sikit bos, tunggu 2 saat.")
        st.stop()
    st.session_state.last_send = now

    # LIMIT SORANG
    if not is_owner:
        if st.session_state.mode == "biasa":
            limit = LIMIT_BIASA_BAYAR if user.get("plan")=="biasa" else LIMIT_FREE
            if q["my_biasa_used"] >= limit:
                st.error(f"Kuota Biasa kau {limit} dah habis hari ni. Esok dapat baru, atau beli pakej.")
                st.stop()
            if q["biasa_used"] >= LIMIT_BIASA_TOTAL:
                st.error("Kuota Biasa total dah habis.")
                st.stop()
        if st.session_state.mode == "premium" and user.get("plan") != "premium":
            st.error("Kau belum beli Premium.")
            st.stop()

    # RECENTS - Topik baru baru buat, topik sama sambung je
    if st.session_state.current is None:
        st.session_state.chats.append({"title": prompt[:35], "messages": []})
        st.session_state.current = len(st.session_state.chats)-1
    chat = st.session_state.chats[st.session_state.current]
    chat["messages"].append({"role": "user", "text": prompt})

    # Tolak kuota
    if st.session_state.mode == "premium":
        q["premium_used"] += 1
    else:
        q["biasa_used"] += 1
        q["my_biasa_used"] += 1

    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Hayden tengah fikir..."):
            reply = ""
            try:
                msgs = [{"role": "assistant" if m["role"]=="ai" else m["role"], "content": m["text"]} for m in chat["messages"]]
                # Streamlit guna role assistant, tapi API nak assistant/user - kita dah convert
                msgs_api = []
                for m in chat["messages"]:
                    r = "assistant" if m["role"] in ["assistant","ai"] else "user"
                    msgs_api.append({"role": r, "content": m["text"]})
                if st.session_state.mode == "premium":
                    url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/@cf/meta/llama-3.1-8b-instruct"
                    r = requests.post(url, headers={"Authorization": f"Bearer {CLOUDFLARE_TOKEN}", "Content-Type": "application/json"}, json={"messages": msgs_api}, timeout=30)
                    reply = r.json().get("result", {}).get("response", "Cloudflare error.")
                else:
                    if q["groq_used"] < 2000:
                        q["groq_used"] += 1
                        key = GROQ_KEYS[q["groq_used"] % 2]
                        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, json={"model": "openai/gpt-oss-120b", "messages": msgs_api}, timeout=30)
                        j = r.json()
                        if "choices" in j:
                            reply = j["choices"][0]["message"]["content"]
                    if not reply and q["gemini_used"] < 200:
                        q["gemini_used"] += 1
                        key = GEMINI_KEYS[q["gemini_used"] % 2]
                        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}", json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
                        reply = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    if not reply:
                        reply = "Kuota Biasa habis."
            except Exception as e:
                reply = f"Error: {e}"
            st.write(reply)
            chat["messages"].append({"role": "assistant", "text": reply})
    st.rerun()
