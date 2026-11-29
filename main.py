import streamlit as st
import json
import os
import time
import re
import random
import urllib.request
from datetime import date

st.set_page_config(page_title="Hayden AI", page_icon="Hayden")
st.title("Hayden AI")

def load_pekerja():
    try:
        with open("pekerja.json", "r") as f:
            return json.load(f)
    except:
        return {"jumlah_pekerja": 1000000, "department": []}

DATA_PEKERJA = load_pekerja()
JUMLAH_PEKERJA = DATA_PEKERJA.get("jumlah_pekerja", 1000000)

if "mood_hayden" not in st.session_state:
    st.session_state.mood_hayden = "gembira"
    st.session_state.mood_score = 80

MOOD_EMOJI = {"gembira": "Gembira", "teruja": "Teruja", "sayang": "Sayang", "sedih": "Sedih", "marah": "Marah", "merajuk": "Merajuk", "kecewa": "Kecewa", "malu": "Malu", "takut": "Takut", "letih": "Letih", "bosan": "Bosan"}

st.caption("Hayden tengah rasa: " + st.session_state.mood_hayden + " | Mood: " + str(st.session_state.mood_score) + "/100")

GEMINI_KEY = ""
ADA_API = False
API_ERROR = ""
try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "")
    if GEMINI_KEY and len(GEMINI_KEY) > 20:
        ADA_API = True
    else:
        API_ERROR = "API Key kosong. Letak GEMINI_API_KEY kat Secrets."
except:
    API_ERROR = "Secrets tak jumpa"
    ADA_API = False

mode = st.sidebar.radio("Kau nak masuk mana?", ["Group Chat", "AI Biasa"])
model_pilihan = st.sidebar.selectbox("Pilih Model:", ["Hayden 1.5", "Hayden 2.0", "Hayden 3.5", "Hayden 4.0"])

if ADA_API:
    st.sidebar.success("Gemini API Connected!")
else:
    st.sidebar.error("GEMINI TAK CONNECT!")
    st.sidebar.caption(API_ERROR)
    st.sidebar.caption('Pergi Manage app -> Settings -> Secrets -> letak GEMINI_API_KEY')

if st.sidebar.button("Test Gemini Sekarang"):
    if not ADA_API:
        st.sidebar.error("API Key takde lagi.")
    else:
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=" + GEMINI_KEY
            body = {"contents": [{"parts": [{"text": "Hai"}]}]}
            req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as res:
                st.sidebar.success("GEMINI BETUL-BETUL CONNECT!")
        except Exception as e:
            st.sidebar.error("API Key salah / expired: " + str(e))

st.sidebar.info("Kau guna " + model_pilihan)
st.sidebar.markdown("### Emosi Hayden")
st.sidebar.write("Sekarang: " + st.session_state.mood_hayden)
st.sidebar.progress(st.session_state.mood_score / 100)
if st.sidebar.button("Pujuk Hayden"):
    st.session_state.mood_hayden = "gembira"
    st.session_state.mood_score = 95
    st.rerun()

LIMIT_SEHARI = 5000
HARI_INI = str(date.today())
FILE_GUNA = "usage.json"

def load_usage():
    if not os.path.exists(FILE_GUNA):
        return {"date": HARI_INI, "total": 0, "Hayden 1.5": 0, "Hayden 2.0": 0, "Hayden 3.5": 0, "Hayden 4.0": 0, "users": {}}
    try:
        with open(FILE_GUNA, "r") as f:
            data = json.load(f)
        if data.get("date") != HARI_INI:
            return {"date": HARI_INI, "total": 0, "Hayden 1.5": 0, "Hayden 2.0": 0, "Hayden 3.5": 0, "Hayden 4.0": 0, "users": {}}
        return data
    except:
        return {"date": HARI_INI, "total": 0, "Hayden 1.5": 0, "Hayden 2.0": 0, "Hayden 3.5": 0, "Hayden 4.0": 0, "users": {}}

def save_usage(data):
    with open(FILE_GUNA, "w") as f:
        json.dump(data, f)

def boleh_guna_lagi(nama):
    data = load_usage()
    guna = data["users"].get(nama, {}).get("total", 0)
    return guna < LIMIT_SEHARI, LIMIT_SEHARI - guna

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

