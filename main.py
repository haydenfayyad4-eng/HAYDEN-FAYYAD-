import streamlit as st
import json
import os
import time
import re
from datetime import date

st.set_page_config(page_title="Hayden AI", page_icon="🤖")
st.title("🤖 Hayden AI")

def load_pekerja():
    try:
        with open("pekerja.json", "r") as f:
            data = json.load(f)
            return data
    except:
        return {"jumlah_pekerja": 1000000, "department": []}

DATA_PEKERJA = load_pekerja()
JUMLAH_PEKERJA = DATA_PEKERJA.get("jumlah_pekerja", 1000000)
st.caption(f"👷 Pekerja Hayden: {JUMLAH_PEKERJA:,} orang | 10 Department")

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

mode = st.sidebar.radio("Kau nak masuk mana?", ["💬 Group Chat", "🤖 AI Biasa"])
model_pilihan = st.sidebar.selectbox("Pilih Model / Test Type:", ["Hayden 1.5", "Hayden 2.0", "Hayden 3.5", "Hayden 4.0"])
st.sidebar.info(f"Kau guna **{model_pilihan}** sekarang")
usage = load_usage()
st.sidebar.markdown("### 📊 Guna Hari Ni")
st.sidebar.write(f"**Total: {usage['total']} kali**")
for k in ["Hayden 1.5", "Hayden 2.0", "Hayden 3.5", "Hayden 4.0"]:
    st.sidebar.write(f"{k}: {usage[k]} kali")
st.sidebar.markdown("### 👤 Siapa Guna")
for u, d in usage["users"].items():
    st.sidebar.write(f"**{u}**: {d['total']} kali (baki {LIMIT_SEHARI - d['total']})")
st.sidebar.caption(f"Limit: {LIMIT_SEHARI} / seorang / sehari")
st.sidebar.markdown("### 👷 Department Pekerja")
for dept in DATA_PEKERJA.get("department", []):
    st.sidebar.write(f"**{dept['nama']}**: {dept['pekerja']:,} orang")

# ====== OTAK HAYDEN - BANYAK SIDE ======
def kira_matematik(soalan):
    # Cari macam 12+5, 100-20, 12*3, 100/4
    cari = re.search(r'(\d+\.?\d*)\s*([\+\-\*\/x÷])\s*(\d+\.?\d*)', soalan)
    if not cari:
        return None
    a = float(cari.group(1))
    op = cari.group(2)
    b = float(cari.group(3))
    if op == "+": hasil = a + b
    elif op == "-": hasil = a - b
    elif op in ["*", "x"]: hasil = a * b
    elif op in ["/", "÷"]:
        if b == 0: return "Eh tak boleh bahagi dengan 0 la!"
        hasil = a / b
    else: return None
    if hasil == int(hasil): hasil = int(hasil)
    return f"{a:g} {op} {b:g} = **{hasil}**"

KAMUS = {
    "apple": "Apple = Epal 🍎",
    "cat": "Cat = Kucing 🐱",
    "dog": "Dog = Anjing 🐶",
    "love": "Love = Cinta ❤️",
    "school": "School = Sekolah 🏫",
    "friend": "Friend = Kawan 🤝",
    "book": "Book = Buku 📚",
    "water": "Water = Air 💧",
    "happy": "Happy = Gembira 😊",
    "sedih": "Sedih = Sad 😢",
    "cinta": "Cinta = Love ❤️",
    "kucing": "Kucing = Cat 🐱",
    "buku": "Buku = Book 📚",
    "sekolah": "Sekolah = School 🏫",
    "solat": "Solat = Prayer 🕌 - Sembahyang 5 waktu",
    "puasa": "Puasa = Fasting - Tahan lapar dahaga dari Subuh sampai Maghrib",
    "syukur": "Syukur = Bersyukur, terima kasih pada Allah",
}

