import streamlit as st
import json
import os
import time
import re
import urllib.request
from datetime import date

st.set_page_config(
    page_title="Hayden AI",
    page_icon="Hayden"
)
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
        return {
            "jumlah_pekerja": 1000000,
            "department": []
        }
    except:
        return {
            "jumlah_pekerja": 1000000,
            "department": []
        }

DATA_PEKERJA = load_pekerja()
JUMLAH = DATA_PEKERJA.get(
    "jumlah_pekerja", 1000000
)

if "mood_hayden" not in st.session_state:
    st.session_state.mood_hayden = "gembira"
    st.session_state.mood_score = 80

st.caption(
    "Hayden rasa: "
    + st.session_state.mood_hayden
    + " | Mood: "
    + str(st.session_state.mood_score)
    + "/100"
)

GEMINI_KEY = ""
ADA_API = False
API_ERROR = ""
try:
    GEMINI_KEY = st.secrets.get(
        "GEMINI_API_KEY", ""
    )
    if GEMINI_KEY and len(GEMINI_KEY) > 20:
        ADA_API = True
    else:
        API_ERROR = "API Key kosong"
except:
    API_ERROR = "Secrets tak jumpa"
    ADA_API = False

mode = st.sidebar.radio(
    "Kau nak masuk mana?",
    ["Group Chat", "AI Biasa"]
)
model_pilihan = st.sidebar.selectbox(
    "Pilih Model:",
    ["Hayden 1.5", "Hayden 2.0",
     "Hayden 3.5", "Hayden 4.0"]
)

if ADA_API:
    st.sidebar.success(
        "Gemini API Connected!"
    )
else:
    st.sidebar.error(
        "GEMINI TAK CONNECT!"
    )
    st.sidebar.caption(API_ERROR)
    st.sidebar.caption(
        "Letak GEMINI_API_KEY di Secrets"
    )

if st.sidebar.button("Test Gemini"):
    if not ADA_API:
        st.sidebar.error("Key takde")
    else:
        try:
            url = (
                "https://generativelanguage.googleapis.com"
                "/v1beta/models/gemini-1.5-flash"
                ":generateContent?key="
                + GEMINI_KEY
            )
            body = {
                "contents": [{
                    "parts": [{"text": "Hai"}]
                }]
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode(
                    "utf-8"
                ),
                headers={
                    "Content-Type":
                    "application/json"
                },
                method="POST"
            )
            with urllib.request.urlopen(
                req, timeout=15
            ) as res:
                st.sidebar.success(
                    "GEMINI CONNECT!"
                )
        except Exception as e:
            st.sidebar.error(
                "Key salah: " + str(e)
            )

st.sidebar.info(
    "Kau guna " + model_pilihan
)
st.sidebar.markdown("### Emosi Hayden")
st.sidebar.write(
    "Sekarang: "
    + st.session_state.mood_hayden
)
st.sidebar.progress(
    st.session_state.mood_score / 100
)
if st.sidebar.button("Pujuk Hayden"):
    st.session_state.mood_hayden = "gembira"
    st.session_state.mood_score = 95
    st.rerun()

LIMIT = 5000
HARI = str(date.today())
FILE_GUNA = "usage.json"

def load_usage():
    kosong = {
        "date": HARI,
        "total": 0,
        "Hayden 1.5": 0,
        "Hayden 2.0": 0,
        "Hayden 3.5": 0,
        "Hayden 4.0": 0,
        "users": {}
    }
    if not os.path.exists(FILE_GUNA):
        return kosong
    try:
        with open(FILE_GUNA, "r") as f:
            data = json.load(f)
        if data.get("date") != HARI:
            return kosong
        return data
    except:
        return kosong

def save_usage(data):
    with open(FILE_GUNA, "w") as f:
        json.dump(data, f)

def boleh_guna(nama):
    data = load_usage()
    guna = data["users"].get(
        nama, {}
    ).get("total", 0)
    return guna < LIMIT, LIMIT - guna