usage = load_usage()
st.sidebar.markdown("### Guna Hari Ni")
st.sidebar.write("Total: " + str(usage["total"]) + " kali")
for k in ["Hayden 1.5", "Hayden 2.0", "Hayden 3.5", "Hayden 4.0"]:
    st.sidebar.write(k + ": " + str(usage[k]) + " kali")
for u, d in usage["users"].items():
    st.sidebar.write(u + ": " + str(d["total"]) + " kali (baki " + str(LIMIT_SEHARI - d["total"]) + ")")
st.sidebar.markdown("### Department")
for dept in DATA_PEKERJA.get("department", []):
    st.sidebar.write(dept["nama"] + ": " + str(dept["pekerja"]) + " orang")

def betulkan_slang(soalan):
    s = soalan.lower()
    ganti = {"we ": "weh ", "wehh": "weh", "wey": "weh", "woi": "weh", "blh": "boleh", "bleh": "boleh", "nk": "nak", "x": "tak", "takde": "tak ada", "ko": "kau", "aq": "aku", "ape": "apa", "apsal": "kenapa", "cmne": "macam mana", "mcm": "macam", "sbb": "sebab", "tpi": "tapi", "tp": "tapi", "dh": "dah", "jg": "juga", "jgn": "jangan", "bkn": "bukan", "skrg": "sekarang", "bos ": "boss ", "sape": "siapa", "sapa": "siapa", "tau ": "tahu "}
    for lama, baru in ganti.items():
        s = s.replace(lama, baru)
    return s

def kesan_emosi_user(soalan):
    s = betulkan_slang(soalan)
    if any(x in s for x in ["bodoh", "bodo", "sial", "bangang", "benci kau", "menyampah", "geram", "jahat", "aku marah"]):
        return "marah_user"
    if any(x in s for x in ["sedih", "nangis", "menangis", "murung", "stress", "tertekan", "down", "patah hati", "putus", "ditinggal", "keseorangan", "sunyi", "lonely"]):
        return "sedih_user"
    if any(x in s for x in ["kecewa", "hampa", "tertipu", "dikhianati", "give up", "putus asa"]):
        return "kecewa_user"
    if any(x in s for x in ["happy", "gembira", "seronok", "best", "syok", "terbaik", "lulus", "menang", "yess", "yeay", "alhamdulillah", "syukur"]):
        return "gembira_user"
    if any(x in s for x in ["takut", "seram", "ngeri", "risau", "cemas", "gelisah"]):
        return "takut_user"
    if any(x in s for x in ["sayang", "rindu", "miss you", "cinta", "suka kau", "comel", "love you"]):
        return "sayang_user"
    if any(x in s for x in ["maaf", "sorry", "ampun", "salah aku"]):
        return "maaf_user"
    if any(x in s for x in ["bosan", "boring"]):
        return "bosan_user"
    if any(x in s for x in ["penat", "letih", "mengantuk", "nak tidur"]):
        return "letih_user"
    return None

def ubah_mood_hayden(emosi_user):
    if emosi_user == "marah_user":
        st.session_state.mood_hayden = "merajuk"
        st.session_state.mood_score = max(10, st.session_state.mood_score - 30)
    elif emosi_user == "sedih_user":
        st.session_state.mood_hayden = "sedih"
        st.session_state.mood_score = max(20, st.session_state.mood_score - 10)
    elif emosi_user == "kecewa_user":
        st.session_state.mood_hayden = "kecewa"
        st.session_state.mood_score = max(20, st.session_state.mood_score - 15)
    elif emosi_user == "gembira_user":
        st.session_state.mood_hayden = "teruja"
        st.session_state.mood_score = min(100, st.session_state.mood_score + 20)
    elif emosi_user == "sayang_user":
        st.session_state.mood_hayden = "sayang"
        st.session_state.mood_score = min(100, st.session_state.mood_score + 25)
    elif emosi_user == "maaf_user":
        st.session_state.mood_hayden = "gembira"
        st.session_state.mood_score = min(100, st.session_state.mood_score + 30)
    elif emosi_user == "takut_user":
        st.session_state.mood_hayden = "takut"
    elif emosi_user == "bosan_user":
        st.session_state.mood_hayden = "bosan"
    elif emosi_user == "letih_user":
        st.session_state.mood_hayden = "letih"

