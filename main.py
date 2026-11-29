import streamlit as st, json, os, time, re, urllib.request, random
from datetime import date
st.set_page_config(page_title="Hayden AI")
st.title("Hayden AI")
if "mood_hayden" not in st.session_state: st.session_state.mood_hayden = "gembira"
if "mood_score" not in st.session_state: st.session_state.mood_score = 80
if "group_ok" not in st.session_state: st.session_state.group_ok = False
if "nak_group" not in st.session_state: st.session_state.nak_group = False
if "nama" not in st.session_state: st.session_state.nama = ""
if "chat_biasa" not in st.session_state: st.session_state.chat_biasa = []
if "api_status" not in st.session_state: st.session_state.api_status = "Belum check"
if "api_model" not in st.session_state: st.session_state.api_model = ""
if "api_error" not in st.session_state: st.session_state.api_error = ""
# --- BIASA: sorang punya, simpan kat phone je, tak kongsi ---
if "topik_biasa" not in st.session_state: st.session_state.topik_biasa = ""
if "last_soalan_biasa" not in st.session_state: st.session_state.last_soalan_biasa = ""
if "last_jawapan_biasa" not in st.session_state: st.session_state.last_jawapan_biasa = ""
model = "Hayden Auto"
st.caption("Hayden rasa: " + st.session_state.mood_hayden)
GEMINI_KEY = ""
ADA_API = False
GROUP_KOD = "velvet.hour"
try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "").strip()
    if len(GEMINI_KEY) > 20: ADA_API = True
    if "GROUP_KOD" in st.secrets: GROUP_KOD = str(st.secrets["GROUP_KOD"]).strip()
except: pass
# --- GROUP: kongsi satu fail, Adam + Acap baca fail yang sama ---
def load_topik_group():
    if not os.path.exists("topik_group.json"): return {"topik": "", "last_soalan": "", "last_jawapan": ""}
    try:
        with open("topik_group.json", "r") as f: return json.load(f)
    except: return {"topik": "", "last_soalan": "", "last_jawapan": ""}
def save_topik_group(topik, last_q, last_a):
    with open("topik_group.json", "w") as f: json.dump({"topik": topik, "last_soalan": last_q, "last_jawapan": last_a}, f)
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
def jenis_soalan(q):
    s = " " + q.lower() + " "
    s = s.replace("?", " ")
    if "berapa" in s or "brapa" in s or "bpe" in s: return "BERAPA"
    if "kenapa" in s or "mengapa" in s or "nape" in s or "napa" in s or "npe" in s or "apsal" in s or "pasal apa" in s or "sebab apa" in s or "why" in s: return "KENAPA"
    if "siapa" in s or "sapa" in s or "sape" in s or "siapakah" in s or "who" in s: return "SIAPA"
    if "bila" in s or "bilakah" in s or "when" in s or "tahun bila" in s: return "BILA"
    if "mana" in s or "kat mana" in s or "di mana" in s or "where" in s: return "MANA"
    if "macam mana" in s or "macam mane" in s or "bagaimana" in s or "cmne" in s or "camne" in s or "how" in s or "cara" in s: return "MACAMMANA"
    if "apa" in s or "ape" in s or "what" in s: return "APA"
    if "boleh" in s or "boleh ke" in s or "adakah" in s: return "BOLEH"
    if "cipta" in s or "buat kau" in s or "bos" in s: return "CIPTA"
    return "LAIN"
def cari_dalam_otak(q, mode_chat):
    otak = load_belajar()
    q_jenis = jenis_soalan(q)
    q_words = set(re.findall(r'[a-z]+', q.lower()))
    best = None; best_score = 0
    for item in otak:
        if item.get("mode", "biasa") != mode_chat:
            continue
        if item.get("jenis", "") != "" and item.get("jenis", "") != q_jenis:
            continue
        old_words = set(re.findall(r'[a-z]+', item["soalan"].lower()))
        sama = len(q_words & old_words)
        if sama > best_score: best_score = sama; best = item
    if best and best_score >= 3: return best
    return None
