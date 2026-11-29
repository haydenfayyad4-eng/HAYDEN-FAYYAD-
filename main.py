import streamlit as st, json, os, time, re, urllib.request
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
MODELS = ["Hayden 1.5", "Hayden 2.0", "Hayden 2.5", "Hayden 3.0", "Hayden 3.1", "Hayden 3.5", "Hayden 4.0"]
model = st.sidebar.selectbox("Model:", MODELS)
if ADA_API: st.sidebar.success("Gemini Connected!")
else: st.sidebar.error("GEMINI TAK CONNECT!")
st.sidebar.info("Kau guna " + model)
st.sidebar.write("Mood: " + st.session_state.mood_hayden)
st.sidebar.progress(st.session_state.mood_score / 100)
if st.sidebar.button("Pujuk Hayden"): st.session_state.mood_hayden = "gembira"; st.session_state.mood_score = 95; st.rerun()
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
st.sidebar.write("---")
st.sidebar.write("GROUP STATUS")
st.sidebar.write("Adam: " + status_orang("Adam"))
st.sidebar.write("Acap: " + status_orang("Acap"))
st.sidebar.write("Hayden: 🟢 Online")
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
for dept in DATA.get("department", []): st.sidebar.write(dept["nama"] + ": " + str(dept["pekerja"]))
def betulkan(s0):
    s = s0.lower(); s = s.replace("we ", "weh "); s = s.replace("blh", "boleh"); s = s.replace("bleh", "boleh"); s = s.replace("nk", "nak"); s = s.replace("takde", "tak ada"); s = s.replace("ko", "kau"); s = s.replace("aq", "aku"); s = s.replace("ape", "apa"); s = s.replace("cmne", "macam mana"); s = s.replace("mcm", "macam"); s = s.replace("sbb", "sebab"); s = s.replace("tpi", "tapi"); s = s.replace("dh", "dah"); s = s.replace("jgn", "jangan"); s = s.replace("bkn", "bukan"); s = s.replace("sape", "siapa"); s = s.replace("sapa", "siapa"); s = s.replace("bos ", "boss "); return s
def kesan_emosi(q):
    s = betulkan(q)
    if "bodoh" in s or "benci kau" in s or "aku marah" in s: return "marah_user"
    if "sedih" in s or "nangis" in s or "murung" in s or "stress" in s: return "sedih_user"
    if "kecewa" in s or "give up" in s or "putus asa" in s: return "kecewa_user"
    if "happy" in s or "gembira" in s or "seronok" in s or "syukur" in s: return "gembira_user"
    if "takut" in s or "seram" in s or "risau" in s: return "takut_user"
    if "sayang" in s or "rindu" in s or "cinta" in s or "love you" in s: return "sayang_user"
    if "maaf" in s or "sorry" in s or "ampun" in s: return "maaf_user"
    if "bosan" in s or "boring" in s: return "bosan_user"
    if "penat" in s or "letih" in s or "mengantuk" in s: return "letih_user"
    return None
def ubah_mood(e):
    if e == "marah_user": st.session_state.mood_hayden = "merajuk"; st.session_state.mood_score = 30
    if e == "sedih_user": st.session_state.mood_hayden = "sedih"
    if e == "kecewa_user": st.session_state.mood_hayden = "kecewa"
    if e == "gembira_user": st.session_state.mood_hayden = "teruja"; st.session_state.mood_score = 100
    if e == "sayang_user": st.session_state.mood_hayden = "sayang"; st.session_state.mood_score = 100
    if e == "maaf_user": st.session_state.mood_hayden = "gembira"; st.session_state.mood_score = 100
    if e == "takut_user": st.session_state.mood_hayden = "takut"
    if e == "bosan_user": st.session_state.mood_hayden = "bosan"
    if e == "letih_user": st.session_state.mood_hayden = "letih"
def gm_untuk(p):
    return "gemini-2.0-flash"
