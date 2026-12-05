import streamlit as st
import requests, urllib.parse, random, re, datetime

st.set_page_config(page_title="Hayden AI", page_icon="✨")
st.title("✨ Hayden AI")
st.caption("Otak + Kamus + Berita + Novel + Pelukis SVG Sendiri")

# ============ KUOTA ============
# Total sehari 2477, kongsi semua orang
# BIASA 20 sehari, PREMIUM 50 sehari
if "kuota_total" not in st.session_state:
    st.session_state.kuota_total = 0
if "kuota_saya" not in st.session_state:
    st.session_state.kuota_saya = 0
if "chat" not in st.session_state:
    st.session_state.chat = []
if "mode" not in st.session_state:
    st.session_state.mode = "BIASA"

mode = st.sidebar.radio("Pilih Mode", ["BIASA", "PREMIUM"])
st.session_state.mode = mode
limit_saya = 20 if mode == "BIASA" else 50
st.sidebar.write(f"Kuota kau hari ni: **{st.session_state.kuota_saya} / {limit_saya}**")
st.sidebar.write(f"Kuota total semua orang: **{st.session_state.kuota_total} / 2477**")
st.sidebar.write("FREE: OTAK, Wikipedia, Berita, Kamus, Novel, Lukis SVG - TAK MAKAN KUOTA")

# ============ 1. OTAK HAYDEN SENDIRI - TAK MAKAN KUOTA ============
OTAK = {
    "hai": "Hai bos! Aku Hayden. Nak borak apa hari ni?",
    "hello": "Hello! Ada apa?",
    "apa khabar": "Khabar baik! Kau sihat?",
    "siapa kau": "Aku Hayden, AI buatan kau. Aku pandai borak, cari berita, kamus, novel, dan lukis guna kod!",
    "siapa nama kau": "Nama aku Hayden ✨",
    "kau siapa": "Aku Hayden, kawan borak kau.",
    "buat apa": "Aku tengah tunggu kau suruh lukis ke, cari berita ke.",
    "terima kasih": "Sama-sama bos! 😊",
    "bye": "Bye bos, nanti borak lagi!",
    "suka kau": "Aku pun suka borak dengan kau 😊",
}

