import json
import os

# --- 5000 PEKERJA HAYDEN-FAYYAD ---
JUMLAH_PEKERJA = 5000

# Nama-nama pekerja - kita buat 5000 orang
NAMA_PEKERJA = []
for i in range(1, 5001):
    NAMA_PEKERJA.append(f"Pekerja-{i}")

# Tugas pekerja ikut nombor
# 1-1000 = Cari Wikipedia
# 1001-2000 = Cari Berita
# 2001-3000 = Cari Kamus
# 3001-4000 = Cari Novel
# 4001-5000 = Jawab Agama / Islam
def tugas_pekerja(nombor):
    if 1 <= nombor <= 1000:
        return "Wikipedia"
    elif 1001 <= nombor <= 2000:
        return "Berita"
    elif 2001 <= nombor <= 3000:
        return "Kamus"
    elif 3001 <= nombor <= 4000:
        return "Novel"
    elif 4001 <= nombor <= 5000:
        return "Islam"
    else:
        return "Takde"

def info_pekerja():
    return f"Aku ada {JUMLAH_PEKERJA} pekerja. 1000 Wikipedia, 1000 Berita, 1000 Kamus, 1000 Novel, 1000 Islam."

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
    if "berapa pekerja" in n or "pekerja kau" in n or "pekerja" in n:
        return info_pekerja()
    if "apa khabar" in n or "sihat" in n:
        return "Aku sihat je! Kau pulak sihat ke?"
    data = load_belajar()
    if n in data:
        return data[n]
    for k, v in data.items():
        if k in n or n in k:
            return v
    return "TAK_TAHU"
