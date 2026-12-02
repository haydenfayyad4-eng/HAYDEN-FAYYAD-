import streamlit as st
import json, os, time, re, random, string, urllib.request, difflib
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
    senarai = [bersih_teks(x.get("soalan","")) for x in otak]
    padan = difflib.get_close_matches(qb, senarai, n=1, cutoff=0.70)
    if not padan: return None
    for x in otak:
        if bersih_teks(x.get("soalan","")) == padan[0]:
            return x.get("jawapan","")
    return None
def simpan_ke_otak(q, j):
    if len(q.strip()) < 5 or len(j.strip()) < 10: return
    if "pening" in j.lower() and len(j) < 50: return
    otak = load_otak()
    for x in otak:
        if bersih_teks(x.get("soalan","")) == bersih_teks(q):
            if len(j) > len(x.get("jawapan","")):
                x["jawapan"] = j
                save_otak(otak)
            return
    otak.append({"soalan": q, "jawapan": j, "masa": time.time()})
    if len(otak) > 5000: otak = otak[-5000:]
    save_otak(otak)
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
        bersih = [x for x in otak if isinstance(x, dict) and len(x.get("soalan","")) >= 5 and len(x.get("jawapan","")) >= 10]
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
for k,v in [("profile_done",False),("nama_pengguna",""),("umur_pengguna",0),("is_premium",False),("is_admin",False),("chat_biasa",[]),("login_nama",""),("login_umur",0),("cookie_dibaca",False),("admin_mode","PREMIUM"),("mode_chat","biasa"),("chat_id",str(int(time.time()))),("tajuk_chat","Chat Baru")]:
    if k not in st.session_state: st.session_state[k]=v
if st.session_state.is_premium:
    st.markdown("""<style>[data-testid="stAppViewContainer"]{background: linear-gradient(135deg,#0000CC 0%, #3B00FF 40%, #7B00FF 75%, #B800FF 100%) !important;}[data-testid="stSidebar"]{background:#1400A0 !important;}[data-testid="stSidebar"] *{color:#FFD700 !important;} [data-testid="stChatMessage"]{background:rgba(0,0,0,0.35) !important; border-radius:15px !important; border:1px solid #FFD700 !important;} h1,h2,h3,p,span,div{color:#FFD700 !important;} [data-testid="stChatMessage"] p{color:#FFD700 !important;} div[data-testid="stButton"] > button, div[data-testid="stButton"] button, .stButton > button{ background-color:white !important; color:black !important; border:1px solid black !important; border-radius:10px !important; } div[data-testid="stButton"] > button p, div[data-testid="stButton"] > button span, .stButton > button p{ color:black !important; } [data-testid="stTextInput"] input, [data-testid="stSelectbox"] div, [data-testid="stNumberInput"] input{ background-color:white !important; color:black !important; }</style>""", unsafe_allow_html=True)
    st.title("Hayden AI - PREMIUM 👑" if st.session_state.mode_chat=="biasa" else "Hayden AI - GROUP CHAT 💬")
else:
    st.markdown("""<style>[data-testid="stAppViewContainer"]{background: linear-gradient(135deg,#001AFF,#005CFF,#00C6FF) !important;}[data-testid="stSidebar"]{background:#00C6FF !important;}[data-testid="stSidebar"] *{color:black !important;} [data-testid="stChatMessage"]{background:rgba(255,255,255,0.95) !important; border-radius:15px !important;} h1,h2,h3,p,span,div{color:black !important;} [data-testid="stChatMessage"] p{color:black !important;} div[data-testid="stButton"] > button, div[data-testid="stButton"] button, .stButton > button{ background-color:white !important; color:black !important; border:1px solid black !important; border-radius:10px !important; } div[data-testid="stButton"] > button p, div[data-testid="stButton"] > button span, .stButton > button p{ color:black !important; } [data-testid="stTextInput"] input, [data-testid="stSelectbox"] div, [data-testid="stNumberInput"] input{ background-color:white !important; color:black !important; }</style>""", unsafe_allow_html=True)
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
    st.write("**BIASA:** RM1 Seminggu | **PREMIUM 👑:** RM5 Seminggu")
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
                st.success(f"Selamat datang bos!"); time.sleep(0.5); st.rerun()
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
    base = f"Kau Hayden AI, AI Malaysia. Pengguna {st.session_state.nama_pengguna} umur {st.session_state.umur_pengguna}. "
    if mode=="group":
        tg = load_topik_group()
        base += f"Ini GROUP CHAT Adam + Acap + Hayden. Topik group: {tg.get('topik','')}. Jawab macam dalam group, mesra, panggil Adam bos, Acap assistant. "
    else:
        base += "Jawab Melayu rojak mesra, pendek. "
    base += "Jangan bagi API key / secrets. Kalau tanya siapa cipta kau, jawab: Aku dicipta oleh bos aku, Adam. Assistant dia Acap. Soalan: " + q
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
                if j: return j, "OTAK HAYDEN"
            keys = []
            if st.session_state.is_premium or mode=="group":
                if GEMINI_PREMIUM: keys.append(GEMINI_PREMIUM)
                if GEMINI_BIASA: keys.append(GEMINI_BIASA)
            else:
                if GEMINI_BIASA: keys.append(GEMINI_BIASA)
            for k in keys:
                j = tanya_gemini(q, k, mode)
                if j:
                    if mode=="biasa": simpan_ke_otak(q, j)
                    return j, "GEMINI - Dah simpan kat otak" if mode=="biasa" else "GEMINI"
            j = tanya_groq(q, mode)
            if j:
                if mode=="biasa": simpan_ke_otak(q, j)
                return j, "GROQ"
            j = tanya_cf(q, mode)
            if j: return j, "CLOUDFLARE"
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
st.sidebar.write(f"🧠 Otak: {len(load_otak())} soalan")
st.sidebar.write("🩹 Self-Heal: ON")
if IS_ADMIN:
    st.sidebar.write("---")
    st.sidebar.subheader("💬 GROUP CHAT - ADMIN JE")
    st.sidebar.write("Adam + Acap + Hayden")
    if st.session_state.mode_chat=="biasa":
        if st.sidebar.button("💬 Masuk Group Chat"):
            st.session_state.mode_chat="group"; st.rerun()
    else:
        if st.sidebar.button("💬 Keluar Group Chat - Balik Borak Biasa"):
            st.session_state.mode_chat="biasa"; st.rerun()
    st.sidebar.write(f"Kau sekarang kat: {'GROUP CHAT 💬' if st.session_state.mode_chat=='group' else 'BORAK BIASA'}")
    st.sidebar.write("---")
    st.sidebar.subheader("🔒 ADMIN - TUKAR MODE")
    if st.sidebar.button("🔄 Tukar ke PREMIUM 👑" if not st.session_state.is_premium else "🔄 Tukar ke BIASA"):
        st.session_state.is_premium = not st.session_state.is_premium
        simpan_cookie(st.session_state.nama_pengguna, st.session_state.umur_pengguna, 365, "PREMIUM" if st.session_state.is_premium else "BIASA")
        st.rerun()
    st.sidebar.write(f"Mode sekarang: {'PREMIUM 👑' if st.session_state.is_premium else 'BIASA'}")
    if st.sidebar.button("🩹 Betulkan Hayden Sekarang"):
        hayden_self_heal(); st.sidebar.success("Dah check!"); st.rerun()