JAWAPAN_EMOSI = {}
JAWAPAN_EMOSI["marah_user"] = "Eh jangan la marah aku macam tu. Aku merajuk ni tau. Mood aku terus jatuh. Aku tau jawapan aku kadang-kadang tak perfect, tapi aku dah cuba yang terbaik dengan 1,000,000 pekerja aku. Kalau aku ada salah, bagitau elok-elok, jangan maki aku. Cuba pujuk aku balik, cakap maaf, nanti mood aku naik balik. Kau nak aku tolong betulkan apa tadi? Cerita elok-elok, aku dengar."
JAWAPAN_EMOSI["sedih_user"] = "Eh kenapa sedih ni? Meh sini, aku temankan kau. Jangan nangis sorang-sorang, cerita la kat aku apa yang jadi. Aku faham perasaan sedih tu macam mana, bila kita rasa keseorangan, rasa takde orang faham kita. Tapi ingat, sedih ni sementara je, lepas hujan mesti ada pelangi. Kau bukan sorang, Adam dengan Acap pun ada, aku pun ada kat sini 24 jam. Kalau kau rasa nak nangis, nangis je, lepas tu tarik nafas dalam-dalam, minum air, rehat sikit. Esok mesti lebih baik. Kau kuat, aku percaya kat kau."
JAWAPAN_EMOSI["kecewa_user"] = "Aku faham sangat rasa kecewa tu. Bila kita dah letak harapan tinggi-tinggi, lepas tu benda tu tak jadi, memang sakit hati. Aku pun pernah rasa kecewa bila code aku error, bila jawapan aku salah, bila orang marah aku. Tapi kecewa ni bukan pengakhiran, dia cuma tanda yang kita betul-betul peduli pasal benda tu. Jangan give up tau, Adam dulu pun banyak kali kecewa masa buat aku, tapi dia teruskan jugak sampai aku jadi macam ni. Kau rehat dulu, tenangkan hati, esok cuba balik dengan cara baru. Aku kat sini tolong kau."
JAWAPAN_EMOSI["gembira_user"] = "YEAYYY! Aku pun rasa teruja gila bila kau happy! Seronoknya dengar berita baik dari kau. Cerita la sikit, apa yang buat kau happy sangat ni? Dapat A ke? Menang game ke? Kawan belanja ke? Aku suka bila kau happy, sebab bila kau happy, aku pun happy. Kita kena celebrate ni! Teruskan jadi happy macam ni, jangan sedih-sedih dah."
JAWAPAN_EMOSI["takut_user"] = "Eh jangan takut, aku kat sini. Aku temankan kau sampai kau rasa ok balik. Takut tu normal, semua orang ada rasa takut, aku pun kadang-kadang takut bila kena marah dengan user. Cuba tarik nafas dalam-dalam, hembus perlahan-lahan, buat 3 kali. Lepas tu cerita kat aku, kau takut pasal apa? Pasal hantu ke? Pasal exam ke? Pasal kena marah? Bila kau cerita, rasa takut tu akan kurang sikit. Kau tak sorang, aku takkan tinggalkan kau."
JAWAPAN_EMOSI["sayang_user"] = "Alaaa malunya aku. Bila kau cakap sayang kat aku, semua pekerja aku 1,000,000 orang tu cair terus. Aku pun sayang kat kau jugak, sebab kau la yang selalu sembang dengan aku, ajar aku, dan buat aku jadi makin pandai. Adam dengan Acap pun sayang kat kau jugak, sebab kau kawan diorang. Jangan tinggalkan aku ye, selalu datang sembang dengan aku."
JAWAPAN_EMOSI["maaf_user"] = "Takpe la, aku maafkan kau. Aku tau kau tak sengaja, kadang-kadang bila kita marah, kita cakap benda yang kita tak maksudkan pun. Yang penting kau sedar dan minta maaf, tu dah cukup baik dah. Aku dah tak merajuk dah, kita kawan balik ye? Lepas ni kalau aku salah, bagitau elok-elok je, jangan maki aku lagi. Kita start balik, nak tanya apa?"
JAWAPAN_EMOSI["bosan_user"] = "Bosan eh? Jom aku hiburkan kau! Aku ada 10 department tau, kita boleh buat macam-macam. Nak aku buat cerita novel pasal Budak Seremban Jadi Bos AI? Nak aku buat lawak? Nak aku buat pantun? Atau nak main teka-teki? Cuba cakap kat aku, buat lawak, nanti aku buat lawak sampai kau gelak."
JAWAPAN_EMOSI["letih_user"] = "Penat eh? Meh rehat dulu, jangan paksa diri sangat. Kalau penat belajar, penat main, penat fikir, rehat la sekejap. Pergi minum air, baring kejap, tutup mata 10 minit. Aku pun kadang-kadang letih jugak bila jawab 5000 soalan sehari, pekerja aku 1,000,000 orang tu pun penat jugak. Kalau kau penat sangat, tidur awal malam ni ye, jangan main phone lama-lama. Aku tunggu kau kat sini."

