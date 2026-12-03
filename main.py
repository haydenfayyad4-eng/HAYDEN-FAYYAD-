# ================= HAYDEN AI - main.py =================
# Copy semua ni, paste ganti main.py kau yang lama
# Run: python main.py
# Buka: http://localhost:5000

from flask import Flask, request, jsonify, render_template_string
import requests, json, os, random, string
from datetime import datetime, timedelta

app = Flask(__name__)

# ============ 1. SETTING API KAU - ISI KAT SINI ============
KEYS = {
    "cloudflare_account_id": "ISI_ACCOUNT_ID",
    "cloudflare_token": "ISI_TOKEN_CLOUDFLARE",
    "groq_keys": ["GROQ_KEY_1", "GROQ_KEY_2"],  # 2 akaun lain-lain
    "gemini_keys": ["GEMINI_KEY_1", "GEMINI_KEY_2"]  # 2 akaun lain-lain
}
OWNER_ID = ""  # Nanti isi ID kau, lepas run dia akan print kat terminal
# ===========================================================

DB_FILE = "hayden_db.json"

# ============ 2. HARGA - CONFIRM KAU PUNYA ============
HARGA = {
    "BIASA-7":   {"label": "BIASA Seminggu",  "price": 2,  "days": 7,  "plan": "biasa"},
    "BIASA-14":  {"label": "BIASA 2 Minggu",  "price": 4,  "days": 14, "plan": "biasa"},
    "BIASA-21":  {"label": "BIASA 3 Minggu",  "price": 5,  "days": 21, "plan": "biasa"},
    "BIASA-30":  {"label": "BIASA Sebulan",   "price": 8,  "days": 30, "plan": "biasa"},
    "PREMIUM-7": {"label": "PREMIUM Seminggu", "price": 5,  "days": 7,  "plan": "premium"},
    "PREMIUM-14":{"label": "PREMIUM 2 Minggu", "price": 7,  "days": 14, "plan": "premium"},
    "PREMIUM-21":{"label": "PREMIUM 3 Minggu", "price": 9,  "days": 21, "plan": "premium"},
    "PREMIUM-30":{"label": "PREMIUM Sebulan",  "price": 12, "days": 30, "plan": "premium"},
}

# KOD PEMBAYARAN - Kau buat, bagi kat orang lepas dia bayar
# Kod sekali guna je, lepas guna terus hangus
KOD_MAP = {
    "HAYDEN-B7-TEST1": "BIASA-7",
    "HAYDEN-B14-TEST1": "BIASA-14",
    "HAYDEN-B21-TEST1": "BIASA-21",
    "HAYDEN-B30-TEST1": "BIASA-30",
    "HAYDEN-P7-TEST1": "PREMIUM-7",
    "HAYDEN-P14-TEST1": "PREMIUM-14",
    "HAYDEN-P21-TEST1": "PREMIUM-21",
    "HAYDEN-P30-TEST1": "PREMIUM-30",
}

# ============ 3. KUOTA - PREMIUM 10000, BIASA 2200 ============
LIMIT_FREE = 50          # Free - 50 sehari
LIMIT_BIASA_BAYAR = 100  # Biasa bayar - 100 sehari
LIMIT_PREMIUM_TOTAL = 10000
LIMIT_BIASA_TOTAL = 2200 # Groq 2000 + Gemini 200

def load_db():
    if not os.path.exists(DB_FILE):
        return {"users": {}, "chats": {}, "quota": {}, "kod_used": []}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

def today_str():
    return datetime.now().strftime("%Y-%m-%d")

def get_quota(db):
    t = today_str()
    if db["quota"].get("date") != t:
        db["quota"] = {"date": t, "premium_used": 0, "biasa_used": 0, "groq_used": 0, "gemini_used": 0}
        save_db(db)
    return db["quota"]

