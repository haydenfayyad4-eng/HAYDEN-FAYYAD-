# SISTEM UPGRADE SENDIRI SETIAP HARI
def upgrade_sendiri_harian():
    # Check dah upgrade hari ni ke belum
    fail_upgrade = "last_upgrade.json"
    hari_ni = str(date.today())
    if os.path.exists(fail_upgrade):
        try:
            with open(fail_upgrade, "r") as f:
                last = json.load(f).get("hari", "")
            if last == hari_ni:
                return # Dah upgrade hari ni, tak payah buat lagi
        except:
            pass
    # 1. Check model Gemini terbaru
    if ADA_API:
        for key in GEMINI_KEYS:
            senarai = pekerja_senarai(key)
            if senarai:
                # Cari model paling baru / paling laju
                for gm in senarai:
                    if "flash" in gm.lower():
                        ok, _, _ = test_satu_model(gm, key)
                        if ok:
                            save_model_ok(gm)
                            st.session_state.api_model = gm
                            break
                break
    # 2. Cuci otak - buang belajar yang dah lebih 1000, simpan yang baru je
    otak = load_belajar()
    if len(otak) > 800:
        otak = otak[-800:]
        save_belajar(otak)
    # 3. Simpan tarikh upgrade
    with open(fail_upgrade, "w") as f:
        json.dump({"hari": hari_ni, "masa": time.time(), "total_belajar": len(otak)}, f)

# Panggil setiap kali app buka
try:
    upgrade_sendiri_harian()
except:
    pass