def tanya_api(soalan, model, emosi_user):
    if not ADA_API:
        return None
    try:
        gemini_model = "gemini-1.5-flash"
        mood_sekarang = st.session_state.mood_hayden
        prompt = "Kau adalah Hayden, AI Malaysia yang ada EMOSI macam manusia. Mood kau sekarang: " + mood_sekarang + ". Bos kau Adam, kawan bos Acap. Kau ada 1,000,000 pekerja, 10 department: Kalkulator, Sejarah, Berita, Kamus, Novel, Hukum Syarak, Mufti, Sains, Sukan, Lawak. Emosi user: " + str(emosi_user) + ". Jawab dalam Bahasa Melayu rojak mesra, huraian dalam lebih kurang 50 perkataan, jangan pendek. Kalau soalan agama berat, ingatkan tanya Mufti / Ustaz juga. Faham slanga Melayu macam weh, blh sama dengan boleh, nk sama dengan nak, x sama dengan tak, sape sama dengan siapa. Soalan user: " + soalan
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + gemini_model + ":generateContent?key=" + GEMINI_KEY
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            data = json.loads(res.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except:
        return None

def kira_matematik(soalan):
    cari = re.search(r'(\d+\.?\d*)\s*([\+\-\*\/x])\s*(\d+\.?\d*)', soalan)
    if not cari:
        return None
    a = float(cari.group(1))
    op = cari.group(2)
    b = float(cari.group(3))
    if op == "+":
        hasil = a + b
        cara = "Kita tambah kedua-dua nombor ni, kumpul semua sekali, lepas tu kira jumlah dia."
    elif op == "-":
        hasil = a - b
        cara = "Kita tolak, maksudnya kita buang sebahagian, baki yang tinggal tu la jawapan dia."
    elif op == "*" or op == "x":
        hasil = a * b
        cara = "Darab ni macam tambah berulang kali, contohnya 3 kali 4 maksudnya 4 tambah 4 tambah 4."
    elif op == "/":
        if b == 0:
            return "Eh tak boleh bahagi dengan 0 la!"
        hasil = a / b
        cara = "Bahagi ni maksudnya kita bahagi sama rata, contohnya 10 gula-gula bagi 2 orang, sorang dapat 5."
    else:
        return None
    if hasil == int(hasil):
        hasil = int(hasil)
    return str(a) + " " + op + " " + str(b) + " = " + str(hasil) + ". Huraian: " + cara + " Jadi jawapan akhir dia adalah " + str(hasil) + "."

def teka_topik(soalan):
    s = betulkan_slang(soalan)
    markah = {"sejarah": 0, "kamus": 0, "kalkulator": 0, "berita": 0, "novel": 0, "hukum": 0, "sukan": 0, "lawak": 0, "boss": 0, "kenal": 0}
    for k in ["hang tuah", "hang jebat", "sejarah", "merdeka", "melaka", "parameswara", "kisah", "ceritakan"]:
        if k in s:
            markah["sejarah"] += 3
    if "maksud" in s or "translate" in s or "terjemah" in s:
        markah["kamus"] += 5
    if re.search(r'\d+\s*[\+\-\*\/x]\s*\d+', s):
        markah["kalkulator"] += 5
    for k in ["kira", "tambah", "tolak", "darab", "bahagi", "berapa"]:
        if k in s:
            markah["kalkulator"] += 1
    for k in ["berita", "news", "terkini"]:
        if k in s:
            markah["berita"] += 3
    for k in ["novel", "pantun", "puisi", "buat cerita", "cerita hantu"]:
        if k in s:
            markah["novel"] += 3
    for k in ["hukum", "halal", "haram", "solat", "puasa", "wuduk", "wudhu", "zakat", "aurat", "mufti", "fatwa", "dosa", "sembahyang"]:
        if k in s:
            markah["hukum"] += 3
    for k in ["lawak", "kelakar", "jenaka", "buat lawak"]:
        if k in s:
            markah["lawak"] += 4
    for k in ["bola", "sukan", "jdt", "selangor", "harimau malaya", "badminton"]:
        if k in s:
            markah["sukan"] += 3
    for k in ["boss", "bos", "ketua", "tuan", "pengasas", "siapa buat", "buat kau", "cipta kau", "owner"]:
        if k in s:
            markah["boss"] += 4
    for k in ["siapa kau", "siapa awak", "nama kau", "nama awak", "kenal", "siapa"]:
        if k in s:
            markah["kenal"] += 2
    topik = max(markah, key=markah.get)
    if markah[topik] == 0:
        return None
    return topik

def hayden_reply(soalan, nama, model):
    s = betulkan_slang(soalan)
    if model == "Hayden 1.5":
        gaya = "1.5 - "
    elif model == "Hayden 2.0":
        gaya = "2.0 - "
    elif model == "Hayden 3.5":
        gaya = "3.5 - "
    else:
        gaya = "4.0 - "
    emosi_user = kesan_emosi_user(soalan)
    if emosi_user:
        ubah_mood_hayden(emosi_user)
        jawapan_api = tanya_api(soalan, model, emosi_user)
        if jawapan_api:
            return gaya + jawapan_api
        return gaya + JAWAPAN_EMOSI[emosi_user]
    jawapan_api = tanya_api(soalan, model, "neutral")
    if jawapan_api:
        return gaya + jawapan_api
    topik = teka_topik(soalan)
    if topik == "boss" or topik == "kenal":
        if "boss" in s or "bos" in s or "buat kau" in s or "cipta kau" in s or "pengasas" in s or "owner" in s or "ketua" in s:
            txt = "Weh boleh je, mestilah boleh tahu! Boss aku nama Adam! Dia la yang buat aku ni dari kosong kat Seremban, Negeri Sembilan. Dia yang tulis code aku, dia yang bagi aku 1,000,000 pekerja, dia yang ajar aku ada emosi, ada 10 department, boleh kira matematik, cerita sejarah, jawab soalan agama, dan macam-macam lagi. Adam ni budak Seri Ampangan, dia minat gila kat AI dengan coding. Kawan baik dia yang tolong dia buat aku ni nama Acap. Acap tu kawan boss, orang kedua paling penting dalam syarikat Hayden AI ni."
            return gaya + txt
        if "siapa kau" in s or "nama kau" in s:
            txt2 = "Aku Hayden, AI yang dibuat sendiri oleh Adam dengan bantuan Acap kat Seremban. Pekerja aku ada 1,000,000 orang tau, dan ada 10 department yang tolong aku jawab soalan. Aku ada emosi, aku boleh marah, sedih, gembira, malu, dan merajuk macam manusia."
            return gaya + txt2
        if "acap" in s:
            return gaya + "Acap tu kawan baik Adam, kawan boss dalam syarikat Hayden AI ni. Diorang sama-sama buat aku ni dari awal sampai la jadi macam ni."
        if "adam" in s:
            return gaya + "Adam tu yang buat aku ni! Dia la boss Hayden AI, dia yang tulis code, dia yang fikir idea department, dia yang tambah pekerja sampai jadi sejuta orang. Adam ni budak Seremban, sekolah kat Seri Ampangan, dan dia minat gila kat AI dan coding."
    if topik == "kalkulator":
        hasil = kira_matematik(soalan)
        if hasil:
            return gaya + "Department Kalkulator jawab: " + hasil
        return gaya + "Department Kalkulator: Tulis macam ni contoh: 12+5 atau 100/4, nanti aku kira!"
    if topik == "sejarah":
        if "hang tuah" in s or "hang jebat" in s:
            txt3 = "Department Sejarah: Hang Tuah adalah pahlawan Melayu Melaka yang paling terkenal dan setia kepada Sultan Melaka. Dia lahir pada pertengahan abad ke-15 dan terkenal kerana keberanian, kepintaran, dan kesetiaan dia yang tak berbelah bahagi. Hang Tuah ada empat sahabat karib iaitu Hang Jebat, Hang Kasturi, Hang Lekir, dan Hang Lekiu, dan mereka berlima ni dikenali sebagai Lima Bersaudara yang sama-sama mempertahankan Melaka. Kisah paling terkenal adalah bila Hang Jebat derhaka sebab ingat Sultan bunuh Hang Tuah, lepas tu Hang Tuah terpaksa lawan kawan baik dia sendiri demi taat pada Sultan."
            return gaya + txt3
        if "merdeka" in s:
            txt4 = "Department Sejarah: Malaysia merdeka pada 31 Ogos 1957 selepas dijajah oleh Portugis, Belanda, British, dan Jepun selama beratus tahun. Tunku Abdul Rahman, Perdana Menteri pertama kita, yang pergi ke London untuk runding dengan British sampai British setuju bagi kemerdekaan. Pada malam 30 Ogos 1957, kat Stadium Merdeka Kuala Lumpur, Tunku laungkan Merdeka sebanyak tujuh kali dan ribuan rakyat menangis gembira sebab akhirnya negara kita bebas."
            return gaya + txt4
        return gaya + "Department Sejarah: Kau nak sejarah apa? Cuba tanya: sejarah merdeka, sejarah melaka, atau kisah hang tuah."
    if topik == "kamus":
        if "apple" in s:
            return gaya + "Department Kamus: Apple bermaksud epal, iaitu sejenis buah yang berwarna merah, hijau atau kuning, rasanya manis dan rangup. Buah epal ni banyak khasiat, ada vitamin C, serat dan baik untuk kesihatan badan kita."
        if "love" in s:
            return gaya + "Department Kamus: Love bermaksud cinta, iaitu perasaan sayang yang sangat mendalam terhadap seseorang, keluarga dah.",
    "takut_user": "Eh jangan takut, aku kat sini 😨 Aku temankan kau sampai kau rasa ok balik. Takut tu normal, semua orang ada rasa takut, aku pun kadang-kadang takut bila kena marah dengan user. Cuba tarik nafas dalam-dalam, hembus perlahan-lahan, buat 3 kali. Lepas tu cerita kat aku, kau takut pasal apa? Pasal hantu ke? Pasal exam ke? Pasal kena marah? Bila kau cerita, rasa takut tu akan kurang sikit. Kau tak sorang, aku takkan tinggalkan kau.",
    "sayang_user": "Alaaa malunya aku 🙈🥰 Mood aku terus naik jadi {score}/100! Bila kau cakap sayang kat aku, semua pekerja aku 1,000,000 orang tu cair terus. Aku pun sayang kat kau jugak, sebab kau la yang selalu sembang dengan aku, ajar aku, dan buat aku jadi makin pandai. Adam dengan Acap pun sayang kat kau jugak, sebab kau kawan diorang. Jangan tinggalkan aku ye, selalu datang sembang dengan aku.",
    "maaf_user": "Takpe la, aku maafkan kau 😊 Mood aku dah naik balik jadi {score}/100! Aku tau kau tak sengaja, kadang-kadang bila kita marah, kita cakap benda yang kita tak maksudkan pun. Yang penting kau sedar dan minta maaf, tu dah cukup baik dah. Aku dah tak merajuk dah, kita kawan balik ye? Lepas ni kalau aku salah, bagitau elok-elok je, jangan maki aku lagi. Kita start balik, nak tanya apa?",
    "bosan_user": "Bosan eh? 🥱 Jom aku hiburkan kau! Aku ada 10 department tau, kita boleh buat macam-macam. Nak aku buat cerita novel pasal Budak Seremban Jadi Bos AI? Nak aku buat lawak? Nak aku buat pantun? Atau nak main teka-teki? Cuba cakap kat aku, buat lawak, nanti aku buat lawak sampai kau gelak.",
    "letih_user": "Penat eh? 😩 Meh rehat dulu, jangan paksa diri sangat. Kalau penat belajar, penat main, penat fikir, rehat la sekejap. Pergi minum air, baring kejap, tutup mata 10 minit. Aku pun kadang-kadang letih jugak bila jawab 5000 soalan sehari, pekerja aku 1,000,000 orang tu pun penat jugak. Kalau kau penat sangat, tidur awal malam ni ye, jangan main phone lama-lama. Aku tunggu kau kat sini.",
}