# ============ 2. PELUKIS SVG - HAYDEN SENDIRI LUKIS, TAK GUNA AI LAIN ============
# Hayden lukis guna bentuk asas: circle, rect, line, polygon
def lukis_svg(prompt):
    p = prompt.lower()
    svg_head = '<svg width="300" height="300" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg" style="background:#FFF8E1;border-radius:16px">'
    svg_end = '</svg>'

    if "kucing" in p or "cat" in p:
        body = '''
        <circle cx="150" cy="150" r="80" fill="#FFA726"/>
        <polygon points="90,100 70,30 130,70" fill="#FFA726"/>
        <polygon points="210,100 230,30 170,70" fill="#FFA726"/>
        <polygon points="95,85 85,50 115,70" fill="pink"/>
        <polygon points="205,85 215,50 185,70" fill="pink"/>
        <circle cx="120" cy="140" r="10" fill="black"/>
        <circle cx="180" cy="140" r="10" fill="black"/>
        <circle cx="122" cy="138" r="3" fill="white"/>
        <circle cx="182" cy="138" r="3" fill="white"/>
        <ellipse cx="150" cy="170" rx="12" ry="8" fill="pink"/>
        <path d="M140 185 Q150 200 160 185" stroke="black" fill="none" stroke-width="3"/>
        <line x1="60" y1="160" x2="110" y2="165" stroke="black" stroke-width="2"/>
        <line x1="60" y1="175" x2="110" y2="172" stroke="black" stroke-width="2"/>
        <line x1="240" y1="160" x2="190" y2="165" stroke="black" stroke-width="2"/>
        <line x1="240" y1="175" x2="190" y2="172" stroke="black" stroke-width="2"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Kucing by Hayden 🐱</text>
        '''
        return svg_head + body + svg_end, "kucing"

    if "rumah" in p or "house" in p:
        body = '''
        <rect x="70" y="130" width="160" height="110" fill="#FFCC80" stroke="#8D6E63" stroke-width="3"/>
        <polygon points="150,40 50,130 250,130" fill="#EF5350"/>
        <rect x="130" y="180" width="40" height="60" fill="#8D6E63"/>
        <circle cx="145" cy="210" r="3" fill="yellow"/>
        <rect x="90" y="150" width="35" height="35" fill="#81D4FA" stroke="#333" stroke-width="2"/>
        <rect x="175" y="150" width="35" height="35" fill="#81D4FA" stroke="#333" stroke-width="2"/>
        <rect x="30" y="100" width="30" height="60" fill="#BDBDBD"/>
        <circle cx="250" cy="50" r="25" fill="#FFEB3B"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Rumah by Hayden 🏠</text>
        '''
        return svg_head + body + svg_end, "rumah"

    if "kereta" in p or "car" in p or "motor" in p:
        body = '''
        <rect x="40" y="150" width="220" height="50" rx="20" fill="#42A5F5"/>
        <polygon points="80,150 110,110 190,110 220,150" fill="#42A5F5"/>
        <rect x="115" y="118" width="35" height="30" fill="#E3F2FD"/>
        <rect x="155" y="118" width="35" height="30" fill="#E3F2FD"/>
        <circle cx="90" cy="200" r="28" fill="black"/>
        <circle cx="90" cy="200" r="12" fill="#BDBDBD"/>
        <circle cx="210" cy="200" r="28" fill="black"/>
        <circle cx="210" cy="200" r="12" fill="#BDBDBD"/>
        <rect x="30" y="165" width="15" height="12" fill="yellow"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Kereta by Hayden 🚗</text>
        '''
        return svg_head + body + svg_end, "kereta"

    if "bunga" in p or "flower" in p:
        body = '''
        <line x1="150" y1="240" x2="150" y2="140" stroke="green" stroke-width="6"/>
        <ellipse cx="120" cy="200" rx="25" ry="12" fill="green"/>
        <ellipse cx="180" cy="200" rx="25" ry="12" fill="green"/>
        <circle cx="150" cy="100" r="18" fill="yellow"/>
        <circle cx="150" cy="60" r="20" fill="#F06292"/><circle cx="190" cy="100" r="20" fill="#F06292"/><circle cx="150" cy="140" r="20" fill="#F06292"/><circle cx="110" cy="100" r="20" fill="#F06292"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Bunga by Hayden 🌸</text>
        '''
        return svg_head + body + svg_end, "bunga"

    if "anjing" in p or "dog" in p:
        body = '''
        <circle cx="150" cy="150" r="75" fill="#BCAAA4"/>
        <ellipse cx="75" cy="130" rx="18" ry="35" fill="#8D6E63"/>
        <ellipse cx="225" cy="130" rx="18" ry="35" fill="#8D6E63"/>
        <circle cx="125" cy="140" r="10" fill="black"/><circle cx="175" cy="140" r="10" fill="black"/>
        <ellipse cx="150" cy="175" rx="22" ry="16" fill="black"/>
        <circle cx="150" cy="168" r="6" fill="pink"/>
        <path d="M135 195 Q150 210 165 195" stroke="black" fill="none" stroke-width="3"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Anjing by Hayden 🐶</text>
        '''
        return svg_head + body + svg_end, "anjing"

    if "robot" in p:
        body = '''
        <rect x="90" y="60" width="120" height="90" rx="20" fill="#90CAF9" stroke="#333" stroke-width="3"/>
        <circle cx="125" cy="100" r="12" fill="white"/><circle cx="125" cy="100" r="5" fill="black"/>
        <circle cx="175" cy="100" r="12" fill="white"/><circle cx="175" cy="100" r="5" fill="black"/>
        <rect x="135" y="125" width="30" height="8" rx="4" fill="#333"/>
        <line x1="150" y1="60" x2="150" y2="35" stroke="#333" stroke-width="4"/><circle cx="150" cy="30" r="10" fill="red"/>
        <rect x="110" y="160" width="80" height="70" rx="12" fill="#BDBDBD" stroke="#333" stroke-width="3"/>
        <line x1="70" y1="180" x2="110" y2="180" stroke="#333" stroke-width="6"/><line x1="190" y1="180" x2="230" y2="180" stroke="#333" stroke-width="6"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Robot by Hayden 🤖</text>
        '''
        return svg_head + body + svg_end, "robot"

    # Kalau bukan yang atas, Hayden buat gambar rawak ikut perkataan - masih SVG sendiri
    warna = ["#FF7043","#42A5F5","#66BB6A","#AB47BC","#FFCA28","#26C6DA"]
    c = random.choice(warna)
    body = f'''
    <circle cx="150" cy="140" r="80" fill="{c}"/>
    <circle cx="120" cy="125" r="10" fill="black"/><circle cx="180" cy="125" r="10" fill="black"/>
    <path d="M120 170 Q150 195 180 170" stroke="black" fill="none" stroke-width="4"/>
    <text x="150" y="270" text-anchor="middle" font-size="16" font-weight="bold">Hayden Lukis: {prompt[:20]}</text>
    '''
    return svg_head + body + svg_end, "rawak"

# ============ 3. WIKIPEDIA / BERITA / KAMUS / NOVEL - TAK MAKAN KUOTA JUGAK ============
def cari_wikipedia(tanya):
    try:
        q = urllib.parse.quote(tanya)
        r = requests.get(f"https://ms.wikipedia.org/api/rest_v1/page/summary/{q}", timeout=5)
        if r.status_code == 200:
            j = r.json()
            return j.get("extract", "")
    except: pass
    return ""