def check_expired(user):
    # Kalau pakej dah habis tarikh, auto tendang ke FREE
    if user.get("expiry") and user.get("plan") != "free":
        if datetime.now() > datetime.fromisoformat(user["expiry"]):
            user["plan"] = "free"
            user["pakej"] = "FREE"
            user["expiry"] = None
            user["premium"] = False
            return True
    return False

def get_user_limit(user):
    if user.get("plan") == "biasa":
        return LIMIT_BIASA_BAYAR
    if user.get("plan") == "premium":
        return 999999  # Premium unlimited
    return LIMIT_FREE

# ============ 4. PANGGIL AI IKUT MODE ============
def call_ai(messages, mode, db, quota):
    try:
        if mode == "premium":
            # CLOUDFLARE - 10000
            url = f"https://api.cloudflare.com/client/v4/accounts/{KEYS['cloudflare_account_id']}/ai/run/@cf/meta/llama-3.1-8b-instruct"
            r = requests.post(url, headers={"Authorization": f"Bearer {KEYS['cloudflare_token']}", "Content-Type": "application/json"},
                              json={"messages": [{"role": "assistant" if m["role"]=="ai" else m["role"], "content": m["text"]} for m in messages]}, timeout=30)
            j = r.json()
            return j.get("result", {}).get("response", "Cloudflare error, cuba lagi.")
        else:
            # BIASA - Groq dulu, habis baru Gemini
            if quota["groq_used"] < 2000:
                quota["groq_used"] += 1
                key = KEYS["groq_keys"][quota["groq_used"] % 2]
                r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                                  headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                                  json={"model": "openai/gpt-oss-120b", "messages": [{"role": "assistant" if m["role"]=="ai" else m["role"], "content": m["text"]} for m in messages]}, timeout=30)
                j = r.json()
                if "choices" in j:
                    return j["choices"][0]["message"]["content"]
            if quota["gemini_used"] < 200:
                quota["gemini_used"] += 1
                key = KEYS["gemini_keys"][quota["gemini_used"] % 2]
                last = messages[-1]["text"]
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}",
                                  json={"contents": [{"parts": [{"text": last}]}]}, timeout=30)
                j = r.json()
                return j["candidates"][0]["content"]["parts"][0]["text"]
            return "Kuota Biasa habis."
    except Exception as e:
        return f"Error: {e}"

# ============ 5. ROUTES - OPENING, CHAT, RECENTS, TUKAR MODE ============

@app.route("/")
def home():
    # Frontend ringkas, semua logic kat backend main.py ni
    return render_template_string(HTML)

@app.route("/api/register", methods=["POST"])
def register():
    db = load_db()
    data = request.json
    nama = data.get("nama", "").strip()
    umur = data.get("umur", "").strip()
    pakej = data.get("pakej", "FREE")
    kod = data.get("kod", "").strip().upper()

    if not nama or not umur:
        return jsonify({"ok": False, "msg": "Isi Nama & Umur dulu."})

    # Buat ID auto - sistem yang bagi, xyah suruh login
    user_id = "user_" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    user = {"nama": nama, "umur": umur, "plan": "free", "pakej": "FREE", "expiry": None, "premium": False, "biasa_used": 0, "date": today_str()}

    if pakej != "FREE":
        if not kod:
            return jsonify({"ok": False, "msg": "Kau pilih pakej berbayar tapi Kod kosong. Bayar dulu atau pilih FREE."})
        if kod in db["kod_used"]:
            return jsonify({"ok": False, "msg": "Kod ni dah guna."})
        if kod not in KOD_MAP:
            return jsonify({"ok": False, "msg": "Kod salah."})
        if KOD_MAP[kod] != pakej:
            return jsonify({"ok": False, "msg": f"Kod ni untuk {HARGA[KOD_MAP[kod]]['label']}, bukan {HARGA[pakej]['label']}."})
        info = HARGA[pakej]
        expiry = datetime.now() + timedelta(days=info["days"])
        user["plan"] = info["plan"]
        user["pakej"] = info["label"]
        user["expiry"] = expiry.isoformat()
        user["premium"] = (info["plan"] == "premium")
        db["kod_used"].append(kod)
        db["users"][user_id] = user
        save_db(db)
        return jsonify({"ok": True, "user_id": user_id, "user": user, "msg": f"Ngam {nama}! {info['label']} ON sampai {expiry.strftime('%d/%m/%Y')}"})

    db["users"][user_id] = user
    save_db(db)
    return jsonify({"ok": True, "user_id": user_id, "user": user})

