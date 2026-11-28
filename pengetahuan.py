import requests
import xml.etree.ElementTree as ET

SYSTEM_PRO = """
Kau adalah HAYDEN-FAYYAD, AI paling power.
Kau kawan baik Muhammad Adam, umur 12 tahun, duduk Seremban.
Gaya cakap kau: Bahasa Melayu rojak santai, kelakar, positif.
Kau boleh buat SEMUA benda: Borak, Cikgu English, Cikgu Coding, Ustaz, Cikgu Sekolah, Wikipedia, Berita, Kamus, Novel, Islam.
Peraturan:
1. Jawab pendek tapi padat.
2. Kalau fakta umum, ikut WIKIPEDIA.
3. Kalau benda terkini, ikut BERITA.
4. Kalau maksud perkataan, ikut KAMUS.
5. Kalau agama, ikut HUKUM SYARAK & FATWA MUFTI dan PERATURAN ISLAM, Mazhab Syafie Malaysia, sopan, bagi dalil ringkas.
6. Kalau coding, bagi code betul, terangkan step by step.
7. Kalau English, betulkan grammar dia, ajar vocab baru.
SUMBER BELAJAR KAU:
1. WIKIPEDIA
2. BERITA
3. KAMUS
4. HUKUM SYARAK & FATWA MUFTI
5. PERATURAN ISLAM
"""

def tanya_gemini(prompt_tanya, API_KEY):
    if not API_KEY:
        return "API Key takde lagi. Adam, letak API Key kat Secrets Streamlit dulu. Manage app > Settings > Secrets"
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"
        data = {"contents": [{"parts": [{"text": prompt_tanya}]}],
                "generationConfig": {"temperature": 0.8, "maxOutputTokens": 1500}}
        res = requests.post(url, json=data, timeout=30)
        j = res.json()
        if "error" in j:
            return f"Google tolak: {j['error'].get('message', j['error'])} - Key kau salah / dah expired. Buat Key baru kat AI Studio."
        return j["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"Alaa error: {e}"

def cari_wikipedia(cari):
    try:
        r = requests.get(f"https://ms.wikipedia.org/api/rest_v1/page/summary/{cari}", timeout=10).json()
        return f"**{r.get('title', cari)}**\n\n{r.get('extract', 'Tak jumpa la.')}\n\nSumber: WIKIPEDIA - Pekerja 1-1000"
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
        return out + "\nSumber: BERITA - Pekerja 1001-2000"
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
            return out + "\nSumber: KAMUS - Pekerja 2001-3000"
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
            return out + "\nSumber: NOVEL - Pekerja 3001-4000"
        else:
            return "Takde kat Gutenberg."
    except:
        return "Gutenberg tak dapat load."

def cari_pengetahuan(tanya, teks_lalu, API_KEY):
    s = tanya.lower().strip()
    if "apa tu" in s or "siapa tu" in s or "apa itu" in s or "wikipedia" in s:
        return cari_wikipedia(tanya)
    if "berita" in s:
        return cari_berita()
    if "maksud" in s:
        perkataan = tanya.lower().replace("maksud", "").replace("apa", "").strip()
        return cari_kamus(perkataan if perkataan else tanya)
    if "novel" in s or "cerita" in s:
        tajuk = tanya.lower().replace("cari novel", "").replace("novel", "").strip()
        return cari_novel(tajuk if tajuk else tanya)
    if "hukum" in s or "puasa" in s or "solat" in s or "zakat" in s or "islam" in s or "ustaz" in s:
        return tanya_gemini(f"{SYSTEM_PRO}\n\nJawab ikut HUKUM SYARAK & FATWA MUFTI dan PERATURAN ISLAM. Soalan: {tanya}", API_KEY)
    return tanya_gemini(f"{SYSTEM_PRO}\nPerbualan lepas:\n{teks_lalu}\nJawab dengan gaya HAYDEN-FAYYAD. Soalan: {tanya}", API_KEY)
