import streamlit as st
import requests
import xml.etree.ElementTree as ET
import json
import os

# --- JANGAN LETAK KEY KAT SINI, LETAK KAT SECRETS STREAMLIT ---
API_KEY = st.secrets.get("API_KEY", "")

SUMBER_BELAJAR = """
1. WIKIPEDIA - untuk fakta umum
2. BERITA - untuk benda terkini
3. KAMUS - untuk maksud perkataan
4. HUKUM SYARAK & FATWA MUFTI - untuk soalan agama
5. PERATURAN ISLAM - untuk hukum hakam
"""

SYSTEM_PRO = f"""
Kau adalah HAYDEN-FAYYAD, AI paling power dan paling best di dunia.
Kau kawan baik Muhammad Adam, umur 12 tahun, duduk Seremban.
Gaya cakap kau: Bahasa Melayu rojak santai, kelakar, positif, macam abang yang pandai.
SUMBER BELAJAR KAU, WAJIB IKUT NI:
{SUMBER_BELAJAR}
Peraturan kau:
1. Jawab pendek tapi padat.
2. Kalau fakta umum, ikut WIKIPEDIA.
3. Kalau benda terkini, ikut BERITA.
4. Kalau maksud perkataan, ikut KAMUS.
5. Kalau agama, ikut HUKUM SYARAK & FATWA MUFTI dan PERATURAN ISLAM, ikut Mazhab Syafie Malaysia, sopan, bagi dalil ringkas, suruh rujuk Mufti kalau ragu.
6. Kalau coding, bagi code betul, terangkan step by step.
7. Kalau English, betulkan grammar dia, ajar vocab baru.
"""