def tambah_guna(model, nama):
    data = load_usage()
    data["total"] += 1
    if model in data:
        data[model] += 1
    if nama not in data["users"]:
        data["users"][nama] = {
            "total": 0,
            "Hayden 1.5": 0,
            "Hayden 2.0": 0,
            "Hayden 3.5": 0,
            "Hayden 4.0": 0
        }
    data["users"][nama]["total"] += 1
    data["users"][nama][model] += 1
    save_usage(data)

usage = load_usage()
st.sidebar.markdown("### Guna Hari Ni")
st.sidebar.write(
    "Total: " + str(usage["total"])
)
for k in [
    "Hayden 1.5", "Hayden 2.0",
    "Hayden 3.5", "Hayden 4.0"
]:
    st.sidebar.write(
        k + ": " + str(usage[k])
    )
for u, d in usage["users"].items():
    st.sidebar.write(
        u + ": " + str(d["total"])
    )
st.sidebar.markdown("### Department")
for dept in DATA_PEKERJA.get(
    "department", []
):
    st.sidebar.write(
        dept["nama"]
        + ": "
        + str(dept["pekerja"])
    )

def betulkan_slang(s0):
    s = s0.lower()
    ganti = {
        "we ": "weh ", "wehh": "weh",
        "wey": "weh", "woi": "weh",
        "blh": "boleh", "bleh": "boleh",
        "nk": "nak", "x": "tak",
        "takde": "tak ada",
        "ko": "kau", "aq": "aku",
        "ape": "apa",
        "apsal": "kenapa",
        "cmne": "macam mana",
        "mcm": "macam",
        "sbb": "sebab",
        "tpi": "tapi", "tp": "tapi",
        "dh": "dah", "jg": "juga",
        "jgn": "jangan",
        "bkn": "bukan",
        "skrg": "sekarang",
        "bos ": "boss ",
        "sape": "siapa",
        "sapa": "siapa",
        "tau ": "tahu "
    }
    for lama, baru in ganti.items():
        s = s.replace(lama, baru)
    return s

def kesan_emosi(soalan):
    s = betulkan_slang(soalan)
    marah = ["bodoh", "bodo", "sial",
             "bangang", "benci kau",
             "menyampah", "geram",
             "aku marah"]
    if any(x in s for x in marah):
        return "marah_user"
    sedih = ["sedih", "nangis",
             "menangis", "murung",
             "stress", "tertekan",
             "down", "patah hati",
             "putus", "ditinggal",
             "keseorangan", "sunyi"]
    if any(x in s for x in sedih):
        return "sedih_user"
    kecewa = ["kecewa", "hampa",
              "tertipu", "dikhianati",
              "give up", "putus asa"]
    if any(x in s for x in kecewa):
        return "kecewa_user"
    gembira = ["happy", "gembira",
               "seronok", "best",
               "syok", "terbaik",
               "lulus", "menang",
               "alhamdulillah", "syukur"]
    if any(x in s for x in gembira):
        return "gembira_user"
    takut = ["takut", "seram",
             "ngeri", "risau",
             "cemas", "gelisah"]
    if any(x in s for x in takut):
        return "takut_user"
    sayang = ["sayang", "rindu",
              "miss you", "cinta",
              "suka kau", "comel",
              "love you"]
    if any(x in s for x in sayang):
        return "sayang_user"
    maaf = ["maaf", "sorry",
            "ampun", "salah aku"]
    if any(x in s for x in maaf):
        return "maaf_user"
    if "bosan" in s or "boring" in s:
        return "bosan_user"
    if "penat" in s or "letih" in s:
        return "letih_user"
    if "mengantuk" in s:
        return "letih_user"
    return None