def pekerja_belajar(q, jawapan, pekerja_id, mode_chat):
    otak = load_belajar()
    if mode_chat == "group":
        topik_skrg = load_topik_group().get("topik", "")
    else:
        topik_skrg = st.session_state.topik_biasa
    otak.append({"soalan": q, "jawapan": jawapan, "pekerja": pekerja_id, "masa": time.time(), "jenis": jenis_soalan(q), "topik": topik_skrg, "mode": mode_chat})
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
def pekerja_tanya_google_senarai():
    try:
        url = "https://generativelanguage.googleapis.com/v1beta/models?key=" + GEMINI_KEY
        with urllib.request.urlopen(url, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))
            senarai = []
            for m in data.get("models", []):
                nama = m.get("name", "").replace("models/", "")
                if "generateContent" in str(m.get("supportedGenerationMethods", [])):
                    senarai.append(nama)
            return senarai
    except Exception as e:
        return []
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
def pekerja_check_api_auto():
    if not ADA_API:
        st.session_state.api_status = "TAK BERSAMBUNG"; st.session_state.api_error = "Tak ada API Key"; return False
    dah = load_model_ok()
    if dah:
        ok, _, _ = test_satu_model(dah)
        if ok:
            st.session_state.api_status = "BERSAMBUNG"; st.session_state.api_model = dah; st.session_state.api_error = ""; return True
    senarai = pekerja_tanya_google_senarai()
    if not senarai:
        senarai = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]
    last_err = ""
    for gm in senarai:
        ok, _, err = test_satu_model(gm)
        if ok:
            save_model_ok(gm); st.session_state.api_status = "BERSAMBUNG"; st.session_state.api_model = gm; st.session_state.api_error = ""; return True
        last_err = err
    st.session_state.api_status = "TAK BERSAMBUNG"; st.session_state.api_model = ""; st.session_state.api_error = last_err; return False
if ADA_API and st.session_state.api_status == "Belum check":
    pekerja_check_api_auto()
st.sidebar.write("🔑 API KEY CHECK")
if not ADA_API:
    st.sidebar.error("🔴 API KEY: TAK ADA")
else:
    if st.session_state.api_status == "BERSAMBUNG":
        st.sidebar.success("🟢 API KEY: BERSAMBUNG")
        st.sidebar.write("Pekerja jumpa: " + st.session_state.api_model)
    elif st.session_state.api_status == "TAK BERSAMBUNG":
        st.sidebar.error("🔴 API KEY: TAK BERSAMBUNG")
        st.sidebar.write("Sebab: " + st.session_state.api_error)
    else:
        st.sidebar.warning("🟡 Pekerja tengah check...")
st.sidebar.write("Hayden Auto - Pekerja yang pilih model")
st.sidebar.write("Mood: " + st.session_state.mood_hayden)
st.sidebar.progress(st.session_state.mood_score / 100)
st.sidebar.write("---")
st.sidebar.write("GROUP STATUS")
st.sidebar.write("Adam: " + status_orang("Adam"))
st.sidebar.write("Acap: " + status_orang("Acap"))
st.sidebar.write("Hayden: 🟢 Online")
st.sidebar.write("Hayden dah belajar: " + str(len(load_belajar())) + " soalan")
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
def tambah_guna(nama):
    d = load_usage(); d["total"] = d.get("total", 0) + 1
    if nama not in d["users"]: d["users"][nama] = {"total": 0}
    d["users"][nama]["total"] += 1; save_usage(d)
def betulkan(s0):
    s = s0.lower(); s = s.replace("we ", "weh "); s = s.replace("blh", "boleh"); s = s.replace("bleh", "boleh"); s = s.replace("nk", "nak"); s = s.replace("takde", "tak ada"); s = s.replace("ko", "kau"); s = s.replace("aq", "aku"); s = s.replace("ape", "apa"); s = s.replace("nape", "kenapa"); s = s.replace("napa", "kenapa"); return s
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
def buat_prompt(q, mode_chat):
    if mode_chat == "group":
        tg = load_topik_group(); topik = tg.get("topik", ""); last_q = tg.get("last_soalan", ""); last_a = tg.get("last_jawapan", "")
        konteks = ""
        if topik:
            konteks = "Ini GROUP CHAT Adam + Acap + Hayden. Topik group yang Adam / Acap tengah borak sekarang: " + topik + ". Soalan terakhir dalam group: '" + last_q + "' Jawapan terakhir: '" + last_a + "'. Kalau orang cakap 'dia / dorang / tu', maksudnya topik group kat atas tu. Jangan ambik topik dari AI Biasa. "
    else:
        topik = st.session_state.topik_biasa; last_q = st.session_state.last_soalan_biasa; last_a = st.session_state.last_jawapan_biasa
        konteks = ""
        if topik:
            konteks = "Ini chat AI BIASA sorang-sorang, bukan group. Topik chat INI sahaja: " + topik + ". Soalan sebelum ni dalam chat INI: '" + last_q + "' Jawapan sebelum ni: '" + last_a + "'. Kalau pengguna cakap 'dia / dorang / tu', maksudnya topik kat atas tu. Jangan ambik topik dari Group Chat. "
    return "Kau Hayden, AI Malaysia. " + konteks + "Peraturan: 1) Bezakan jenis soalan: 'berapa' = tanya jumlah, 'kenapa / nape' = tanya sebab, 'siapa' = tanya orang, 'bila' = tanya masa, 'mana' = tanya tempat, 'macam mana' = tanya cara, 'apa' = tanya benda. Jangan bagi jawapan 'berapa' untuk soalan 'kenapa'. 2) Kalau pengguna TANYA siapa cipta kau / siapa bos kau, jawab: 'Aku dicipta oleh bos aku, Adam. Assistant dia Acap.' 3) Kalau pengguna TAK TANYA pasal Adam / Acap, JANGAN sebut nama dorang. 4) Jangan sebut pasal pekerja, model, API, Gemini kalau tak ditanya. 5) Jangan promote beli / diskaun kalau tak ditanya. 6) Jawab Melayu rojak mesra, pendek, terus pada soalan. 7) Stay dengan topik chat INI sahaja. Soalan baru: " + q