if st.sidebar.button("Tukar Nama / Keluar"):
    padam_cookie(); st.session_state.profile_done=False; st.session_state.cookie_dibaca=True; st.session_state.login_nama=""; st.session_state.login_umur=0; st.session_state.mode_chat="biasa"; st.rerun()
if IS_ADMIN:
    st.sidebar.write("---"); st.sidebar.subheader("🔒 ADMIN - BUAT KOD")
    jenis_kod = st.sidebar.radio("Jenis:", ["BIASA","PREMIUM"])
    hari_p = st.sidebar.selectbox("Pakej:", [7,14,21,30])
    if st.sidebar.button("Buat Kod Baru"):
        kod_baru = buat_kod_baru(hari_p, jenis_kod)
        st.sidebar.success(f"Kod Baru: {kod_baru}")
    st.sidebar.write("SENARAI KOD (20 terakhir):")
    for k,v in list(load_kod().items())[-20:]:
        st.sidebar.write(f"{k} | {v.get('jenis')} | {v.get('status')} | {v.get('used_by','-')}")
if st.session_state.mode_chat=="group" and IS_ADMIN:
    st.subheader("💬 Group Chat - Adam + Acap + Hayden")
    tg = load_topik_group()
    if tg.get("topik"): st.write(f"Topik: {tg.get('topik')}")
    chat_g = load_chat_group()
    for m in chat_g[-50:]:
        if m.get("nama")=="Hayden":
            with st.chat_message("assistant"): st.write(f"**Hayden:** {m.get('text','')}")
        else:
            with st.chat_message("user"): st.write(f"**{m.get('nama','')}:** {m.get('text','')}")
    if st.button("🗑️ Padam Group Chat"):
        save_chat_group([]); save_topik_group(""); st.rerun()
    tanya_g = st.chat_input("Tulis kat group... Adam / Acap")
    if tanya_g:
        chat_g = load_chat_group()
        chat_g.append({"nama": st.session_state.nama_pengguna.capitalize(), "text": tanya_g})
        save_chat_group(chat_g)
        with st.spinner("Hayden tengah fikir..."):
            jaw, sumber = tanya_hayden(tanya_g, "group")
        chat_g = load_chat_group()
        chat_g.append({"nama": "Hayden", "text": jaw})
        save_chat_group(chat_g)
        if len(tanya_g.split())>3: save_topik_group(tanya_g)
        st.rerun()
else:
    if st.session_state.chat_biasa:
        st.write(f"### {st.session_state.tajuk_chat}")
    for m in st.session_state.chat_biasa:
        with st.chat_message(m["role"]): st.write(m["text"])
    tanya = st.chat_input("Tanya Hayden AI...")
    if tanya:
        if len(st.session_state.chat_biasa)==0:
            st.session_state.tajuk_chat = buat_tajuk_auto(tanya)
        st.session_state.chat_biasa.append({"role":"user","text":tanya})
        with st.chat_message("user"): st.write(tanya)
        with st.chat_message("assistant"):
            with st.spinner("Hayden tengah fikir..."):
                jaw, sumber = tanya_hayden(tanya, "biasa")
                st.write(jaw); st.caption(f"Jawab dari: {sumber} | Otak: {len(load_otak())} soalan")
                st.session_state.chat_biasa.append({"role":"assistant","text":jaw})
        tambah_recent(st.session_state.nama_pengguna, st.session_state.tajuk_chat, st.session_state.chat_biasa)
        st.rerun()