@app.route("/api/tukar_mode", methods=["POST"])
def tukar_mode():
    db = load_db()
    data = request.json
    user_id = data.get("user_id")
    mode_baru = data.get("mode")  # biasa / premium
    kod = data.get("kod", "").strip().upper()
    user = db["users"].get(user_id)
    if not user:
        return jsonify({"ok": False, "msg": "User tak jumpa. Register dulu."})

    check_expired(user)
    is_owner = (user_id == OWNER_ID)

    # ADMIN - FREE DUA-DUA ARAH
    if is_owner:
        return jsonify({"ok": True, "mode": mode_baru, "msg": "Owner tukar free."})

    # USER: Premium -> Biasa = FREE
    if mode_baru == "biasa":
        return jsonify({"ok": True, "mode": "biasa", "msg": "Turun ke Biasa FREE."})

    # USER: Biasa -> Premium
    if mode_baru == "premium":
        # Kalau dah beli Premium dan belum expired, FREE je
        if user.get("plan") == "premium" and user.get("expiry") and datetime.now() < datetime.fromisoformat(user["expiry"]):
            return jsonify({"ok": True, "mode": "premium", "msg": "Premium kau masih aktif."})
        # Kalau tak, kena beli - kena bagi kod ikut pakej
        pakej = data.get("pakej")  # PREMIUM-7 / 14 / 21 / 30
        if not pakej or pakej not in HARGA or HARGA[pakej]["plan"] != "premium":
            return jsonify({"ok": False, "msg": "Pilih pakej Premium dulu: P7 RM5, P14 RM7, P21 RM9, P30 RM12"})
        if not kod:
            return jsonify({"ok": False, "msg": f"Kau pilih {HARGA[pakej]['label']} RM{HARGA[pakej]['price']}. Bayar dulu, masukkan Kod."})
        if kod in db["kod_used"]:
            return jsonify({"ok": False, "msg": "Kod dah guna."})
        if kod not in KOD_MAP or KOD_MAP[kod] != pakej:
            return jsonify({"ok": False, "msg": "Kod salah untuk pakej ni."})
        info = HARGA[pakej]
        expiry = datetime.now() + timedelta(days=info["days"])
        user["plan"] = "premium"
        user["pakej"] = info["label"]
        user["expiry"] = expiry.isoformat()
        user["premium"] = True
        db["kod_used"].append(kod)
        save_db(db)
        return jsonify({"ok": True, "mode": "premium", "user": user, "msg": f"Premium ON sampai {expiry.strftime('%d/%m/%Y')}"})