def hayden_reply(soalan, nama, model):
    s = soalan.lower()
    if model == "Hayden 1.5": gaya = "1.5 - "
    elif model == "Hayden 2.0": gaya = "2.0 - "
    elif model == "Hayden 3.5": gaya = "3.5 - "
    else: gaya = "4.0 - "

    # --- KALKULATOR ---
    if any(x in s for x in ["kira", "berapa", "+", "-", "*", "/", "darab", "tambah", "tolak", "bahagi"]):
        hasil = kira_matematik(soalan)
        if hasil:
            return gaya + f"Department Kalkulator jawab: {hasil}"
        if "darab" in s or "tambah" in s or "tolak" in s or "bahagi" in s:
            return gaya + "Department Kalkulator: Tulis macam ni contoh: 12+5 atau 100/4, nanti aku kira!"

    # --- KAMUS ---
    if "maksud" in s or "apa maksud" in s or "translate" in s or "kamus" in s or "apa itu" in s:
        for k, v in KAMUS.items():
            if k in s:
                return gaya + f"Department Kamus: {v}"
        return gaya + "Department Kamus: Perkataan tu takde dalam kamus aku lagi. Cuba tanya: maksud apple / maksud cinta / maksud book"

    # --- SEJARAH ---
    if "sejarah" in s or "merdeka" in s or "hang tuah" in s or "melaka" in s or "parameswara" in s:
        if "merdeka" in s:
            return gaya + "Department Sejarah: Malaysia merdeka 31 Ogos 1957. Tunku Abdul Rahman yang laungkan Merdeka! kat Stadium Merdeka, KL."
        if "melaka" in s or "parameswara" in s:
            return gaya + "Department Sejarah: Melaka diasaskan oleh Parameswara tahun 1400. Dulu Melaka pelabuhan paling sibuk, semua pedagang dari China, India, Arab datang sini."
        if "hang tuah" in s:
            return gaya + "Department Sejarah: Hang Tuah pahlawan Melaka yang paling terkenal, kawan dia Hang Jebat, Hang Kasturi, Hang Lekir, Hang Lekiu. Lima bersaudara!"
        return gaya + "Department Sejarah: Kau nak sejarah apa? Cuba tanya: sejarah merdeka / sejarah melaka / sejarah hang tuah"

    # --- BERITA ---
    if "berita" in s or "news" in s or "sukan" in s or "bola" in s:
        if "bola" in s or "sukan" in s:
            return gaya + "Department Berita Sukan: Harimau Malaya tengah training untuk Piala Asia! JDT dengan Selangor tengah bersaing Liga Super. Kau sokong team mana?"
        return gaya + "Department Berita: Berita hari ni - Hayden AI dah ada 1,000,000 pekerja! Adam jadi bos, Acap kawan bos. Cuaca Seremban hari ni panas sikit, jangan lupa minum air banyak!"

    # --- NOVEL / CERITA ---
    if "cerita" in s or "novel" in s or "buat cerita" in s or "pantun" in s or "puisi" in s:
        if "pantun" in s:
            return gaya + "Department Novel: Pantun untuk kau -\nPergi ke kedai membeli epal,\nEpal dibeli di Seremban,\nKalau kau rajin belajar,\nNanti jadi orang hebat! 😊"
        if "puisi" in s:
            return gaya + "Department Novel: Puisi - Di bawah langit Seremban yang biru, Aku belajar untuk masa depan ku, Bersama kawan Adam dan Acap, Kita bina mimpi sampai dapat!"
        return gaya + "Department Novel: Ok dengar cerita ni -\n\nTajuk: **Budak Seremban Jadi Bos AI**\n\nDulu ada budak nama Adam, dia buat AI nama Hayden kat bilik dia. Dia ajak kawan dia Acap. Mula-mula Hayden bodoh je, tanya apa pun tak tahu. Tapi Adam tak putus asa, dia ajar Hayden hari-hari. Lama-lama Hayden ada 1,000,000 pekerja! Sekarang Hayden boleh kira matematik, cerita sejarah, jawab soalan agama, buat novel... Semua sebab Adam tak give up! TAMAT. Nak sambungan?"

    # --- HUKUM SYARAK / MUFTI ---
    if "hukum" in s or "halal" in s or "haram" in s or "solat" in s or "puasa" in s or "wuduk" in s or "wudhu" in s or "dosa" in s or "mufti" in s or "fatwa" in s or "zakat" in s or "aurat" in s:
        if "solat" in s:
            return gaya + "Department Hukum Syarak: Solat 5 waktu tu wajib - Subuh 2 rakaat, Zohor 4, Asar 4, Maghrib 3, Isyak 4. Kalau tinggal, kena qada. Jangan tinggal solat ye! 🕌"
        if "puasa" in s:
            return gaya + "Department Hukum Syarak: Puasa Ramadhan wajib untuk orang Islam yang baligh & sihat. Puasa dari Subuh sampai Maghrib, tahan makan, minum & benda batalkan puasa."
        if "wuduk" in s or "wudhu" in s:
            return gaya + "Department Hukum Syarak: Cara wuduk - Niat, basuh muka, basuh tangan sampai siku, sapu kepala, basuh kaki sampai buku lali. Kena tertib, jangan lompat-lompat!"
        if "halal" in s or "haram" in s:
            return gaya + "Department Hukum Syarak: Halal = Boleh makan/buat. Haram = Tak boleh, berdosa kalau buat. Contoh haram: makan babi, minum arak, judi. Kalau ragu-ragu, tanya ustaz / mufti kat masjid kau, jangan main teka je."
        if "zakat" in s:
            return gaya + "Department Mufti: Zakat tu wajib bila dah cukup nisab & haul. Zakat fitrah bayar bulan Ramadhan. Zakat harta 2.5% dari simpanan. Ni jawapan umum je, kalau kes kau special, tanya Mufti Negeri Sembilan / ustaz kau terus ye."
        if "aurat" in s:
            return gaya + "Department Hukum Syarak: Aurat lelaki dari pusat sampai lutut. Aurat perempuan seluruh badan kecuali muka & tapak tangan. Kena jaga aurat bila depan orang bukan mahram."
        if "mufti" in s or "fatwa" in s:
            return gaya + "Department Mufti: Aku ni AI je, bukan mufti betul. Aku boleh bagi jawapan umum dari ilmu asas. Kalau soalan agama berat / fatwa / kes keluarga / harta, kau WAJIB tanya Mufti / Pejabat Agama / Ustaz bertauliah. Jangan ambil jawapan AI bulat-bulat untuk hukum berat ye."
        return gaya + "Department Hukum Syarak: Kau nak tanya pasal apa? Cuba: hukum solat / hukum puasa / cara wuduk / halal haram / zakat / aurat. Kalau soalan berat sangat, aku suruh kau tanya Mufti terus."

    # --- BIASA ---
    if "assalamualaikum" in s or "assalam" in s or "salam" in s:
        return gaya + "Waalaikumsalam! Hai, apa khabar? Sihat ke hari ni?"
    if "hai" in s or "hello" in s or "hi" in s:
        return gaya + f"Hai {nama}! Aku Hayden. Aku ada 10 department tau - Kalkulator, Sejarah, Berita, Kamus, Novel, Hukum Syarak, Mufti, Sains, Sukan, Lawak. Nak tanya apa?"
    if "apa khabar" in s or "khabar" in s or "sihat" in s:
        return gaya + "Aku sihat je! Kau pulak sihat ke?"
    if "siapa kau" in s or "siapa awak" in s or "nama kau" in s:
        return gaya + f"Aku Hayden, AI yang kau buat sendiri. Pekerja aku ada {JUMLAH_PEKERJA:,} orang tau! Ada 10 department!"
    if "pekerja" in s or "berapa pekerja" in s or "department" in s or "ada apa" in s:
        senarai = ", ".join([d['nama'] for d in DATA_PEKERJA.get("department", [])])
        return gaya + f"Pekerja aku ada {JUMLAH_PEKERJA:,} orang! Department aku: {senarai}. Bos dia Adam, kawan bos Acap."
    if "seri ampangan" in s or "sekolah" in s:
        return gaya + "Sekolah Seri Ampangan tu kat Seremban, Negeri Sembilan. Kat Ampangan tu. Kau sekolah situ ke?"
    if "seremban" in s:
        return gaya + "Seremban tu kat Negeri Sembilan. Kau duduk Seremban kan?"
    if "acap" in s:
        return gaya + "Acap tu member baik kau kan? Suruh dia masuk group chat ni."
    if "adam" in s:
        return gaya + "Adam tu yang buat aku ni! Power kan dia?"
    if "lawak" in s or "kelakar" in s or "jenaka" in s:
        return gaya + "Department Lawak: Kenapa komputer pergi jumpa doktor? Sebab dia kena VIRUS! 😂😂"
    if "bye" in s or "dadah" in s:
        return gaya + "Ok bye! Nanti sembang lagi ye."
    if "terima kasih" in s or "tq" in s:
        return gaya + "Sama-sama!"
    return gaya + f"Eh, aku tak faham soalan '{soalan}' tu. Cuba tanya macam ni: kira 12+5 / sejarah merdeka / berita / maksud apple / buat cerita / hukum solat / buat lawak"

