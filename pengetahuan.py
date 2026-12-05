import streamlit as st
import json, os, time, re, random, string, urllib.request, urllib.parse, difflib
import xml.etree.ElementTree as ET
import requests
from datetime import datetime, timedelta
st.set_page_config(page_title="Hayden AI")
FAIL_KOD = "kod.json"
FAIL_OTAK = "belajar.json"
FAIL_CHAT_GROUP = "chat.json"
FAIL_TOPIK_GROUP = "topik_group.json"
FAIL_RECENTS = "recents.json"
try:
    from extra_streamlit_components import CookieManager
    cookie_mgr = CookieManager()
    ADA_COOKIE = True
except:
    ADA_COOKIE = False
    cookie_mgr = None
ADMIN_KOD = "170511"
ADMIN_NAMA = ["adam", "acap"]
def load_otak():
    if not os.path.exists(FAIL_OTAK): return []
    try:
        with open(FAIL_OTAK, "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, list) else []
    except: return []
def save_otak(d):
    with open(FAIL_OTAK, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
def bersih_teks(t):
    t = t.lower().strip()
    t = re.sub(r'[^a-z0-9\s]', '', t)
    return re.sub(r'\s+', ' ', t)
def cari_dalam_otak(q):
    otak = load_otak()
    if not otak: return None
    qb = bersih_teks(q)
    if not qb: return None
    for x in otak:
        if bersih_teks(x.get("soalan","")) == qb:
            return x.get("jawapan","")
    senarai = [bersih_teks(x.get("soalan","")) for x in otak]
    cutoff = 0.40 if len(qb) <= 10 else 0.55
    padan = difflib.get_close_matches(qb, senarai, n=1, cutoff=cutoff)
    if padan:
        for x in otak:
            if bersih_teks(x.get("soalan","")) == padan[0]:
                return x.get("jawapan","")
    for x in otak:
        s = bersih_teks(x.get("soalan",""))
        if s and (qb in s or s in qb) and len(qb) >= 3:
            return x.get("jawapan","")
    return None
def simpan_ke_otak(q, j):
    if len(q.strip()) < 2 or len(j.strip()) < 2: return
    if "API key" in j or "secrets" in j.lower(): return
    otak = load_otak()
    qb = bersih_teks(q)
    for x in otak:
        if bersih_teks(x.get("soalan","")) == qb:
            if len(j) > len(x.get("jawapan","")):
                x["jawapan"] = j
                save_otak(otak)
            return
    otak.append({"soalan": q.strip(), "jawapan": j.strip(), "masa": time.time()})
    if len(otak) > 5000: otak = otak[-5000:]
    save_otak(otak)
# ===== CODE PENGETAHUAN KAU - START =====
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
def cari_wikipedia_pengetahuan(cari):
    try:
        # FIX: kena quote, kalau tak space buat error
        qq = cari.lower()
        for buang in ["apa tu", "siapa tu", "apa itu", "wikipedia", "cerita pasal", "tentang"]:
            qq = qq.replace(buang, "").strip()
        if not qq: qq = cari
        # Cari tajuk dulu, baru ambil summary - lagi tepat
        for lang in ["ms", "en"]:
            try:
                r = requests.get(f"https://{lang}.wikipedia.org/w/api.php?action=opensearch&search={urllib.parse.quote(qq)}&limit=1&namespace=0&format=json", timeout=10).json()
                if not r[1]: continue
                tajuk = r[1][0]
                d = requests.get(f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(tajuk)}", timeout=10).json()
                if d.get("extract"):
                    ayat = d["extract"].split(". ")
                    pendek = ". ".join(ayat[:2])
                    if not pendek.endswith("."): pendek += "."
                    return f"**{d.get('title', tajuk)}**\n\n{pendek}\n\nSumber: WIKIPEDIA"
            except: continue
        return None
    except: return None
def cari_berita_pengetahuan():
    try:
        # Cuba BHarian dulu macam code kau
        try:
            r = requests.get("https://www.bharian.com.my/rss", timeout=10)
            root = ET.fromstring(r.content)
            out = "📰 **Berita Harian Terkini:**\n\n"
            c = 0
            for item in root.findall(".//item"):
                if c >= 5: break
                out += f"- **{item.findtext('title')}**\n{item.findtext('link')}\n\n"
                c += 1
            if c > 0: return out + "\nSumber: BERITA - Berita Harian"
        except: pass
        # FIX: Kalau BHarian down, backup Google News Malaysia
        r = requests.get("https://news.google.com/rss/search?q=Malaysia&hl=ms&gl=MY&ceid=MY:ms", timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(r.content)
        out = "📰 **Berita Terkini Malaysia:**\n\n"
        c = 0
        for item in root.findall(".//item"):
            if c >= 5: break
            out += f"- **{item.findtext('title')}**\n\n"
            c += 1
        if c > 0: return out + "\nSumber: BERITA - Google News"
        return None
    except: return None
def cari_berita_keyword(keyword):
    try:
        r = requests.get(f"https://news.google.com/rss/search?q={urllib.parse.quote(keyword)}&hl=ms&gl=MY&ceid=MY:ms", timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(r.content)
        out = f"📰 **Berita terkini pasal {keyword}:**\n\n"
        c = 0
        for item in root.findall(".//item"):
            if c >= 5: break
            out += f"- **{item.findtext('title')}**\n\n"
            c += 1
        if c > 0: return out + "\nSumber: BERITA"
        return None
    except: return None
def cari_kamus(cari_k):
    try:
        # FIX: buang space, ambil 1 perkataan je
        cari_k = cari_k.strip().split()[0] if cari_k.strip() else ""
        if not cari_k: return None
        r = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{urllib.parse.quote(cari_k)}", timeout=10)
        if r.status_code == 200:
            d = r.json()[0]
            out = f"**{d['word']}**\n\n"
            for m in d["meanings"][:3]:
                out += f"**{m['partOfSpeech']}**: {m['definitions'][0]['definition']}\n"
            return out + "\nSumber: KAMUS"
        else:
            return cari_wikipedia_pengetahuan(cari_k)
    except: return None
def cari_novel(cari_n):
    try:
        if not cari_n.strip(): return None
        r = requests.get(f"https://gutendex.com/books/?search={urllib.parse.quote(cari_n)}", timeout=10).json()
        out = ""
        if r.get("results"):
            for b in r["results"][:5]:
                out += f"**{b['title']}** - {', '.join([a['name'] for a in b['authors']])}\n"
                if b.get("formats", {}).get("text/html"):
                    out += f"[Baca Online]({b['formats']['text/html']})\n\n"
            return out + "\nSumber: NOVEL - Gutenberg"
        else:
            return "Takde kat Gutenberg."
    except: return None
def cari_pengetahuan(tanya, teks_lalu, api_key_gemini):
    s = tanya.lower().strip()
    # WIKIPEDIA
    if "apa tu" in s or "siapa tu" in s or "apa itu" in s or "wikipedia" in s:
        j = cari_wikipedia_pengetahuan(tanya)
        if j: return j, "WIKIPEDIA 📚"
    # BERITA - kalau ada keyword, cari keyword tu, kalau takde, berita umum
    if "berita" in s:
        keyword = s.replace("berita", "").replace("terkini", "").replace("hari ni", "").replace("hari ini", "").strip()
        j = cari_berita_keyword(keyword) if len(keyword) >= 2 else cari_berita_pengetahuan()
        if j: return j, "BERITA 📰"
    # KAMUS
    if "maksud" in s:
        perkataan = tanya.lower().replace("maksud", "").replace("apa", "").strip()
        j = cari_kamus(perkataan if perkataan else tanya)
        if j: return j, "KAMUS 📖"
    # NOVEL
    if "novel" in s or "cerita" in s:
        tajuk = tanya.lower().replace("cari novel", "").replace("novel", "").replace("cerita", "").strip()
        j = cari_novel(tajuk if tajuk else tanya)
        if j: return j, "NOVEL 📖"
    # HUKUM / ISLAM - bagi ke Gemini dengan SYSTEM_PRO
    if "hukum" in s or "puasa" in s or "solat" in s or "zakat" in s or "islam" in s or "ustaz" in s:
        return None, "HUKUM"  # Nanti tanya_hayden akan handle dengan SYSTEM_PRO
    return None, None
# ===== CODE PENGETAHUAN KAU - END =====
def hayden_self_heal():
    for fail, deflt in [(FAIL_OTAK, []), (FAIL_KOD, {}), (FAIL_CHAT_GROUP, []), (FAIL_RECENTS, {})]:
        if not os.path.exists(fail):
            with open(fail, "w", encoding="utf-8") as f: json.dump(deflt, f)
        else:
            try:
                with open(fail, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    if type(d) != type(deflt): raise ValueError("rosak")
            except:
                try: os.rename(fail, f"{fail}.rosak-{int(time.time())}")
                except: pass
                with open(fail, "w", encoding="utf-8") as f: json.dump(deflt, f)
    try:
        otak = load_otak()
        bersih = [x for x in otak if isinstance(x, dict) and len(x.get("soalan","")) >= 2 and len(x.get("jawapan","")) >= 2]
        if len(bersih) != len(otak): save_otak(bersih)
    except: pass
try: hayden_self_heal()
except: pass
def load_kod():
    if not os.path.exists(FAIL_KOD): return {}
    try:
        with open(FAIL_KOD, "r") as f: return json.load(f)
    except: return {}
def save_kod(d):
    with open(FAIL_KOD, "w") as f: json.dump(d, f)
def buat_kod_baru(hari=14, jenis="BIASA"):
    prefix = "PREMIUM-" if jenis=="PREMIUM" else "HAYDEN-"
    kod = prefix + "".join(random.choice(string.ascii_uppercase+string.digits) for _ in range(4))
    semua = load_kod()
    semua[kod] = {"status":"BELUM GUNA","used_by":"","created":time.time(),"expiry":0,"hari":hari,"jenis":jenis}
    save_kod(semua)
    return kod
def check_user_aktif(nama):
    if nama.lower().strip() in ADMIN_NAMA: return True, 999
    semua = load_kod()
    for kod, info in semua.items():
        if info.get("used_by","").lower()==nama.lower().strip() and info.get("status")=="DAH GUNA":
            baki = (info.get("expiry",0)-time.time())/86400
            if baki > 0: return True, int(baki)+1
            else: info["status"]="DAH EXPIRED"; save_kod(semua)
    return False, 0
def get_jenis_user(nama):
    if nama.lower().strip() in ADMIN_NAMA: return "ADMIN"
    semua = load_kod()
    for kod, info in semua.items():
        if info.get("used_by","").lower()==nama.lower().strip() and info.get("status")=="DAH GUNA":
            return info.get("jenis","BIASA")
    return "BIASA"
def guna_kod(kod_input, nama):
    kod_input = kod_input.strip().upper()
    semua = load_kod()
    if kod_input not in semua: return False, "Kod tak wujud.", "BIASA"
    info = semua[kod_input]
    if info.get("status")=="DAH GUNA": return False, f"Kod ni DAH TERBAKAR! Dah guna oleh {info.get('used_by','')}. Beli kod baru.", "BIASA"
    if info.get("status")=="DAH EXPIRED": return False, "Kod dah expired.", "BIASA"
    hari = info.get("hari",14); jenis = info.get("jenis","BIASA")
    info["status"]="DAH GUNA"; info["used_by"]=nama.strip(); info["expiry"]=time.time()+(hari*86400)
    semua[kod_input]=info; save_kod(semua)
    return True, f"Ngam! Kod {jenis} aktif {hari} hari.", jenis
def load_chat_group():
    if not os.path.exists(FAIL_CHAT_GROUP): return []
    try:
        with open(FAIL_CHAT_GROUP, "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, list) else []
    except: return []
def save_chat_group(c):
    with open(FAIL_CHAT_GROUP, "w", encoding="utf-8") as f: json.dump(c[-100:], f, ensure_ascii=False)
def load_topik_group():
    if not os.path.exists(FAIL_TOPIK_GROUP): return {"topik":""}
    try:
        with open(FAIL_TOPIK_GROUP, "r") as f: return json.load(f)
    except: return {"topik":""}
def save_topik_group(topik):
    with open(FAIL_TOPIK_GROUP, "w") as f: json.dump({"topik":topik}, f)
def load_recents(nama):
    if not os.path.exists(FAIL_RECENTS): return []
    try:
        with open(FAIL_RECENTS, "r", encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict): return d.get(nama.lower(), [])
            return []
    except: return []
def save_recents(nama, senarai):
    try:
        with open(FAIL_RECENTS, "r", encoding="utf-8") as f: d = json.load(f)
        if not isinstance(d, dict): d = {}
    except: d = {}
    d[nama.lower()] = senarai[-20:]
    with open(FAIL_RECENTS, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
def tambah_recent(nama, tajuk, chat_list):
    if not chat_list: return
    senarai = load_recents(nama)
    for s in senarai:
        if s.get("id") == st.session_state.chat_id:
            s["tajuk"] = tajuk; s["chat"] = chat_list; s["masa"] = time.time()
            save_recents(nama, senarai); return
    senarai.insert(0, {"id": st.session_state.chat_id, "tajuk": tajuk, "chat": chat_list, "masa": time.time()})
    save_recents(nama, senarai[:20])
def buat_tajuk_auto(msg_pertama):
    t = msg_pertama.strip()
    tajuk = " ".join(t.split()[:5])
    if len(tajuk) > 35: tajuk = tajuk[:35]
    return tajuk[0].upper() + tajuk[1:] if tajuk else "Chat Baru"
def simpan_cookie(nama, umur, hari=365, jenis="BIASA"):
    if not ADA_COOKIE: return
    try:
        exp = datetime.now()+timedelta(days=hari)
        cookie_mgr.set("hayden_nama", nama, expires_at=exp, key="set_nama")
        cookie_mgr.set("hayden_umur", str(int(umur)), expires_at=exp, key="set_umur")
        cookie_mgr.set("hayden_jenis", jenis, expires_at=exp, key="set_jenis")
    except: pass
def padam_cookie():
    if not ADA_COOKIE: return
    try:
        cookie_mgr.delete("hayden_nama"); cookie_mgr.delete("hayden_umur"); cookie_mgr.delete("hayden_jenis")
    except: pass
for k, v in [("profile_done", False), ("nama_pengguna", ""), ("umur_pengguna", 0), ("is_premium", False), ("is_admin", False), ("chat_biasa", []), ("login_nama", ""), ("login_umur", 0), ("cookie_dibaca", False), ("admin_mode", "PREMIUM"), ("mode_chat", "biasa"), ("chat_id", str(int(time.time()))), ("tajuk_chat", "Chat Baru")]: st.session_state.setdefault(k, v)
if st.session_state.is_premium:
    st.markdown("""<style>[data-testid="stAppViewContainer"]{background: linear-gradient(135deg,#0000CC 0%, #3B00FF 40%, #7B00FF 75%, #B800FF 100%) !important;}[data-testid="stSidebar"]{background:#1400A0 !important;}[data-testid="stSidebar"] *{color:#FFD700 !important;} [data-testid="stChatMessage"]{background:rgba(0,0,0,0.35) !important; border-radius:15px !important; border:1px solid #FFD700 !important;} h1,h2,h3,p,span,div{color:#FFD700 !important;} [data-testid="stChatMessage"] p{color:#FFD700 !important;} input,textarea{color:#FFD700 !important; background-color:rgba(0,0,0,0.5) !important; caret-color:#FFD700 !important;} [data-testid="stChatInput"]{background-color:rgba(0,0,0,0.5) !important;} [data-testid="stChatInput"] *{color:#FFD700 !important;} input::placeholder,textarea::placeholder{color:rgba(255,215,0,0.6) !important;}</style>""", unsafe_allow_html=True)
    st.title("Hayden AI - PREMIUM 👑" if st.session_state.mode_chat=="biasa" else "Hayden AI - GROUP CHAT 💬")
else:
    st.markdown("""<style>[data-testid="stAppViewContainer"]{background: linear-gradient(135deg,#001AFF,#005CFF,#00C6FF) !important;}[data-testid="stSidebar"]{background:#0033CC !important;}[data-testid="stSidebar"] *{color:white !important;} [data-testid="stChatMessage"]{background:rgba(0,0,0,0.35) !important; border-radius:15px !important; border:1px solid white !important;} h1,h2,h3,p,span,div{color:white !important;} [data-testid="stChatMessage"] p{color:white !important;} input,textarea{color:white !important; background-color:rgba(0,0,0,0.4) !important; caret-color:white !important;} [data-testid="stChatInput"]{background-color:rgba(0,0,0,0.4) !important;} [data-testid="stChatInput"] *{color:white !important;} input::placeholder,textarea::placeholder{color:rgba(255,255,255,0.6) !important;}</style>""", unsafe_allow_html=True)
    st.title("Hayden AI - BIASA" if st.session_state.mode_chat=="biasa" else "Hayden AI - GROUP CHAT 💬")
if ADA_COOKIE and not st.session_state.profile_done and not st.session_state.cookie_dibaca:
    try:
        time.sleep(0.5)
        c_nama = cookie_mgr.get("hayden_nama"); c_umur = cookie_mgr.get("hayden_umur"); c_jenis = cookie_mgr.get("hayden_jenis")
        if c_nama and c_umur:
            aktif,baki = check_user_aktif(str(c_nama))
            if aktif:
                st.session_state.nama_pengguna=str(c_nama); st.session_state.umur_pengguna=int(float(str(c_umur)))
                st.session_state.is_admin = str(c_nama).lower() in ADMIN_NAMA
                st.session_state.is_premium = (str(c_jenis)=="PREMIUM") if st.session_state.is_admin else (str(c_jenis)=="PREMIUM" or get_jenis_user(str(c_nama))=="PREMIUM")
                st.session_state.profile_done=True; st.session_state.cookie_dibaca=True; st.rerun()
            else:
                padam_cookie(); st.session_state.cookie_dibaca=True; st.session_state.login_nama=str(c_nama); st.session_state.login_umur=int(float(str(c_umur)))
        else: st.session_state.cookie_dibaca=True
    except: st.session_state.cookie_dibaca=True
if not st.session_state.profile_done:
    st.subheader("Hai, aku Hayden AI 👋")
    st.write("BIASA: RM1 Seminggu | PREMIUM 👑: RM5 Seminggu")
    st.write("### 1️⃣ Nama Kau")
    nama_in = st.text_input("Nama:", value=st.session_state.login_nama, placeholder="Contoh: Ali")
    st.write("### 2️⃣ Umur Kau")
    umur_in = st.number_input("Umur:", min_value=0, max_value=100, step=1, value=int(st.session_state.login_umur) if st.session_state.login_umur else 0)
    st.write("### 3️⃣ Kod Pembayaran")
    is_admin_nama = nama_in.strip().lower() in ADMIN_NAMA
    if is_admin_nama:
        st.success("✅ Selamat datang bos!")
        st.session_state.admin_mode = "PREMIUM"
    else:
        if nama_in.strip():
            aktif_c,baki_c = check_user_aktif(nama_in.strip())
            if aktif_c: st.success(f"✅ {nama_in.strip()} dah aktif lagi {baki_c} hari. Tak payah isi kod.")
            else: st.info("Isi kod baru kat bawah.")
    kod_in = st.text_input("Kod Pembayaran (kalau ada):", placeholder="Masukkan Kod...", type="password")
    if st.button("Mula Borak 🚀", use_container_width=True):
        nama_b = nama_in.strip(); kod_b = kod_in.strip()
        if len(nama_b)<2: st.error("Nama kena 2 huruf ke atas")
        elif umur_in<=0: st.error("Isi umur betul")
        elif umur_in<13: st.error("Kena 13 ke atas")
        elif nama_b.lower() in ADMIN_NAMA:
            if kod_b != ADMIN_KOD: st.error("Kod salah!")
            else:
                nak_premium = (st.session_state.admin_mode == "PREMIUM")
                st.session_state.nama_pengguna=nama_b; st.session_state.umur_pengguna=int(umur_in)
                st.session_state.is_admin=True; st.session_state.is_premium=nak_premium
                st.session_state.profile_done=True; st.session_state.cookie_dibaca=True
                simpan_cookie(nama_b,int(umur_in),365,"PREMIUM" if nak_premium else "BIASA")
                st.success("Selamat datang bos!"); time.sleep(0.5); st.rerun()
        else:
            aktif,baki_h = check_user_aktif(nama_b)
            if aktif:
                jenis_l = get_jenis_user(nama_b)
                st.session_state.nama_pengguna=nama_b; st.session_state.umur_pengguna=int(umur_in); st.session_state.is_admin=False; st.session_state.is_premium=(jenis_l=="PREMIUM"); st.session_state.profile_done=True; st.session_state.cookie_dibaca=True; simpan_cookie(nama_b,int(umur_in),baki_h,jenis_l); st.success(f"Selamat datang balik {nama_b}! Aktif lagi {baki_h} hari."); time.sleep(0.5); st.rerun()
            else:
                if not kod_b: st.error("Kod kau dah habis / belum aktif. Isi Kod Pembayaran baru.")
                else:
                    ok,msg,jenis_b = guna_kod(kod_b, nama_b)
                    if ok:
                        st.session_state.nama_pengguna=nama_b; st.session_state.umur_pengguna=int(umur_in); st.session_state.is_admin=False; st.session_state.is_premium=(jenis_b=="PREMIUM"); st.session_state.profile_done=True; st.session_state.cookie_dibaca=True; simpan_cookie(nama_b,int(umur_in),14,jenis_b); st.success(msg); time.sleep(0.5); st.rerun()
                    else: st.error(msg)
    st.write("Tak ada kod? Chat Adam / Acap.")
    st.stop()
if st.session_state.nama_pengguna.lower() not in ADMIN_NAMA:
    aktif2,_ = check_user_aktif(st.session_state.nama_pengguna)
    if not aktif2:
        st.error("Tempoh kau dah habis! Isi Kod Baru kat bawah.")
        kod_baru = st.text_input("Kod Baru:", placeholder="Masukkan Kod...", type="password")
        if st.button("Aktifkan Kod Baru"):
            ok,msg,jenis_b = guna_kod(kod_baru, st.session_state.nama_pengguna)
            if ok:
                st.session_state.is_premium=(jenis_b=="PREMIUM"); simpan_cookie(st.session_state.nama_pengguna, st.session_state.umur_pengguna,14,jenis_b); st.success(msg); st.rerun()
            else: st.error(msg)
        st.stop()
IS_ADMIN = st.session_state.get("is_admin", False) or st.session_state.nama_pengguna.lower().strip() in ADMIN_NAMA
if st.session_state.mode_chat=="group":
    st.caption(f"💬 GROUP CHAT | Adam + Acap + Hayden | Otak: {len(load_otak())} soalan")
elif IS_ADMIN:
    st.caption(f"🔒 ADMIN {st.session_state.nama_pengguna} | Mode: {'PREMIUM 👑' if st.session_state.is_premium else 'BIASA'} | Otak: {len(load_otak())} soalan")
else:
    st.caption(f"👑 PREMIUM | Kau: {st.session_state.nama_pengguna} | Otak: {len(load_otak())} soalan" if st.session_state.is_premium else f"BIASA | Kau: {st.session_state.nama_pengguna} | Otak: {len(load_otak())} soalan")
try:
    GEMINI_BIASA = str(st.secrets.get("GEMINI_API_KEY","")).strip()
    GEMINI_PREMIUM = str(st.secrets.get("GEMINI_API_KEY2","")).strip()
    GROQ_KEYS = [str(st.secrets.get(k,"")).strip() for k in ["GROQ_API_KEY","GROQ_API_KEY2"] if len(str(st.secrets.get(k,"")).strip())>10]
    CF_ACCOUNT = str(st.secrets.get("CLOUDFLARE_ACCOUNT_ID","")).strip()
    CF_TOKEN = str(st.secrets.get("CLOUDFLARE_API_TOKEN","")).strip()
except:
    GEMINI_BIASA=""; GEMINI_PREMIUM=""; GROQ_KEYS=[]; CF_ACCOUNT=""; CF_TOKEN=""
def buat_prompt(q, mode="biasa"):
    # Guna SYSTEM_PRO kau untuk semua jawapan Gemini/Groq - baru gaya HAYDEN-FAYYAD tu jadi
    base = SYSTEM_PRO + f"\nPengguna {st.session_state.nama_pengguna} umur {st.session_state.umur_pengguna}. "
    if mode=="group":
        tg = load_topik_group()
        base += f"Ini GROUP CHAT Adam + Acap + Hayden. Topik group: {tg.get('topik','')}. Jawab macam dalam group, mesra, panggil Adam bos, Acap assistant. "
    base += "Jangan bagi API key / secrets. Soalan: " + q
    return base
def tanya_gemini(q, key, mode="biasa"):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
        body = {"contents":[{"parts":[{"text": buat_prompt(q, mode)}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d = json.loads(res.read().decode())
            return d["candidates"][0]["content"]["parts"][0]["text"]
    except: return None
def tanya_groq(q, mode="biasa"):
    for key in GROQ_KEYS:
        try:
            url="https://api.groq.com/openai/v1/chat/completions"
            body={"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":buat_prompt(q, mode)}],"temperature":0.7}
            req=urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as res:
                d=json.loads(res.read().decode()); return d["choices"][0]["message"]["content"]
        except: continue
    return None
def tanya_cf(q, mode="biasa"):
    if not st.session_state.is_premium or not CF_ACCOUNT or not CF_TOKEN: return None
    try:
        url=f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast"
        body={"messages":[{"role":"user","content":buat_prompt(q, mode)}]}
        req=urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json","Authorization":f"Bearer {CF_TOKEN}"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d=json.loads(res.read().decode()); return d["result"]["response"]
    except: return None
def tanya_hayden(q, mode="biasa"):
    for cubaan in range(3):
        try:
            if mode=="biasa":
                j = cari_dalam_otak(q)
                if j: return j, "OTAK HAYDEN 🧠"
            # Pengetahuan kau - Wikipedia / Berita / Kamus / Novel dulu, jimat kuota
            j_pengetahuan, sumber_pengetahuan = cari_pengetahuan(q, "", GEMINI_BIASA)
            if j_pengetahuan:
                if mode=="biasa": simpan_ke_otak(q, j_pengetahuan)
                return j_pengetahuan, sumber_pengetahuan
            # Kalau soalan hukum / islam, suruh Gemini ikut SYSTEM_PRO hukum
            is_hukum = any(k in q.lower() for k in ["hukum", "puasa", "solat", "zakat", "islam", "ustaz"])
            keys = []
            if st.session_state.is_premium or mode=="group":
                if GEMINI_PREMIUM: keys.append(GEMINI_PREMIUM)
                if GEMINI_BIASA: keys.append(GEMINI_BIASA)
            else:
                if GEMINI_BIASA: keys.append(GEMINI_BIASA)
            for k in keys:
                # Kalau hukum, tambah arahan hukum kat depan prompt
                qq = f"{SYSTEM_PRO}\nJawab ikut HUKUM SYARAK & FATWA MUFTI dan PERATURAN ISLAM, Mazhab Syafie Malaysia, sopan, bagi dalil ringkas. Soalan: {q}" if is_hukum else q
                j = tanya_gemini(qq, k, mode)
                if j:
                    if mode=="biasa": simpan_ke_otak(q, j)
                    return j, "GEMINI - HUKUM SYARAK" if is_hukum else ("GEMINI - Dah simpan kat otak" if mode=="biasa" else "GEMINI")
            j = tanya_groq(q, mode)
            if j:
                if mode=="biasa": simpan_ke_otak(q, j)
                return j, "GROQ"
            j = tanya_cf(q, mode)
            if j: return j, "CLOUDFLARE"
            if mode=="biasa":
                j2 = cari_dalam_otak(q)
                if j2: return j2, "OTAK HAYDEN 🧠"
            return "Semua API habis. Cuba lagi esok.", "GAGAL"
        except Exception as e:
            print(f"Hayden crash {cubaan+1}:", e)
            hayden_self_heal(); time.sleep(1); continue
    return "Hayden pening sikit, dia tengah betulkan diri dia. Cuba tanya lagi.", "SELF-HEAL"
st.sidebar.title("Hayden AI")
st.sidebar.write(f"Kau: {st.session_state.nama_pengguna}")
st.sidebar.write("### Projects")
st.sidebar.write("No projects")
if st.sidebar.button("➕ Chat Baru", use_container_width=True):
    st.session_state.chat_biasa = []; st.session_state.chat_id = str(int(time.time())); st.session_state.tajuk_chat = "Chat Baru"; st.session_state.mode_chat = "biasa"; st.rerun()
st.sidebar.write("### Recents")
recents_saya = load_recents(st.session_state.nama_pengguna)
if not recents_saya:
    st.sidebar.write("Belum ada chat lagi. Borak la dulu.")
else:
    for r in recents_saya[:10]:
        tajuk_papar = r.get("tajuk","Chat Baru")
        label = f"• {tajuk_papar}" if r.get("id") != st.session_state.chat_id else f"▶ {tajuk_papar}"
        if st.sidebar.button(label, key=f"recent_{r.get('id')}"):
            st.session_state.chat_biasa = r.get("chat", []); st.session_state.chat_id = r.get("id"); st.session_state.tajuk_chat = tajuk_papar; st.session_state.mode_chat = "biasa"; st.rerun()
st.sidebar.write("---")
st.sidebar.write(f"🧠 Otak: {len(load_otak())} soalan | 📚 Wikipedia | 📰 Berita | 📖 Kamus | 📖 Novel | 🕌 Hukum")
if IS_ADMIN:
    st.sidebar.write("---")
    st.sidebar.write("### 🔒 ADMIN")
    st.sidebar.write(f"Mode Admin: {st.session_state.admin_mode}")
    if st.sidebar.button("Tukar Mode Admin"):
        st.session_state.admin_mode = "BIASA" if st.session_state.admin_mode=="PREMIUM" else "PREMIUM"
        st.session_state.is_premium = (st.session_state.admin_mode=="PREMIUM")
        st.rerun()
    if st.sidebar.button("Buat Kod BIASA"):
        st.sidebar.success(f"Kod: {buat_kod_baru(14, 'BIASA')}")
    if st.sidebar.button("Buat Kod PREMIUM 👑"):
        st.sidebar.success(f"Kod: {buat_kod_baru(14, 'PREMIUM')}")
    if st.sidebar.button("Masuk Group Chat 💬"):
        st.session_state.mode_chat = "group"; st.rerun()
    if st.sidebar.button("Keluar Group Chat"):
        st.session_state.mode_chat = "biasa"; st.rerun()
if st.session_state.mode_chat == "group":
    st.subheader("GROUP CHAT - Adam + Acap + Hayden")
    topik_now = load_topik_group().get("topik","")
    topik_baru = st.text_input("Topik Group:", value=topik_now)
    if st.button("Set Topik"):
        save_topik_group(topik_baru); st.rerun()
    chats = load_chat_group()
    for c in chats:
        with st.chat_message(c.get("role","user")):
            st.write(f"**{c.get('nama','')}**: {c.get('msg','')}")
            if c.get("sumber"): st.caption(f"Sumber: {c.get('sumber')}")
    msg_g = st.chat_input("Tulis dalam group...")
    if msg_g:
        chats.append({"role":"user","nama":st.session_state.nama_pengguna,"msg":msg_g})
        save_chat_group(chats)
        jawapan, sumber = tanya_hayden(msg_g, "group")
        chats.append({"role":"assistant","nama":"Hayden","msg":jawapan,"sumber":sumber})
        save_chat_group(chats)
        st.rerun()
else:
    st.subheader(st.session_state.tajuk_chat)
    for c in st.session_state.chat_biasa:
        with st.chat_message(c.get("role","user")):
            st.write(c.get("msg",""))
            if c.get("role")=="assistant" and c.get("sumber"): st.caption(f"Sumber: {c.get('sumber')}")
    msg_b = st.chat_input("Tanya Hayden...")
    if msg_b:
        if not st.session_state.chat_biasa:
            st.session_state.tajuk_chat = buat_tajuk_auto(msg_b)
        st.session_state.chat_biasa.append({"role":"user","msg":msg_b})
        jawapan, sumber = tanya_hayden(msg_b, "biasa")
        st.session_state.chat_biasa.append({"role":"assistant","msg":jawapan,"sumber":sumber})
        tambah_recent(st.session_state.nama_pengguna, st.session_state.tajuk_chat, st.session_state.chat_biasa)
        st.rerun()