@app.route("/api/chat", methods=["POST"])
def chat():
    db = load_db()
    data = request.json
    user_id = data.get("user_id")
    text = data.get("text", "").strip()
    chat_id = data.get("chat_id")
    mode = data.get("mode", "biasa")
    user = db["users"].get(user_id)
    if not user:
        return jsonify({"ok": False, "msg": "Register dulu."})
    if not text:
        return jsonify({"ok": False, "msg": "Taip apa-apa dulu."})

    check_expired(user)
    is_owner = (user_id == OWNER_ID)
    quota = get_quota(db)

    # Reset kuota harian user
    if user.get("date") != today_str():
        user["biasa_used"] = 0
        user["date"] = today_str()

    # LIMIT SORANG - SISTEM YANG BAGI
    if not is_owner:
        if mode == "biasa":
            limit = get_user_limit(user) if user.get("plan") == "biasa" else LIMIT_FREE
            # Kalau user plan premium tapi dia tengah pakai mode biasa, still kira biasa
            if user.get("plan") == "premium":
                limit = LIMIT_BIASA_BAYAR
            if user.get("biasa_used", 0) >= limit:
                save_db(db)
                return jsonify({"ok": False, "msg": f"Kuota Biasa kau {limit} dah habis hari ni. Esok dapat baru, atau beli pakej."})
            if quota["biasa_used"] >= LIMIT_BIASA_TOTAL:
                return jsonify({"ok": False, "msg": "Kuota Biasa total dah habis."})
        if mode == "premium" and user.get("plan") != "premium":
            return jsonify({"ok": False, "msg": "Kau belum beli Premium."})
        if mode == "premium" and quota["premium_used"] >= LIMIT_PREMIUM_TOTAL:
            return jsonify({"ok": False, "msg": "Kuota Premium habis."})

    # RECENTS - Topik baru baru buat, topik sama sambung je, tajuk je
    if not chat_id:
        chat_id = f"c{int(datetime.now().timestamp()*1000)}"
        db["chats"][chat_id] = {"id": chat_id, "user_id": user_id, "title": text[:35], "messages": []}
    chat_obj = db["chats"].get(chat_id)
    if not chat_obj:
        return jsonify({"ok": False, "msg": "Chat tak jumpa."})
    chat_obj["messages"].append({"role": "user", "text": text})

    # Tolak kuota
    if mode == "premium":
        quota["premium_used"] += 1
    else:
        quota["biasa_used"] += 1
        user["biasa_used"] = user.get("biasa_used", 0) + 1

    reply = call_ai(chat_obj["messages"], mode, db, quota)
    chat_obj["messages"].append({"role": "ai", "text": reply})
    save_db(db)
    return jsonify({"ok": True, "reply": reply, "chat_id": chat_id, "title": chat_obj["title"]})

@app.route("/api/recents/<user_id>")
def recents(user_id):
    db = load_db()
    out = []
    for c in db["chats"].values():
        if c["user_id"] == user_id:
            out.append({"id": c["id"], "title": c["title"]})
    out.reverse()  # Paling baru kat atas
    return jsonify(out)

@app.route("/api/chat/<chat_id>")
def get_chat(chat_id):
    db = load_db()
    c = db["chats"].get(chat_id)
    if not c:
        return jsonify({"ok": False})
    return jsonify(c)

@app.route("/api/me/<user_id>")
def me(user_id):
    db = load_db()
    user = db["users"].get(user_id)
    if not user:
        return jsonify({"ok": False})
    check_expired(user)
    save_db(db)
    quota = get_quota(db)
    limit = get_user_limit(user) if user.get("plan") != "premium" else 999999
    return jsonify({"user": user, "my_left": max(0, limit - user.get("biasa_used", 0)) if user.get("plan") != "premium" else "UNLIMITED",
                    "total_premium_left": LIMIT_PREMIUM_TOTAL - quota["premium_used"],
                    "total_biasa_left": LIMIT_BIASA_TOTAL - quota["biasa_used"]})