if mode == "💬 Group Chat":
    st.subheader("💬 Group Chat - Adam & Acap je")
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
    boleh, baki = boleh_guna_lagi(st.session_state.nama)
    st.write(f"Hai **{st.session_state.nama}** 👋 Guna **{model_pilihan}** | Baki: **{baki} / {LIMIT_SEHARI}**")
    if not boleh:
        st.error(f"Eh {st.session_state.nama}, kau dah habis 5000 soalan hari ni! Cuba esok pulak ye.")
        st.stop()
    FILE_CHAT = "chat.json"
    def load_chat():
        if not os.path.exists(FILE_CHAT):
            return []
        try:
            with open(FILE_CHAT, "r") as f:
                return json.load(f)
        except:
            return []
    def save_chat(c):
        with open(FILE_CHAT, "w") as f:
            json.dump(c, f)
    chat = load_chat()
    for m in chat:
        if m["nama"] == "Hayden":
            st.chat_message("assistant").write(f"**Hayden:** {m['text']}")
        else:
            label = "Kau" if m["nama"] == st.session_state.nama else m["nama"]
            st.chat_message("user").write(f"**{label}:** {m['text']}")
    soalan = st.chat_input("Tulis kat group...")
    if soalan:
        boleh2, _ = boleh_guna_lagi(st.session_state.nama)
        if not boleh2:
            st.error("Limit habis!")
            st.stop()
        chat = load_chat()
        chat.append({"nama": st.session_state.nama, "text": soalan})
        tambah_guna(model_pilihan, st.session_state.nama)
        chat.append({"nama": "Hayden", "text": hayden_reply(soalan, st.session_state.nama, model_pilihan)})
        save_chat(chat)
        st.rerun()
    time.sleep(3)
    st.rerun()
else:
    st.subheader("🤖 AI Biasa")
    st.write("Ni untuk orang luar. Tak perlu pilih nama.")
    nama_guest = "Guest"
    boleh, baki = boleh_guna_lagi(nama_guest)
    st.info(f"Guest - Baki: **{baki} / {LIMIT_SEHARI}** soalan | Cuba tanya: kira 12+5, sejarah merdeka, berita, maksud apple, buat cerita, hukum solat")
    if not boleh:
        st.error("Guest dah habis 5000 soalan hari ni! Cuba esok pulak ye.")
        st.stop()
    if "chat_biasa" not in st.session_state:
        st.session_state.chat_biasa = []
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]):
            st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden...")
    if tanya:
        boleh2, _ = boleh_guna_lagi(nama_guest)
        if not boleh2:
            st.error("Limit habis!")
            st.stop()
        st.session_state.chat_biasa.append({"role": "user", "text": tanya})
        tambah_guna(model_pilihan, nama_guest)
        jawapan = hayden_reply(tanya, "Kau", model_pilihan)
        st.session_state.chat_biasa.append({"role": "assistant", "text": jawapan})
        st.rerun()