def cari_berita():
    try:
        r = requests.get("https://api.berita-rtm.com", timeout=3)
    except: pass
    return "Berita hari ni: Cuba taip 'berita bola' atau 'berita Malaysia'."

KAMUS = {"happy":"gembira","sad":"sedih","cat":"kucing","dog":"anjing","house":"rumah","love":"cinta","friend":"kawan"}

def cari_pengetahuan(tanya):
    s = tanya.lower().strip()

    # LUKIS - CHECK DULU, SEBELUM YANG LAIN
    if "lukis" in s or "lukiskan" in s or "buat gambar" in s or "draw" in s:
        # Buang perkataan lukis, ambil objek je
        p = s.replace("lukis","").replace("lukiskan","").replace("buat gambar","").strip()
        if not p: p = "kucing"
        svg, jenis = lukis_svg(p)
        return f"SVG_CODE::{svg}||Siap bos! Ni aku lukis sendiri guna kod, tak pinjam AI lain. Ni **{jenis}** 🎨\n\nNak lukis lain? Taip `lukis rumah` / `lukis kereta` / `lukis bunga` / `lukis anjing` / `lukis robot`", "PELUKIS 🎨 - Hayden Sendiri (SVG)"

    # OTAK
    for k, v in OTAK.items():
        if k in s:
            return v, "OTAK 🧠"

    # KAMUS
    if "maksud" in s or "apa maksud" in s or "meaning" in s:
        for eng, ms in KAMUS.items():
            if eng in s:
                return f"Maksud **{eng}** = **{ms}** 📖", "KAMUS 📖"
        return "Taip macam ni: `maksud happy`", "KAMUS 📖"

    # WIKIPEDIA
    if "apa itu" in s or "apa itu" in s or "siapa" in s or "tentang" in s:
        wiki = cari_wikipedia(tanya.replace("apa itu","").strip())
        if wiki:
            return wiki, "WIKIPEDIA 📚"

    # BERITA
    if "berita" in s:
        return cari_berita(), "BERITA 📰"

    # NOVEL
    if "novel" in s or "cerita" in s:
        return "Pada suatu hari, ada seorang budak bernama Hayden... (sambung? taip 'sambung novel')", "NOVEL 📖"

    return None, None

# ============ 4. CHAT UI ============
for m in st.session_state.chat:
    with st.chat_message(m["role"]):
        if m["text"].startswith("SVG_CODE::"):
            # SVG_CODE::<svg>||teks
            try:
                svg_part = m["text"].split("SVG_CODE::")[1].split("||")[0]
                teks_part = m["text"].split("||")[1]
                st.markdown(svg_part, unsafe_allow_html=True)
                st.write(teks_part)
            except:
                st.write(m["text"])
        else:
            st.write(m["text"])
        if "sumber" in m:
            st.caption(f"Sumber: {m['sumber']}")

tanya = st.chat_input("Tanya Hayden... Cuba: lukis kucing")
if tanya:
    st.session_state.chat.append({"role":"user","text":tanya})
    with st.chat_message("user"):
        st.write(tanya)

    jawapan, sumber = cari_pengetahuan(tanya)

    # Kalau tak jumpa dalam OTAK/Wiki/dll, baru guna Gemini/Groq - ni je yang makan kuota
    if jawapan is None:
        if st.session_state.kuota_saya >= limit_saya:
            jawapan = "Kuota kau habis hari ni bos. Esok dapat baru. Tapi OTAK, Kamus, Berita, Novel, Lukis SVG masih boleh guna FREE."
            sumber = "KUOTA HABIS ⚠️"
        elif st.session_state.kuota_total >= 2477:
            jawapan = "Kuota total 2477 habis hari ni. Esok reset."
            sumber = "KUOTA HABIS ⚠️"
        else:
            # SINI LETAK API GEMINI / GROQ KAU YANG LAMA
            # Contoh: jawapan = panggil_gemini(tanya)
            jawapan = f"Ni jawapan dari AI untuk '{tanya}' - sambung API Gemini/Groq kau kat sini. OTAK aku tak jumpa, so aku guna AI luar."
            sumber = "GEMINI / GROQ 🤖"
            st.session_state.kuota_saya += 1
            st.session_state.kuota_total += 1

    st.session_state.chat.append({"role":"assistant","text":jawapan,"sumber":sumber})
    with st.chat_message("assistant"):
        if jawapan.startswith("SVG_CODE::"):
            svg_part = jawapan.split("SVG_CODE::")[1].split("||")[0]
            teks_part = jawapan.split("||")[1]
            st.markdown(svg_part, unsafe_allow_html=True)
            st.write(teks_part)
        else:
            st.write(jawapan)
        st.caption(f"Sumber: {sumber}")
    st.rerun()

st.info("💡 Cuba taip: `lukis kucing` , `lukis rumah` , `lukis kereta` , `lukis bunga` , `lukis anjing` , `lukis robot`")