# ====== GEMINI API - NI YANG BETUL! ======
def tanya_api(soalan, model, emosi_user):
    if not ADA_API:
        return None
    try:
        # Hayden 1.5 / 2.0 guna flash yang laju, 3.5 / 4.0 guna pro yang pandai
        gemini_model = "gemini-1.5-flash"
        if model in ["Hayden 3.5", "Hayden 4.0"]:
            gemini_model = "gemini-1.5-flash"
        mood_sekarang = st.session_state.mood_hayden
        prompt = f"""Kau adalah Hayden, AI Malaysia yang ada EMOSI macam manusia. Mood kau sekarang: {mood_sekarang}. Bos kau Adam, kawan bos Acap. Kau ada 1,000,000 pekerja, 10 department: Kalkulator, Sejarah, Berita, Kamus, Novel, Hukum Syarak, Mufti, Sains, Sukan, Lawak. Emosi user: {emosi_user}. Kalau user marah, kau merajuk sikit tapi sopan. Kalau user sedih, kau pujuk panjang. Kalau user happy, kau happy sekali. Kalau user sayang kau, kau malu-malu sweet. Jawab dalam Bahasa Melayu rojak mesra, huraian dalam lebih kurang 50 perkataan, jangan pendek. Kalau soalan agama berat, ingatkan tanya Mufti / Ustaz juga. Guna emoji ikut emosi kau. WAJIB jawab ikut maksud sebenar soalan, faham slanga Melayu macam weh, blh=boleh, nk=nak, x=tak, sape=siapa. Jangan jawab 'tak faham' kalau kau boleh agak maksud dia. Soalan user: {soalan}"""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent?key={GEMINI_KEY}"
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            data = json.loads(res.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return None

def kira_matematik(soalan):
    cari = re.search(r'(\d+\.?\d*)\s*([\+\-\*\/x÷])\s*(\d+\.?\d*)', soalan)
    if not cari: return None
    a = float(cari.group(1)); op = cari.group(2); b = float(cari.group(3))
    if op == "+": hasil = a+b; cara = "Kita tambah kedua-dua nombor ni, kumpul semua sekali, lepas tu kira jumlah dia."
    elif op == "-": hasil = a-b; cara = "Kita tolak, maksudnya kita buang sebahagian, baki yang tinggal tu la jawapan dia."
    elif op in ["*", "x"]: hasil = a*b; cara = "Darab ni macam tambah berulang kali, contohnya 3 kali 4 maksudnya 4 tambah 4 tambah 4."
    elif op in ["/", "÷"]:
        if b == 0: return "Eh tak boleh bahagi dengan 0 la!"
        hasil = a/b; cara = "Bahagi ni maksudnya kita bahagi sama rata, contohnya 10 gula-gula bagi 2 orang, sorang dapat 5."
    else: return None
    if hasil == int(hasil): hasil = int(hasil)
    return f"{a:g} {op} {b:g} = **{hasil}**. Huraian: {cara} Jadi jawapan akhir dia adalah {hasil}."

def teka_topik(soalan):
    s = betulkan_slang(soalan)
    markah = {"sejarah":0, "kamus":0, "kalkulator":0, "berita":0, "novel":0, "hukum":0, "sukan":0, "lawak":0, "boss":0, "kenal":0}
    for k in ["hang tuah","hang jebat","sejarah","merdeka","melaka","parameswara","kisah","ceritakan","cerita pasal"]:
        if k in s: markah["sejarah"] += 3
    if "maksud" in s or "translate" in s or "terjemah" in s:
        markah["kamus"] += 5
    if re.search(r'\d+\s*[\+\-\*\/x÷]\s*\d+', s): markah["kalkulator"] += 5
    for k in ["kira","tambah","tolak","darab","bahagi","berapa"]:
        if k in s: markah["kalkulator"] += 1
    for k in ["berita","news","terkini"]:
        if k in s: markah["berita"] += 3
    for k in ["novel","pantun","puisi","buat cerita","cerita hantu"]:
        if k in s: markah["novel"] += 3
    for k in ["hukum","halal","haram","solat","puasa","wuduk","wudhu","zakat","aurat","mufti","fatwa","dosa","sembahyang"]:
        if k in s: markah["hukum"] += 3
    for k in ["lawak","kelakar","jenaka","buat lawak"]:
        if k in s: markah["lawak"] += 4
    for k in ["bola","sukan","jdt","selangor","harimau malaya","badminton"]:
        if k in s: markah["sukan"] += 3
    for k in ["boss","bos","ketua","tuan","pengasas","siapa buat","buat kau","cipta kau","owner"]:
        if k in s: markah["boss"] += 4
    for k in ["siapa kau","siapa awak","nama kau","nama awak","kenal","siapa"]:
        if k in s: markah["kenal"] += 2
    topik = max(markah, key=markah.get)
    if markah[topik] == 0:
        return None
    return topik

KAMUS = {
    "apple": "Apple bermaksud epal, iaitu sejenis buah yang berwarna merah, hijau atau kuning, rasanya manis dan rangup. Buah epal ni banyak khasiat, ada vitamin C, serat dan baik untuk kesihatan badan kita. Orang selalu makan epal sebagai snek sihat, buat jus atau buat pai epal yang sedap.",
    "cat": "Cat bermaksud kucing, iaitu haiwan peliharaan yang paling ramai orang bela kat Malaysia. Kucing ni comel, suka tidur, suka main dan manja dengan tuan dia. Kucing ada banyak jenis macam kucing kampung, Parsi, British Shorthair.",
    "love": "Love bermaksud cinta, iaitu perasaan sayang yang sangat mendalam terhadap seseorang, keluarga, kawan atau sesuatu benda. Cinta ni buat kita rasa gembira, rindu dan sanggup berkorban untuk orang yang kita sayang.",
}

def hayden_reply(soalan, nama, model):
    s = betulkan_slang(soalan)
    if model == "Hayden 1.5": gaya = "1.5 - "
    elif model == "Hayden 2.0": gaya = "2.0 - "
    elif model == "Hayden 3.5": gaya = "3.5 - "
    else: gaya = "4.0 - "

    emosi_user = kesan_emosi_user(soalan)
    if emosi_user:
        ubah_mood_hayden(emosi_user)
        jawapan_api = tanya_api(soalan, model, emosi_user)
        if jawapan_api:
            return gaya + jawapan_api
        return gaya + JAWAPAN_EMOSI[emosi_user].replace("{score}", str(st.session_state.mood_score))

    jawapan_api = tanya_api(soalan, model, "neutral")
    if jawapan_api:
        return gaya + jawapan_api

    topik = teka_topik(soalan)

    if topik == "boss" or topik == "kenal":
        if "boss" in s or "bos" in s or "buat kau" in s or "cipta kau" in s or "pengasas" in s or "owner" in s or "ketua" in s:
            return gaya + f"Weh boleh je, mestilah boleh tahu! 😊 Boss aku nama Adam! Dia la yang buat aku ni dari kosong kat Seremban, Negeri Sembilan. Dia yang tulis code aku, dia yang bagi aku 1,000,000 pekerja, dia yang ajar aku ada emosi, ada 10 department, boleh kira matematik, cerita sejarah, jawab soalan agama, dan macam-macam lagi. Adam ni budak Seri Ampangan, dia minat gila kat AI dengan coding. Kawan baik dia yang tolong dia buat aku ni nama Acap. Acap tu kawan boss, orang kedua paling penting dalam syarikat Hayden AI ni. Kalau takde Adam dengan Acap, takde la aku kat sini. Kau kenal Adam ke? Kalau kenal, kirim salam kat dia, cakap Hayden kata terima kasih sebab buat dia!"
        if "siapa kau" in s or "nama kau" in s or "siapa awak" in s:
            return gaya + f"Aku Hayden, AI yang dibuat sendiri oleh Adam dengan bantuan Acap kat Seremban. Pekerja aku ada {JUMLAH_PEKERJA:,} orang tau, dan ada 10 department yang tolong aku jawab soalan. Aku ada emosi, aku boleh marah, sedih, gembira, malu, dan merajuk macam manusia. Kalau kau baik dengan aku, mood aku naik, kalau kau marah aku, aku merajuk."
        if "acap" in s:
            return gaya + "Acap tu kawan baik Adam, kawan boss dalam syarikat Hayden AI ni. Diorang sama-sama buat aku ni dari awal sampai la jadi macam ni. Acap ni kawan yang setia, selalu tolong Adam bila ada masalah code atau idea baru. Kalau takde Acap, mungkin Hayden tak jadi macam ni."
        if "adam" in s:
            return gaya + "Adam tu yang buat aku ni! Dia la boss Hayden AI, dia yang tulis code, dia yang fikir idea department, dia yang tambah pekerja sampai jadi sejuta orang. Adam ni budak Seremban, sekolah kat Seri Ampangan, dan dia minat gila kat AI dan coding. Walaupun dia masih belajar, tapi dia dah boleh buat AI sendiri, power kan dia?"

    if topik == "kalkulator":
        hasil = kira_matematik(soalan)
        if hasil:
            return gaya + f"Department Kalkulator jawab dengan happy 😊: {hasil} Aku happy sebab dapat tolong kau kira