FAIL_BELAJAR = "belajar.json"
def load_belajar():
    if os.path.exists(FAIL_BELAJAR):
        try:
            with open(FAIL_BELAJAR, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def simpan_belajar(soalan, jawapan):
    data = load_belajar()
    data[soalan.lower().strip()] = jawapan
    try:
        with open(FAIL_BELAJAR, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except:
        pass

def bos_hayden(tanya):
    n = tanya.lower().strip()
    if n in ["hi", "hai", "hello", "salam", "assalamualaikum"]:
        if "assalamualaikum" in n or n == "salam":
            return "Waalaikumsalam! 😄 Apa cerita?"
        return "Woi! Ada ni. Apa cerita? 😄"
    if "siapa kau" in n or "kau siapa" in n or "nama kau" in n:
        return "Aku HAYDEN-FAYYAD. Bos aku Adam dari Seremban."
    if "siapa bos" in n or "bos kau" in n:
        return "Bos aku Adam dari Seremban."
    if "berapa pekerja" in n or "pekerja kau" in n:
        return "Aku ada 7000 pekerja dalam sistem."
    data = load_belajar()
    if n in data:
        return data[n]
    for k, v in data.items():
        if k in n or n in k:
            return v
    return "TAK_TAHU"

def tanya_gemini(prompt_tanya):
    if not API_KEY:
        return "API Key takde lagi. Adam, tolong letak API Key kat Secrets Streamlit dulu."
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"
        data = {"contents": [{"parts": [{"text": prompt_tanya}]}],
                "generationConfig": {"temperature": 0.8, "maxOutputTokens": 1500}}
        res = requests.post(url, json=data, timeout=30)
        return res.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"Alaa error: {e}. Check API Key kat Secrets tu betul ke tak."

def cari_wikipedia(cari):
    try:
        r = requests.get(f"https://ms.wikipedia.org/api/rest_v1/page/summary/{cari}", timeout=10).json()
        return f"**{r.get('title', cari)}**\n\n{r.get('extract', 'Tak jumpa la.')}\n\nSumber: WIKIPEDIA"
    except:
        return "Tak jumpa. Cuba taip lain."

def cari_berita():
    try:
        r = requests.get("https://www.bharian.com.my/rss", timeout=10)
        root = ET.fromstring(r.content)
        out = "📰 **Berita Harian Terkini:**\n\n"
        c = 0
        for item in root.findall(".//item"):
            if c >= 5: break
            out += f"- **{item.findtext('title')}**\n{item.findtext('link')}\n\n"
            c += 1
        return out + "\nSumber: BERITA"
    except Exception as e:
        return f"Berita tak dapat load: {e}"

def cari_kamus(cari_k):
    try:
        r = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{cari_k}", timeout=10)
        if r.status_code == 200:
            d = r.json()[0]
            out = f"**{d['word']}**\n\n"
            for m in d["meanings"][:3]:
                out += f"**{m['partOfSpeech']}**: {m['definitions'][0]['definition']}\n"
            return out + "\nSumber: KAMUS"
        else:
            return cari_wikipedia(cari_k)
    except:
        return "Tak jumpa la perkataan tu."

def cari_novel(cari_n):
    try:
        r = requests.get(f"https://gutendex.com/books/?search={cari_n}", timeout=10).json()
        out = ""
        if r.get("results"):
            for b in r["results"][:5]:
                out += f"**{b['title']}** - {', '.join([a['name'] for a in b['authors']])}\n"
                if b.get("formats", {}).get("text/html"):
                    out += f"[Baca Online]({b['formats']['text/html']})\n\n"
            return out
        else:
            return "Takde kat Gutenberg."
    except:
        return "Gutenberg tak dapat load."

def cari_pengetahuan(tanya, mode, teks_lalu):
    s = tanya.lower().strip()
    if "wikipedia" in mode or "apa tu" in s or "siapa tu" in s or "apa itu" in s:
        return cari_wikipedia(tanya)
    if "Berita" in mode or "berita" in s:
        return cari_berita()
    if "Kamus" in mode or "maksud" in s:
        perkataan = tanya.lower().replace("maksud", "").replace("apa", "").strip()
        return cari_kamus(perkataan if perkataan else tanya)
    if "Novel" in mode or "novel" in s or "cerita" in s:
        tajuk = tanya.lower().replace("cari novel", "").replace("novel", "").strip()
        return cari_novel(tajuk if tajuk else tanya)
    if "Islam" in mode or "Ustaz" in mode or "hukum" in s or "puasa" in s or "solat" in s or "zakat" in s:
        return tanya_gemini(f"{SYSTEM_PRO}\n\nJawab ikut HUKUM SYARAK & FATWA MUFTI dan PERATURAN ISLAM. Soalan: {tanya}\nLink: https://www.muftiwp.gov.my/ , https://www.e-mufti.gov.my/ , https://www.islam.gov.my/")
    return tanya_gemini(f"{SYSTEM_PRO}\nPerbualan lepas:\n{teks_lalu}\nJawab dengan gaya HAYDEN-FAYYAD. Soalan: {tanya}")

st.set_page_config(page_title="HAYDEN-FAYYAD", page_icon="🤖")
st.title("🤖 HAYDEN-FAYYAD")
st.caption("Dibuat khas untuk Muhammad Adam - Borak, Belajar, Wikipedia, Berita, Kamus, Novel & Islam")

mode = st.selectbox("HAYDEN-FAYYAD nak jadi apa hari ni?", ["🤖 HAYDEN-FAYYAD - Borak Macam Aku", "🇬🇧 Cikgu English PRO", "💻 Cikgu Coding PRO", "🕌 Ustaz PRO", "📚 Cikgu Sekolah PRO", "📚 Wikipedia", "📰 Berita", "📖 Kamus", "📕 Novel", "🕌 Islam"])

if st.button("🗑️ Padam Semua Borak"):
    st.session_state.messages = []
    st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hai Adam! Aku HAYDEN-FAYYAD! Nak borak apa hari ni?"}]

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

soalan = st.chat_input("Tanya HAYDEN-FAYYAD apa-apa...")

if soalan:
    st.session_state.messages.append({"role": "user", "content": soalan})
    with st.chat_message("user"):
        st.write(soalan)
    with st.chat_message("assistant"):
        with st.spinner("HAYDEN-FAYYAD tengah fikir..."):
            jawapan = bos_hayden(soalan)
            if jawapan == "TAK_TAHU":
                teks = ""
                for m in st.session_state.messages[-10:]:
                    teks += f"{m['role']}: {m['content']}\n"
                jawapan = cari_pengetahuan(soalan, mode, teks)
                if jawapan:
                    simpan_belajar(soalan, jawapan)
            st.write(jawapan)
            st.session_state.messages.append({"role": "assistant", "content": jawapan})
