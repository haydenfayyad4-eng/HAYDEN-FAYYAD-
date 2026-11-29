import streamlit as st, json, os, time, re, urllib.request, random
from datetime import date
st.set_page_config(page_title="Hayden AI")
st.title("Hayden AI")
def load_pekerja():
    try:
        import pekerja as m
        if hasattr(m, "DATA_PEKERJA"): return m.DATA_PEKERJA
        if hasattr(m, "PEKERJA"): return m.PEKERJA
        if hasattr(m, "data"): return m.data
    except: pass
    return {"jumlah_pekerja": 1000000, "department": []}
DATA = load_pekerja()
if "mood_hayden" not in st.session_state: st.session_state.mood_hayden = "gembira"
if "mood_score" not in st.session_state: st.session_state.mood_score = 80
if "group_ok" not in st.session_state: st.session_state.group_ok = False
if "nak_group" not in st.session_state: st.session_state.nak_group = False
if "nama" not in st.session_state: st.session_state.nama = ""
if "chat_biasa" not in st.session_state: st.session_state.chat_biasa = []
if "api_status" not in st.session_state: st.session_state.api_status = "Belum check"
if "api_model" not in st.session_state: st.session_state.api_model = ""
if "api_error" not in st.session_state: st.session_state.api_error = ""
st.caption("Hayden rasa: " + st.session_state.mood_hayden)
GEMINI_KEY = ""
ADA_API = False
GROUP_KOD = "velvet.hour"
try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "").strip()
    if len(GEMINI_KEY) > 20: ADA_API = True
    if "GROUP_KOD" in st.secrets: GROUP_KOD = str(st.secrets["GROUP_KOD"]).strip()
except: pass
def load_presence():
    if not os.path.exists("presence.json"): return {}
    try:
        with open("presence.json", "r") as f: return json.load(f)
    except: return {}
def save_presence(p):
    with open("presence.json", "w") as f: json.dump(p, f)
def status_orang(nama):
    p = load_presence(); last = p.get(nama, 0); now = time.time()
    if now - last < 15: return "🟢 Online"
    else: return "⚫ Offline"
def load_belajar():
    if not os.path.exists("belajar.json"): return []
    try:
        with open("belajar.json", "r") as f: return json.load(f)
    except: return []
def save_belajar(data):
    with open("belajar.json", "w") as f: json.dump(data, f)
def cari_dalam_otak(q):
    otak = load_belajar()
    q_words = set(re.findall(r'[a-z]+', q.lower()))
    best = None; best_score = 0
    for item in otak:
        old_words = set(re.findall(r'[a-z]+', item["soalan"].lower()))
        sama = len(q_words & old_words)
        if sama > best_score: best_score = sama; best = item
    if best and best_score >= 2: return best
    return None
def pekerja_belajar(q, jawapan, pekerja_id):
    otak = load_belajar()
    otak.append({"soalan": q, "jawapan": jawapan, "pekerja": pekerja_id, "masa": time.time()})
    if len(otak) > 1000: otak = otak[-1000:]
    save_belajar(otak)
def load_model_ok():
    if os.path.exists("model_ok.json"):
        try:
            with open("model_ok.json", "r") as f: return json.load(f).get("model", "")
        except: return ""
    return ""
def save_model_ok(m):
    with open("model_ok.json", "w") as f: json.dump({"model": m}, f)