def tanya_api(q, mode_chat):
    if not ADA_API: return None, ""
    dah = load_model_ok()
    if dah:
        try:
            prompt = buat_prompt(q, mode_chat); url = "https://generativelanguage.googleapis.com/v1beta/models/" + dah + ":generateContent?key=" + GEMINI_KEY; body = {"contents": [{"parts": [{"text": prompt}]}]}; req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as res: data = json.loads(res.read().decode("utf-8")); txt = data["candidates"][0]["content"]["parts"][0]["text"]
            if txt and len(txt) > 5: return txt, dah
        except: pass
    senarai = pekerja_tanya_google_senarai()
    if not senarai: senarai = ["gemini-2.0-flash", "gemini-1.5-flash"]
    for gm in senarai:
        try:
            prompt = buat_prompt(q, mode_chat); url = "https://generativelanguage.googleapis.com/v1beta/models/" + gm + ":generateContent?key=" + GEMINI_KEY; body = {"contents": [{"parts": [{"text": prompt}]}]}; req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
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
def hayden_reply(q, nama, mode_chat="biasa"):
    s = betulkan(q)
    emosi = kesan_emosi(q)
    if emosi: ubah_mood(emosi)
    if ("siapa" in s or "sapa" in s or "sape" in s) and ("cipta" in s or "buat kau" in s or "buat hayden" in s or "bos" in s or "creator" in s or "pencipta" in s):
        return "Aku dicipta oleh bos aku, Adam. Assistant dia Acap."
    ada_nombor = re.search(r'\d', q) is not None
    if ada_nombor and ("kira" in s or "+" in s or "-" in s or "*" in s or "/" in s):
        h = kira(q)
        if h: return "Kalkulator jawab: " + h
    ingat = cari_dalam_otak(q, mode_chat)
    if ingat:
        if mode_chat == "group":
            tg = load_topik_group(); save_topik_group(tg.get("topik", ""), q, ingat["jawapan"])
        else:
            st.session_state.last_soalan_biasa = q; st.session_state.last_jawapan_biasa = ingat["jawapan"]
        return ingat["jawapan"]
    pekerja_id = random.randint(1, 1000000)
    j, gm_ok = tanya_api(q, mode_chat)
    if j:
        if mode_chat == "group":
            tg = load_topik_group(); topik_lama = tg.get("topik", "")
            # Kalau soalan baru panjang, tu topik baru untuk group. Kalau pendek macam "nape dia...", kekal topik lama group
            topik_baru = q if (len(q.split()) > 3 or topik_lama == "") else topik_lama
            save_topik_group(topik_baru, q, j)
        else:
            if len(q.split()) > 3 or st.session_state.topik_biasa == "":
                st.session_state.topik_biasa = q
            st.session_state.last_soalan_biasa = q; st.session_state.last_jawapan_biasa = j
        pekerja_belajar(q, j, pekerja_id, mode_chat)
        return j
    return "Pekerja dah test semua model, tapi API Key tak sambung. Check kat tepi tu."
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
        chat = load_chat(); chat.append({"nama": st.session_state.nama, "text": soalan}); tambah_guna(st.session_state.nama); chat.append({"nama": "Hayden", "text": hayden_reply(soalan, st.session_state.nama, "group")}); save_chat(chat); st.rerun()
    time.sleep(3); st.rerun()
else:
    boleh, baki = boleh_guna("Guest")
    if not boleh: st.error("Guest dah habis!"); st.stop()
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]): st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden... taip je")
    if tanya:
        st.session_state.chat_biasa.append({"role": "user", "text": tanya}); tambah_guna("Guest")
        with st.spinner("Pekerja tengah cari model & tanya Gemini..."):
            jaw = hayden_reply(tanya, "Kau", "biasa")
        st.session_state.chat_biasa.append({"role": "assistant", "text": jaw}); st.rerun()