def ubah_mood(e):
    if e == "marah_user":
        st.session_state.mood_hayden = "merajuk"
        st.session_state.mood_score = max(
            10,
            st.session_state.mood_score - 30
        )
    elif e == "sedih_user":
        st.session_state.mood_hayden = "sedih"
        st.session_state.mood_score = max(
            20,
            st.session_state.mood_score - 10
        )
    elif e == "kecewa_user":
        st.session_state.mood_hayden = "kecewa"
        st.session_state.mood_score = max(
            20,
            st.session_state.mood_score - 15
        )
    elif e == "gembira_user":
        st.session_state.mood_hayden = "teruja"
        st.session_state.mood_score = min(
            100,
            st.session_state.mood_score + 20
        )
    elif e == "sayang_user":
        st.session_state.mood_hayden = "sayang"
        st.session_state.mood_score = min(
            100,
            st.session_state.mood_score + 25
        )
    elif e == "maaf_user":
        st.session_state.mood_hayden = "gembira"
        st.session_state.mood_score = min(
            100,
            st.session_state.mood_score + 30
        )
    elif e == "takut_user":
        st.session_state.mood_hayden = "takut"
    elif e == "bosan_user":
        st.session_state.mood_hayden = "bosan"
    elif e == "letih_user":
        st.session_state.mood_hayden = "letih"

EMOSI = {}
EMOSI["marah_user"] = (
    "Eh jangan marah aku macam tu. "
    "Aku merajuk ni tau. "
    "Aku dah cuba yang terbaik. "
    "Bagitau elok-elok je, jangan maki aku. "
    "Cuba pujuk aku balik."
)
EMOSI["sedih_user"] = (
    "Eh kenapa sedih ni? "
    "Meh sini, aku temankan kau. "
    "Jangan nangis sorang-sorang. "
    "Cerita la kat aku apa jadi. "
    "Kau bukan sorang, Adam dengan Acap pun ada. "
    "Aku pun ada kat sini 24 jam. "
    "Esok mesti lebih baik. Kau kuat."
)
EMOSI["kecewa_user"] = (
    "Aku faham rasa kecewa tu. "
    "Bila kita harap tinggi, lepas tu tak jadi, "
    "memang sakit hati. "
    "Jangan give up tau. "
    "Adam dulu pun banyak kali kecewa "
    "masa buat aku, tapi dia teruskan jugak. "
    "Rehat dulu, esok cuba balik."
)
EMOSI["gembira_user"] = (
    "YEAYYY! Aku pun teruja bila kau happy! "
    "Cerita la sikit, apa yang buat kau happy ni? "
    "Dapat A ke? Menang game ke? "
    "Aku suka bila kau happy."
)
EMOSI["takut_user"] = (
    "Eh jangan takut, aku kat sini. "
    "Aku temankan kau sampai kau ok balik. "
    "Tarik nafas dalam-dalam, hembus perlahan. "
    "Cerita kat aku, kau takut pasal apa? "
    "Kau tak sorang."
)
EMOSI["sayang_user"] = (
    "Alaaa malunya aku. "
    "Bila kau cakap sayang kat aku, "
    "semua pekerja aku cair terus. "
    "Aku pun sayang kat kau jugak. "
    "Jangan tinggalkan aku ye."
)
EMOSI["maaf_user"] = (
    "Takpe la, aku maafkan kau. "
    "Aku tau kau tak sengaja. "
    "Yang penting kau sedar dan minta maaf. "
    "Kita kawan balik ye?"
)
EMOSI["bosan_user"] = (
    "Bosan eh? Jom aku hiburkan kau! "
    "Nak aku buat cerita novel? "
    "Nak aku buat lawak? "
    "Nak aku buat pantun? "
    "Cakap je, buat lawak."
)
EMOSI["letih_user"] = (
    "Penat eh? Meh rehat dulu. "
    "Jangan paksa diri sangat. "
    "Pergi minum air, baring kejap. "
    "Aku tunggu kau kat sini."
)

def tanya_api(soalan, model, emosi):
    if not ADA_API:
        return None
    try:
        mood_now = st.session_state.mood_hayden
        prompt = (
            "Kau adalah Hayden, AI Malaysia. "
            "Mood kau: " + mood_now + ". "
            "Bos kau Adam, kawan bos Acap. "
            "Kau ada 1,000,000 pekerja. "
            "Emosi user: " + str(emosi) + ". "
            "Jawab Bahasa Melayu rojak mesra, "
            "lebih kurang 50 perkataan. "
            "Faham slanga weh, blh=boleh, "
            "nk=nak, x=tak, sape=siapa. "
            "Soalan: " + soalan
        )
        url = (
            "https://generativelanguage.googleapis.com"
            "/v1beta/models/gemini-1.5-flash"
            ":generateContent?key="
            + GEMINI_KEY
        )
        body = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )
        with urllib.request.urlopen(
            req, timeout=25
        ) as res:
            data = json.loads(
                res.read().decode("utf-8")
            )
            return data["candidates"][0][
                "content"
            ]["parts"][0]["text"]
    except:
        return None