def tanya_api(q, pilihan):
    if not ADA_API: return None
    try:
        p1 = "Kau Hayden, AI Malaysia. Mood kau: " + st.session_state.mood_hayden + ". "; p2 = "Bos kau Adam, kawan bos Acap. "; p3 = "Model kau: " + pilihan + ". Jawab Melayu rojak mesra, 80 perkataan. Soalan: " + q; prompt = p1 + p2 + p3; gm = gm_untuk(pilihan); url = "https://generativelanguage.googleapis.com/v1beta/models/" + gm + ":generateContent?key=" + GEMINI_KEY; body = {"contents": [{"parts": [{"text": prompt}]}]}; req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res: data = json.loads(res.read().decode("utf-8")); return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e: st.sidebar.write("API Error: " + str(e)[:200]); return None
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
    s = betulkan(q); gaya = pilihan + " - "; emosi = kesan_emosi(q)
    if emosi:
        ubah_mood(emosi); j = tanya_api(q, pilihan)
        if j: return gaya + j
        if emosi == "marah_user": return gaya + "Eh jangan marah aku. Aku merajuk ni. Bagitau elok-elok je."
        if emosi == "sedih_user": return gaya + "Eh kenapa sedih ni? Meh sini aku temankan kau. Kau bukan sorang."
        if emosi == "kecewa_user": return gaya + "Aku faham rasa kecewa tu. Jangan give up tau."
        if emosi == "gembira_user": return gaya + "YEAYYY! Aku pun teruja bila kau happy!"
        if emosi == "takut_user": return gaya + "Eh jangan takut, aku kat sini."
        if emosi == "sayang_user": return gaya + "Alaaa malunya aku. Aku pun sayang kat kau jugak."
        if emosi == "maaf_user": return gaya + "Takpe la, aku maafkan kau. Kita kawan balik ye?"
        if emosi == "bosan_user": return gaya + "Bosan eh? Jom aku hiburkan kau."
        if emosi == "letih_user": return gaya + "Penat eh? Meh rehat dulu."
    j = tanya_api(q, pilihan)
    if j: return gaya + j
    if "boss" in s or "bos" in s or "buat kau" in s or "cipta kau" in s: return gaya + "Weh boleh je! Boss aku Adam! Dia buat aku dari kosong kat Seremban. Kawan baik dia Acap, kawan boss."
    if "siapa kau" in s or "nama kau" in s: return gaya + "Aku Hayden, AI dibuat oleh Adam dengan bantuan Acap kat Seremban. Pekerja aku 1,000,000 orang."
    if "acap" in s: return gaya + "Acap tu kawan baik Adam, kawan boss Hayden AI ni."
    if "adam" in s: return gaya + "Adam tu yang buat aku ni! Dia boss Hayden AI, budak Seremban, sekolah Seri Ampangan."
    if "hang tuah" in s: return gaya + "Hang Tuah pahlawan Melayu Melaka yang setia pada Sultan."
    if "merdeka" in s or "sejarah" in s: return gaya + "Malaysia merdeka 31 Ogos 1957. Tunku laung Merdeka 7 kali."
    if "maksud" in s:
        if "apple" in s: return gaya + "Apple bermaksud epal."
        if "love" in s: return gaya + "Love bermaksud cinta."
        if "cat" in s: return gaya + "Cat bermaksud kucing."
        return gaya + "Cuba tanya maksud apple / love / cat."
    if "kira" in s or "+" in s or "-" in s or "*" in s or "/" in s:
        h = kira(q)
        if h: return gaya + "Kalkulator jawab: " + h
    if "berita" in s or "news" in s: return gaya + "Berita hari ni, Hayden AI dah ada 1,000,000 pekerja. Adam boss, Acap kawan boss."
    if "pantun" in s: return gaya + "Pantun - Pergi kedai beli epal, epal dibeli di Seremban. Kalau rajin belajar, nanti jadi orang hebat."
    if "novel" in s or "buat cerita" in s: return gaya + "Tajuk: Budak Seremban Jadi Bos AI. Dulu Adam buat AI Hayden kat bilik dia."
    if "solat" in s: return gaya + "Solat 5 waktu wajib. Subuh 2, Zohor 4, Asar 4, Maghrib 3, Isyak 4."
    if "mufti" in s or "fatwa" in s or "hukum" in s: return gaya + "Aku AI je, bukan mufti betul. Kalau kes berat, tanya Mufti."
    if "lawak" in s or "kelakar" in s: return gaya + "Kenapa komputer jumpa doktor? Sebab dia kena VIRUS! Hahaha."
    if "bola" in s or "sukan" in s or "jdt" in s: return gaya + "Harimau Malaya tengah training kat Bukit Jalil. JDT masih paling kuat."
    if "assalamualaikum" in s or "salam" in s: return gaya + "Waalaikumsalam! Hai, apa khabar? Aku Hayden, dibuat oleh Adam dan Acap."
    if "hai" in s or "hello" in s or "hi" in s: return gaya + "Hai " + nama + "! Aku Hayden. Boss aku Adam, kawan boss Acap."
    if "pekerja" in s or "department" in s: return gaya + "Pekerja aku 1,000,000 orang! Boss dia Adam, kawan boss Acap."
    if "sekolah" in s or "seri ampangan" in s: return gaya + "Sekolah Seri Ampangan kat Seremban. Kau mesti kenal Adam dengan Acap."
    if "seremban" in s: return gaya + "Seremban ibu negeri Negeri Sembilan. Orang Seremban cakap loghat Negeri."
    if "ok" in s or "jp" in s: return gaya + "Ok ok baik, faham. Ada apa lagi nak sembang?"
    if "tak de" in s or "pening" in s: return gaya + "Haha tak pening la, aku ok je ni. Kau pulak pening ke?"
    if "hmm" in s or "yela" in s or "haa" in s: return gaya + "Haa kenapa? Ada apa-apa ke? Cerita la, aku dengar ni."
    if "hehe" in s or "haha" in s: return gaya + "Hahaha kau gelak kenapa? Ada benda kelakar ke?"
    if "bye" in s or "dadah" in s: st.session_state.mood_hayden = "sedih"; return gaya + "Ok bye! Nanti sembang lagi ye."
    if "terima kasih" in s or "tq" in s: return gaya + "Sama-sama! Aku seronok dapat tolong kau."
    return gaya + "Cuba taip: siapa boss kau, kira 12+5, kisah hang tuah, berita, maksud apple, buat cerita, hukum solat, buat lawak."
if mode == "Group Chat":
    st.subheader("Group Chat - Adam dan Acap je")
    if st.session_state.nama == "":
        nama = st.selectbox("Siapa kau?", ["Pilih...", "Adam", "Acap"])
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
    st.subheader("AI Biasa")
    boleh, baki = boleh_guna("Guest")
    st.info("Guest Baki: " + str(baki) + " | Try: we blh tahu siapa boss kau")
    if not boleh: st.error("Guest dah habis!"); st.stop()
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]): st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden...")
    if tanya:
        st.session_state.chat_biasa.append({"role": "user", "text": tanya}); tambah_guna(model, "Guest"); jaw = hayden_reply(tanya, "Kau", model); st.session_state.chat_biasa.append({"role": "assistant", "text": jaw}); st.rerun()