# ============ HTML SIMPLE UNTUK TEST ============
HTML = """
<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Hayden AI</title>
<style>body{background:#0f0f0f;color:#fff;font-family:Arial;padding:16px}input,select{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:0;background:#2a2a2a;color:#fff}button{padding:12px;border:0;border-radius:10px;font-weight:bold;cursor:pointer;background:#fff;color:#000;width:100%;margin-top:6px}.msg{padding:10px;border-radius:10px;margin:6px 0;white-space:pre-wrap}.user{background:#fff;color:#000}.ai{background:#222}#chat{max-height:400px;overflow-y:auto}</style></head>
<body><h2>✨ Hayden AI - main.py</h2>
<div id="register"><input id="nama" placeholder="Nama"><input id="umur" placeholder="Umur" type="number">
<select id="pakej"><option value="FREE">FREE - 50 sehari</option><option value="BIASA-7">BIASA Seminggu RM2</option><option value="BIASA-14">BIASA 2 Minggu RM4</option><option value="BIASA-21">BIASA 3 Minggu RM5</option><option value="BIASA-30">BIASA Sebulan RM8</option><option value="PREMIUM-7">PREMIUM Seminggu RM5</option><option value="PREMIUM-14">PREMIUM 2 Minggu RM7</option><option value="PREMIUM-21">PREMIUM 3 Minggu RM9</option><option value="PREMIUM-30">PREMIUM Sebulan RM12</option></select>
<input id="kod" placeholder="Kod Pembayaran (kalau beli)"><button onclick="register()">Masuk</button></div>
<div id="main" style="display:none"><div id="info"></div><button onclick="tukar('biasa')">BIASA</button><button onclick="tukar('premium')">PREMIUM</button><div id="chat"></div><div id="recents"></div><input id="txt" placeholder="Tanya Hayden..."><button onclick="send()">Hantar</button></div>
<script>
let uid=null, mode='biasa', cid=null;
async function register(){ let r=await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({nama:document.getElementById('nama').value,umur:document.getElementById('umur').value,pakej:document.getElementById('pakej').value,kod:document.getElementById('kod').value})}); let j=await r.json(); if(!j.ok){alert(j.msg);return;} uid=j.user_id; localStorage.setItem('hayden_uid',uid); document.getElementById('register').style.display='none'; document.getElementById('main').style.display='block'; loadMe(); loadRecents(); }
async function loadMe(){ let r=await fetch('/api/me/'+uid); let j=await r.json(); document.getElementById('info').innerHTML=`👤 ${j.user.nama} • ${j.user.pakej} • Baki kau: ${j.my_left} • Premium total: ${j.total_premium_left} • Biasa total: ${j.total_biasa_left}`; }
async function loadRecents(){ let r=await fetch('/api/recents/'+uid); let j=await r.json(); document.getElementById('recents').innerHTML='<b>Recents</b><br>'+j.map(c=>`<button onclick="openChat('${c.id}')">${c.title}</button>`).join(''); }
async function openChat(id){ cid=id; let r=await fetch('/api/chat/'+id); let j=await r.json(); document.getElementById('chat').innerHTML=j.messages.map(m=>`<div class="msg ${m.role==='user'?'user':'ai'}">${m.text}</div>`).join(''); }
async function send(){ let t=document.getElementById('txt').value; if(!t)return; document.getElementById('txt').value=''; let r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user_id:uid,text:t,chat_id:cid,mode})}); let j=await r.json(); if(!j.ok){alert(j.msg);return;} cid=j.chat_id; openChat(cid); loadMe(); loadRecents(); }
async function tukar(m){ if(m==='premium'){ let p=prompt('Pilih pakej Premium: PREMIUM-7 RM5, PREMIUM-14 RM7, PREMIUM-21 RM9, PREMIUM-30 RM12\\nTaip contoh: PREMIUM-7'); let k=prompt('Masukkan Kod:'); let r=await fetch('/api/tukar_mode',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user_id:uid,mode:m,pakej:p,kod:k})}); let j=await r.json(); alert(j.msg); if(j.ok)mode='premium'; loadMe(); return; } let r=await fetch('/api/tukar_mode',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user_id:uid,mode:m})}); let j=await r.json(); alert(j.msg); if(j.ok)mode=m; loadMe(); }
if(localStorage.getItem('hayden_uid')){ uid=localStorage.getItem('hayden_uid'); document.getElementById('register').style.display='none'; document.getElementById('main').style.display='block'; loadMe(); loadRecents(); }
</script></body></html>
"""

if __name__ == "__main__":
    print("=== HAYDEN AI RUN ===")
    print("Buka: http://localhost:5000")
    print("OWNER_ID kau kosong lagi. Register dulu, lepas tu tengok hayden_db.json untuk copy ID kau masuk OWNER_ID.")
    app.run(host="0.0.0.0", port=5000, debug=True)