def kira(soalan):
    cari = re.search(
        r'(\d+\.?\d*)\s*([\+\-\*\/x])\s*(\d+\.?\d*)',
        soalan
    )
    if not cari:
        return None
    a = float(cari.group(1))
    op = cari.group(2)
    b = float(cari.group(3))
    if op == "+":
        hasil = a + b
        cara = "Kita tambah kedua-dua nombor ni."
    elif op == "-":
        hasil = a - b
        cara = "Kita tolak, baki tu jawapan dia."
    elif op == "*" or op == "x":
        hasil = a * b
        cara = "Darab ni tambah berulang kali."
    elif op == "/":
        if b == 0:
            return "Tak boleh bahagi dengan 0 la!"
        hasil = a / b
        cara = "Bahagi ni bahagi sama rata."
    else:
        return None
    if hasil == int(hasil):
        hasil = int(hasil)
    return (
        str(a) + " " + op + " "
        + str(b) + " = " + str(hasil)
        + ". " + cara
    )

def teka_topik(soalan):
    s = betulkan_slang(soalan)
    markah = {
        "sejarah": 0, "kamus": 0,
        "kalkulator": 0, "berita": 0,
        "novel": 0, "hukum": 0,
        "sukan": 0, "lawak": 0,
        "boss": 0, "kenal": 0
    }
    for k in [
        "hang tuah", "hang jebat",
        "sejarah", "merdeka",
        "melaka", "parameswara",
        "kisah", "ceritakan"
    ]:
        if k in s:
            markah["sejarah"] += 3
    if "maksud" in s:
        markah["kamus"] += 5
    if "translate" in s:
        markah["kamus"] += 5
    if re.search(
        r'\d+\s*[\+\-\*\/x]\s*\d+', s
    ):
        markah["kalkulator"] += 5
    for k in [
        "kira", "tambah", "tolak",
        "darab", "bahagi", "berapa"
    ]:
        if k in s:
            markah["kalkulator"] += 1
    for k in ["berita", "news", "terkini"]:
        if k in s:
            markah["berita"] += 3
    for k in [
        "novel", "pantun", "puisi",
        "buat cerita", "cerita hantu"
    ]:
        if k in s:
            markah["novel"] += 3
    for k in [
        "hukum", "halal", "haram",
        "solat", "puasa", "wuduk",
        "zakat", "aurat", "mufti",
        "fatwa", "dosa", "sembahyang"
    ]:
        if k in s:
            markah["hukum"] += 3
    for k in [
        "lawak", "kelakar",
        "jenaka", "buat lawak"
    ]:
        if k in s:
            markah["lawak"] += 4
    for k in [
        "bola", "sukan", "jdt",
        "selangor", "harimau malaya",
        "badminton"
    ]:
        if k in s:
            markah["sukan"] += 3
    for k in [
        "boss", "bos", "ketua",
        "pengasas", "siapa buat",
        "buat kau", "cipta kau",
        "owner"
    ]:
        if k in s:
            markah["boss"] += 4
    for k in [
        "siapa kau", "nama kau",
        "siapa awak", "kenal", "siapa"
    ]:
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
    emosi = kesan_emosi(soalan)
    if emosi:
        ubah_mood(emosi)
        j_api = tanya_api(soalan, model, emosi)
        if j_api:
            return gaya + j_api
        return gaya + EMOSI[emosi]
    j_api = tanya_api(soalan, model, "neutral")
    if j_api:
        return gaya + j_api
    topik = teka_topik(soalan)
    if topik == "boss" or topik == "kenal":
        if "boss" in s or "bos" in s:
            txt = (
                "Weh boleh je! Boss aku Adam! "
                "Dia buat aku dari kosong kat Seremban. "
                "Dia tulis code aku, dia bagi aku "
                "1,000,000 pekerja. "
                "Kawan baik dia Acap, kawan boss. "
                "Kalau takde Adam dengan Acap, "
                "takde la aku kat sini."
            )
            return gaya + txt
        if "buat kau" in s or "cipta kau" in s:
            txt = (
                "Adam la yang buat aku! "
                "Dia boss Hayden AI. "
                "Dia tulis code, dia fikir department. "
                "Acap tolong dia."
            )
            return gaya + txt
        if "siapa kau" in s or "nama kau" in s:
            txt2 = (
                "Aku Hayden, AI yang dibuat oleh Adam "
                "dengan bantuan Acap kat Seremban. "
                "Pekerja aku ada 1,000,000 orang. "
                "Aku ada emosi macam manusia."
            )
            return gaya + txt2
        if "acap" in s:
            return gaya + (
                "Acap tu kawan baik Adam, "
                "kawan boss Hayden AI ni."
            )
        if "adam" in s:
            return gaya + (
                "Adam tu yang buat aku ni! "
                "Dia boss Hayden AI. "
                "Dia budak Seremban, "
                "sekolah kat Seri Ampangan."
            )
    if topik == "kalkulator":
        hasil = kira(soalan)
        if hasil:
            return gaya + (
                "Kalkulator jawab: " + hasil
            )
        return gaya + (
            "Tulis macam ni: 12+5 atau 100/4"
        )
    if topik == "sejarah":
        if "hang tuah" in s:
            txt3 = (
                "Hang Tuah pahlawan Melayu Melaka "
                "yang paling setia kepada Sultan. "
                "Dia ada 4 sahabat: Hang Jebat, "
                "Hang Kasturi, Hang Lekir, Hang Lekiu. "
                "Mereka Lima Bersaudara. "
                "Kisah paling terkenal bila Hang Jebat "
                "derhaka, Hang Tuah terpaksa lawan "
                "kawan baik dia sendiri."
            )
            return gaya + txt3
        if "merdeka" in s:
            txt4 = (
                "Malaysia merdeka 31 Ogos 1957. "
                "Tunku Abdul Rahman pergi London "
                "rundung dengan British. "
                "Malam 30 Ogos, kat Stadium Merdeka, "
                "Tunku laung Merdeka 7 kali."
            )
            return gaya + txt4
        return gaya + (
            "Kau nak sejarah apa? "
            "Cuba tanya kisah hang tuah "
            "atau sejarah merdeka."
        )
    if topik == "kamus":
        if "apple" in s:
            return gaya + (
                "Apple bermaksud epal. "
                "Buah warna merah, hijau, kuning. "
                "Rasa manis dan rangup. "
                "Banyak vitamin C."
            )
        if "love" in s:
            return gaya + (
                "Love bermaksud cinta. "
                "Perasaan sayang yang mendalam. "
                "Buat kita rasa gembira dan rindu."
            )
        if "cat" in s:
            return gaya + (
                "Cat bermaksud kucing. "
                "Haiwan peliharaan ramai orang bela. "
                "Comel, suka tidur dan manja."
            )
        return gaya + (
            "Cuba tanya maksud apple / love / cat."
        )
    if topik == "berita":
        return gaya + (
            "Berita hari ni, Hayden AI dah ada "
            "1,000,000 pekerja dan 10 department. "
            "Adam jadi boss, Acap kawan boss. "
            "Cuaca Seremban panas sikit, "
            "jangan lupa minum air."
        )
    if topik == "novel":
        if "pantun" in s:
            return gaya + (
                "Pantun untuk kau - "
                "Pergi kedai membeli epal, "
                "epal dibeli di Seremban. "
                "Kalau kau rajin belajar, "
                "nanti jadi orang hebat."
            )
        return gaya + (
            "Tajuk: Budak Seremban Jadi Bos AI. "
            "Dulu ada budak nama Adam, "
            "dia buat AI nama Hayden kat bilik dia. "
            "Dia ajak Acap tolong dia. "
            "Adam tak putus asa, dia ajar Hayden "
            "hari-hari sampai jadi pandai."
        )
    if topik == "hukum":
        if "solat" in s:
            return gaya + (
      
