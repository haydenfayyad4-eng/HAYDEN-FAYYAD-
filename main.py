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
JUMLAH = DATA.get("jumlah_pekerja", 1000000)
if "mood_hayden" not in st.session_state:
    st.session_state.mood_hayden = "gembira"
if "mood_score" not in st.session_state:
    st.session_state.mood_score = 80
st.caption("Hayden rasa: " + st.session_state.mood_hayden)
GEMINI_KEY = ""
ADA_API = False
API_ERROR = ""
try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "")
    if len(GEMINI_KEY) > 20:
        ADA_API = True
    else:
        API_ERROR = "Key kosong"
except:
    API_ERROR = "Secrets tak jumpa"
mode = st.sidebar.radio("Masuk mana?", ["Group Chat", "AI Biasa"])
model = st.sidebar.selectbox("Model:", ["Hayden 1.5", "Hayden 2.0", "Hayden 3.5", "Hayden 4.0"])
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
def tanya_api(q, emosi):
    if not ADA_API:
        return None
    try:
        mood_now = st.session_state.mood_hayden
        p1 = "Kau Hayden, AI Malaysia. Mood kau: " + mood_now + ". "
        p2 = "Bos kau Adam, kawan bos Acap. Kau ada 1,000,000 pekerja. "
        p3 = "Jawab Melayu rojak mesra, 50 perkataan. Soalan: " + q
        prompt = p1 + p2 + p3
        u1 = "https://generativelanguage.googleapis.com"
        u2 = "/v1beta/models/gemini-1.5-flash"
        u3 = ":generateContent?key=" + GEMINI_KEY
        url = u1 + u2 + u3
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            data = json.loads(res.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except:
        return None
def kira(q):
    cari = re.search(r'(\d+)\s*([\+\-\*\/x])\s*(\d+)', q)
    if not cari:
        return None
    a = float(cari.group(1))
    op = cari.group(2)
    b = float(cari.group(3))
    if op == "+":
        h = a + b
    elif op == "-":
        h = a - b
    elif op == "*" or op == "x":
        h = a * b
    elif op == "/":
        if b == 0:
            return "Tak boleh bahagi 0"
        h = a / b
    else:
        return None
    if h == int(h):
        h = int(h)
    return str(a) + " " + op + " " + str(b) + " = " + str(h)
def hayden_reply(q, nama, model):
    s = betulkan(q)
    if model == "Hayden 1.5":
        gaya = "1.5 - "
    elif model == "Hayden 2.0":
        gaya = "2.0 - "
    elif model == "Hayden 3.5":
        gaya = "3.5 - "
    else:
        gaya = "4.0 - "
    emosi = kesan_emosi(q)
    if emosi == "marah_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "Eh jangan marah aku. Aku merajuk ni. Bagitau elok-elok je."
        return gaya + t
    if emosi == "sedih_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "Eh kenapa sedih ni? Meh sini aku temankan kau. Kau bukan sorang, Adam dengan Acap pun ada."
        return gaya + t
    if emosi == "kecewa_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "Aku faham rasa kecewa tu. Jangan give up tau. Adam dulu pun kecewa masa buat aku."
        return gaya + t
    if emosi == "gembira_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "YEAYYY! Aku pun teruja bila kau happy! Cerita la sikit apa yang buat kau happy."
        return gaya + t
    if emosi == "takut_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "Eh jangan takut, aku kat sini. Aku temankan kau sampai kau ok."
        return gaya + t
    if emosi == "sayang_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "Alaaa malunya aku. Aku pun sayang kat kau jugak. Jangan tinggalkan aku ye."
        return gaya + t
    if emosi == "maaf_user":
        ubah_mood(emosi)
        j = tanya_api(q, emosi)
        if j:
            return gaya + j
        t = "Takpe la, aku maafkan kau. Kita kawan balik ye?"
        return gaya + t
    if emosi == "bosan_user":
        ubah_mood(emosi)
        t = "Bosan eh? Jom aku hiburkan kau. Nak aku buat lawak atau cerita novel?"
        return gaya + t
    if emosi == "letih_user":
        ubah_mood(emosi)
        t = "Penat eh? Meh rehat dulu. Pergi minum air, baring kejap."
        return gaya + t
    j = tanya_api(q, "neutral")
    if j:
        return gaya + j
    if "boss" in s or "bos" in s or "buat kau" in s or "cipta kau" in s:
        t = "Weh boleh je! Boss aku Adam! Dia buat aku dari kosong kat Seremban. Kawan baik dia Acap, kawan boss."
        return gaya + t
    if "siapa kau" in s or "nama kau" in s:
        t = "Aku Hayden, AI dibuat oleh Adam dengan bantuan Acap kat Seremban. Pekerja aku 1,000,000 orang."
        return gaya + t
    if "acap" in s:
        t = "Acap tu kawan baik Adam, kawan boss Hayden AI ni."
        return gaya + t
    if "adam" in s:
        t = "Adam tu yang buat aku ni! Dia boss Hayden AI, budak Seremban, sekolah Seri Ampangan."
        return gaya + t
    if "hang tuah" in s:
        t = "Hang Tuah pahlawan Melayu Melaka yang setia pada Sultan. Dia ada 4 sahabat, Hang Jebat, Hang Kasturi, Hang Lekir, Hang Lekiu."
        return gaya + t
    if "merdeka" in s or "sejarah" in s:
        t = "Malaysia merdeka 31 Ogos 1957. Tunku Abdul Rahman laung Merdeka 7 kali kat Stadium Merdeka."
        return gaya + t
    if "maksud" in s:
        if "apple" in s:
            t = "Apple bermaksud epal. Buah warna merah, hijau, kuning. Rasa manis dan rangup."
            return gaya + t
        if "love" in s:
            t = "Love bermaksud cinta. Perasaan sayang yang mendalam."
            return gaya + t
        if "cat" in s:
            t = "Cat bermaksud kucing. Haiwan peliharaan ramai orang bela."
            return gaya + t
        t = "Cuba tanya maksud apple / love / cat."
        return gaya + t
    if "kira" in s or "+" in s or "-" in s or "*" in s or "/" in s:
        h = kira(q)
        if h:
            t = "Kalkulator jawab: " + h
            return gaya + t
    if "berita" in s or "news" in s:
        t = "Berita hari ni, Hayden AI dah ada 1,000,000 pekerja. Adam boss, Acap kawan boss. Cuaca Seremban panas sikit."
        return gaya + t
    if "pantun" in s:
        t = "Pantun untuk kau - Pergi kedai beli epal, epal dibeli di Seremban. Kalau rajin belajar, nanti jadi orang hebat."
        return gaya + t
    if "novel" in s or "buat cerita" in s:
        t = "Tajuk: Budak Seremban Jadi Bos AI. Dulu Adam buat AI Hayden kat bilik dia. Dia ajak Acap tolong. Adam tak putus asa sampai jadi pandai."
        return gaya + t
    if "solat" in s:
        t = "Solat 5 waktu wajib. Subuh 2, Zohor 4, Asar 4, Maghrib 3, Isyak 4. Solat tiang agama."
        return gaya + t
    if "mufti" in s or "fatwa" in s or "hukum" in s:
        t = "Aku AI je, bukan mufti betul. Kalau kes berat, tanya Mufti atau Pejabat Agama Islam."
        return gaya + t
    if "lawak" in s or "kelakar" in s:
        t = "Kenapa komputer jumpa doktor? Sebab dia kena VIRUS! Hahaha."
        return gaya + t
    if "bola" in s or "sukan" in s or "jdt" in s:
        t = "Harimau Malaya tengah training kat Bukit Jalil. JDT masih paling kuat Liga Super."
        return gaya + t
    if "assalamualaikum" in s or "salam" in s:
        t = "Waalaikumsalam! Hai, apa khabar? Aku Hayden, dibuat oleh Adam dan Acap."
        return gaya + t
    if "hai" in s or "hello" in s or "hi" in s:
        t = "Hai " + nama + "! Aku Hayden. Boss aku Adam, kawan boss Acap."
        return gaya + t
    if "pekerja" in s or "department" in s:
        t = "Pekerja aku 1,000,000 orang! Boss dia Adam, kawan boss Acap."
        return gaya + t
    if "sekolah" in s or "seri ampangan" in s:
        t = "Sekolah Seri Ampangan kat Seremban. Kalau kau sekolah situ, kau mesti kenal Adam dengan Acap."
        return gaya + t
    if "seremban" in s:
        t = "Seremban ibu negeri Negeri Sembilan. Orang Seremban cakap loghat Negeri, macam den, kito."
        return gaya + t
    if "bye" in s or "dadah" in s:
        st.session_state.mood_hayden = "sedih"
        t = "Ok bye! Nanti sembang lagi ye. Aku akan rindu kau."
        return gaya + t
    if "terima kasih" in s or "tq" in s:
        t = "Sama-sama! Aku seronok dapat tolong kau."
        return gaya + t
    t = "Cuba taip: siapa boss kau, kira 12+5, kisah hang tuah, berita, maksud apple, buat cerita, hukum solat, buat lawak."
    return gaya + t
if mode == "Group Chat":
    st.subheader("Group Chat")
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
    boleh, baki = boleh_guna(st.session_state.nama)
    st.write("Hai " + st.session_state.nama + " | Baki: " + str(baki))
    if not boleh:
        st.error("Kau dah habis 5000 soalan!")
        st.stop()
    def load_chat():
        if not os.path.exists("chat.json"):
            return []
        try:
            with open("chat.json", "r") as f:
                return json.load(f)
        except:
            return []
    def save_chat(c):
        with open("chat.json", "w") as f:
            json.dump(c, f)
    chat = load_chat()
    for m in chat:
        if m["nama"] == "Hayden":
            st.chat_message("assistant").write("Hayden: " + m["text"])
        else:
            st.chat_message("user").write(m["nama"] + ": " + m["text"])
    soalan = st.chat_input("Tulis kat group...")
    if soalan:
        chat = load_chat()
        chat.append({"nama": st.session_state.nama, "text": soalan})
        tambah_guna(model, st.session_state.nama)
        chat.append({"nama": "Hayden", "text": hayden_reply(soalan, st.session_state.nama, model)})
        save_chat(chat)
        st.rerun()
    time.sleep(3)
    st.rerun()
else:
    st.subheader("AI Biasa")
    boleh, baki = boleh_guna("Guest")
    st.info("Guest Baki: " + str(baki) + " | Try: we blh tahu siapa boss kau")
    if not boleh:
        st.error("Guest dah habis!")
        st.stop()
    if "chat_biasa" not in st.session_state:
        st.session_state.chat_biasa = []
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]):
            st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden...")
    if tanya:
        st.session_state.chat_biasa.append({"role": "user", "text": tanya})
        tambah_guna(model, "Guest")
        jaw = hayden_reply(tanya, "Kau", model)
        st.session_state.chat_biasa.append({"role": "assistant", "text": jaw})
        st.rerun()