def test_satu_model(gm, q_test="hai"):
    try:
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + gm + ":generateContent?key=" + GEMINI_KEY
        body = {"contents": [{"parts": [{"text": q_test}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))
            txt = data["candidates"][0]["content"]["parts"][0]["text"]
            if txt and len(txt) > 2: return True, txt, ""
            return False, "", "Jawapan kosong"
    except Exception as e:
        return False, "", str(e)[:150]
def pekerja_check_api():
    if not ADA_API:
        st.session_state.api_status = "TAK BERSAMBUNG"; st.session_state.api_error = "Tak ada API Key dalam Secrets"; st.session_state.api_model = ""; return False
    senarai = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-1.5-flash-8b"]
    dah = load_model_ok()
    if dah: senarai = [dah] + [x for x in senarai if x != dah]
    last_err = ""
    for gm in senarai:
        ok, _, err = test_satu_model(gm)
        if ok:
            save_model_ok(gm); st.session_state.api_status = "BERSAMBUNG"; st.session_state.api_model = gm; st.session_state.api_error = ""; return True
        last_err = err
    st.session_state.api_status = "TAK BERSAMBUNG"; st.session_state.api_model = ""; st.session_state.api_error = last_err; return False
MODELS = ["Hayden 1.5", "Hayden 2.0", "Hayden 2.5", "Hayden 3.0", "Hayden 3.1", "Hayden 3.5", "Hayden 4.0"]
model = st.sidebar.selectbox("Model:", MODELS)
# --- KAT TEPI - CHECK API KEY BETUL-BETUL ---
st.sidebar.write("---")
st.sidebar.write("🔑 API KEY CHECK")
if not ADA_API:
    st.sidebar.error("🔴 API KEY: TAK ADA")
    st.sidebar.write("Masukkan API Key dalam Secrets dulu")
else:
    if st.session_state.api_status == "BERSAMBUNG":
        st.sidebar.success("🟢 API KEY: BERSAMBUNG")
        st.sidebar.write("Model: " + st.session_state.api_model)
    elif st.session_state.api_status == "TAK BERSAMBUNG":
        st.sidebar.error("🔴 API KEY: TAK BERSAMBUNG")
        st.sidebar.write("Sebab: " + st.session_state.api_error)
    else:
        dah = load_model_ok()
        if dah:
            st.sidebar.success("🟢 API KEY: BERSAMBUNG (Last Check)")
            st.sidebar.write("Model: " + dah)
        else:
            st.sidebar.warning("🟡 API KEY: BELUM CHECK")
            st.sidebar.write("Tekan butang bawah untuk check")
    if st.sidebar.button("🔍 Check API Key Sekarang"):
        with st.spinner("Pekerja tengah test API Key kau..."):
            pekerja_check_api()
        st.rerun()
    if st.session_state.api_model: st.sidebar.write("Pekerja jumpa: " + st.session_state.api_model)
st.sidebar.info("Kau guna " + model)
st.sidebar.write("Mood: " + st.session_state.mood_hayden)
st.sidebar.progress(st.session_state.mood_score / 100)
if st.sidebar.button("Pujuk Hayden"): st.session_state.mood_hayden = "gembira"; st.session_state.mood_score = 95; st.rerun()
st.sidebar.write("---")
st.sidebar.write("GROUP STATUS")
st.sidebar.write("Adam: " + status_orang("Adam"))
st.sidebar.write("Acap: " + status_orang("Acap"))
st.sidebar.write("Hayden: 🟢 Online")
otak = load_belajar()
st.sidebar.write("Hayden dah belajar: " + str(len(otak)) + " soalan")
mode = "AI Biasa"
if not st.session_state.group_ok:
    if st.sidebar.button("Group Chat"):
        st.session_state.nak_group = True; st.rerun()
    if st.session_state.nak_group:
        kod = st.sidebar.text_input("Kod Group:", type="password")
        if kod == GROUP_KOD: st.session_state.group_ok = True; st.session_state.nak_group = False; st.rerun()
        if st.sidebar.button("Batal"): st.session_state.nak_group = False; st.rerun()
else:
    if st.sidebar.button("Tutup Group Chat"): st.session_state.group_ok = False; st.session_state.nak_group = False; st.rerun()
    mode = st.sidebar.radio("Masuk mana?", ["Group Chat", "AI Biasa"])
LIMIT = 5000
HARI = str(date.today())
def load_usage():
    kosong = {"date": HARI, "total": 0, "users": {}}
    if not os.path.exists("usage.json"): return kosong
    try:
        with open("usage.json", "r") as f: d = json.load(f)
        if d.get("date") != HARI: return kosong
        return d
    except: return kosong
def save_usage(d):
    with open("usage.json", "w") as f: json.dump(d, f)
def boleh_guna(nama):
    d = load_usage(); g = d["users"].get(nama, {}).get("total", 0); return g < LIMIT, LIMIT - g
def tambah_guna(model, nama):
    d = load_usage(); d["total"] = d.get("total", 0) + 1
    if nama not in d["users"]: d["users"][nama] = {"total": 0}
    d["users"][nama]["total"] += 1; save_usage(d)
usage = load_usage()
st.sidebar.write("Total: " + str(usage["total"]))
def betulkan(s0):
    s = s0.lower(); s = s.replace("we ", "weh "); s = s.replace("blh", "boleh"); s = s.replace("bleh", "boleh"); s = s.replace("nk", "nak"); s = s.replace("takde", "tak ada"); s = s.replace("ko", "kau"); s = s.replace("aq", "aku"); s = s.replace("ape", "apa"); return s
def kesan_emosi(q):
    s = betulkan(q)
    if "bodoh" in s or "benci kau" in s: return "marah_user"
    if "sedih" in s or "nangis" in s: return "sedih_user"
    if "sayang" in s or "rindu" in s or "love you" in s: return "sayang_user"
    if "maaf" in s or "sorry" in s: return "maaf_user"
    return None
def ubah_mood(e):
    if e == "marah_user": st.session_state.mood_hayden = "merajuk"; st.session_state.mood_score = 30
    if e == "sedih_user": st.session_state.mood_hayden = "sedih"
    if e == "sayang_user": st.session_state.mood_hayden = "sayang"; st.session_state.mood_score = 100
    if e == "maaf_user": st.session_state.mood_hayden = "gembira"; st.session_state.mood_score = 100
def tanya_api(q, pilihan):
    if not ADA_API: return None, ""
    dah = load_model_ok()
    senarai = []
    if dah: senarai.append(dah)
    for gm in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-1.5-flash-8b"]:
        if gm not in senarai: senarai.append(gm)
    for gm in senarai:
        try:
            p1 = "Kau Hayden, AI Malaysia. Mood kau: " + st.session_state.mood_hayden + ". "; p2 = "Bos kau Adam, kawan bos Acap. "; p3 = "Model kau: " + pilihan + ". Jawab Melayu rojak mesra, 80 perkataan. Soalan: " + q; prompt = p1 + p2 + p3; url = "https://generativelanguage.googleapis.com/v1beta/models/" + gm + ":generateContent?key=" + GEMINI_KEY; body = {"contents": [{"parts": [{"text": prompt}]}]}; req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as res: data = json.loads(res.read().decode("utf-8")); txt = data["candidates"][0]["content"]["parts"][0]["text"]
            if txt and len(txt) > 5:
                save_model_ok(gm); st.session_state.api_status = "BERSAMBUNG"; st.session_state.api_model = gm; return txt, gm
        except: continue
    st.session_state.api_status = "TAK BERSAMBUNG"; return None, ""
def kira(q):
    cari = re.search(r'(\d+)\s*([\+\-\*\/x])\s*(\d+)', q)
    if not cari: return None
    a = float(cari.group(1)); op = cari.group(2); b = float(cari.group(3))
    if op == "+": h = a + b
    elif op == "-": h = a - b
    elif op == "*" or op == "x": h = a * b
    elif op == "/":
        if b == 0: return "Tak boleh bahagi 0"
        h = a / b
    else: return None
    if h == int(h): h = int(h)
    return str(a) + " " + op + " " + str(b) + " = " + str(h)
def hayden_reply(q, nama, pilihan):
    s = betulkan(q); gaya = pilihan + " - "
    emosi = kesan_emosi(q)
    if emosi: ubah_mood(emosi)
    ada_nombor = re.search(r'\d', q) is not None
    if ada_nombor and ("kira" in s or "+" in s or "-" in s or "*" in s or "/" in s):
        h = kira(q)
        if h: return gaya + "Kalkulator jawab: " + h
    ingat = cari_dalam_otak(q)
    if ingat:
        return gaya + ingat["jawapan"] + " [Hayden dah belajar ni dari Pekerja #" + str(ingat["pekerja"]) + "]"
    pekerja_id = random.randint(1, 1000000)
    j, gm_ok = tanya_api(q, pilihan)
    if j:
        pekerja_belajar(q, j, pekerja_id)
        return gaya + j + " [Pekerja #" + str(pekerja_id) + " guna " + gm_ok + " ambik dari Gemini & dah simpan]"
    return gaya + "Pekerja dah test semua model, tapi API Key tak sambung. Check kat tepi tu."
if mode == "Group Chat":
    st.subheader("Group Chat - Adam dan Acap je")
    if st.session_state.nama == "":
        nama = st.selectbox("Siapa kau? (Group Chat je kena pilih)", ["Pilih...", "Adam", "Acap"])
        if st.button("Masuk Group"):
            if nama != "Pilih...": st.session_state.nama = nama; p = load_presence(); p[nama] = time.time(); save_presence(p); st.rerun()
            else: st.warning("Pilih nama dulu!")
        st.stop()
    boleh, baki = boleh_guna(st.session_state.nama)
    st.write("Hai " + st.session_state.nama + " | Baki: " + str(baki))
    if not boleh: st.error("Kau dah habis 5000 soalan!"); st.stop()
    p = load_presence(); p[st.session_state.nama] = time.time(); save_presence(p)
    st.write("Adam: " + status_orang("Adam") + " | Acap: " + status_orang("Acap"))
    if st.button("Keluar Group (Offline)"):
        p = load_presence(); p[st.session_state.nama] = 0; save_presence(p); st.session_state.nama = ""; st.session_state.group_ok = False; st.rerun()
    def load_chat():
        if not os.path.exists("chat.json"): return []
        try:
            with open("chat.json", "r") as f: return json.load(f)
        except: return []
    def save_chat(c):
        with open("chat.json", "w") as f: json.dump(c, f)
    chat = load_chat()
    for m in chat:
        if m["nama"] == "Hayden": st.chat_message("assistant").write("Hayden: " + m["text"])
        else: st.chat_message("user").write(m["nama"] + ": " + m["text"])
    soalan = st.chat_input("Tulis kat group...")
    if soalan:
        chat = load_chat(); chat.append({"nama": st.session_state.nama, "text": soalan}); tambah_guna(model, st.session_state.nama); chat.append({"nama": "Hayden", "text": hayden_reply(soalan, st.session_state.nama, model)}); save_chat(chat); st.rerun()
    time.sleep(3); st.rerun()
else:
    st.subheader("AI Biasa - Taip je, Pekerja Cari Model & Hayden Belajar")
    st.info("Flow: Kau Taip -> Hayden Check Otak -> Kalau Tak Tahu, Pekerja Test Model Mana Boleh Sambung Dengan API Key -> Pekerja Ambik Jawapan -> Hayden Belajar")
    boleh, baki = boleh_guna("Guest")
    st.info("Guest Baki: " + str(baki) + " | Hayden dah belajar: " + str(len(load_belajar())) + " soalan | API: " + st.session_state.api_status)
    if not boleh: st.error("Guest dah habis!"); st.stop()
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]): st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden... taip je")
    if tanya:
        st.session_state.chat_biasa.append({"role": "user", "text": tanya}); tambah_guna(model, "Guest")
        with st.spinner("Pekerja tengah cari model mana boleh sambung dengan API Key kau..."):
            jaw = hayden_reply(tanya, "Kau", model)
        st.session_state.chat_biasa.append({"role": "assistant", "text": jaw}); st.rerun()
