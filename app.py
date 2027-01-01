from typing import Any

from flask import Flask, jsonify, request

import db


def _hata(mesaj: str, durum: int):
    return jsonify({"hata": mesaj}), durum


def _json_govdesi():
    if not request.is_json:
        return None, _hata("Gecerli bir JSON govdesi gerekli", 400)

    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        return None, _hata("Gecerli bir JSON govdesi gerekli", 400)

    return veri, None


def _metin_dogrula(veri: dict[str, Any], alan: str, zorunlu: bool) -> tuple[str | None, Any]:
    if alan not in veri:
        if zorunlu:
            return None, _hata(f"{alan} zorunlu bir alandir", 400)
        return None, None

    deger = veri[alan]
    if not isinstance(deger, str) or not deger.strip():
        return None, _hata(f"{alan} bos olamaz", 400)

    if alan == "ad" and len(deger) > 200:
        return None, _hata("ad 200 karakterden uzun olamaz", 400)

    return deger, None


def _seviye_dogrula(veri: dict[str, Any]) -> tuple[int | None, Any]:
    if "seviye" not in veri:
        return None, None

    seviye = veri["seviye"]
    if isinstance(seviye, bool) or not isinstance(seviye, int):
        return None, _hata("seviye bir tamsayi olmalidir", 400)
    if seviye < 0 or seviye > 9:
        return None, _hata("seviye 0 ile 9 arasinda olmalidir", 400)

    return seviye, None


def _satiri_json(satir) -> dict[str, Any]:
    return dict(satir)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE="dnd_buyuler.db")

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.init_db()

    @app.errorhandler(404)
    def not_found(_error):
        return _hata("Kaynak bulunamadi", 404)

    @app.errorhandler(500)
    def internal_error(_error):
        return _hata("Sunucu hatasi", 500)

    @app.get("/")
    def index():
        return jsonify(
            {
                "ad": "D&D Büyü Kataloğu API",
                "aciklama": "D&D buyulerini listelemek, aramak ve yonetmek icin REST API.",
                "endpointler": [
                    "GET /",
                    "GET /api/buyuler",
                    "GET /api/buyuler?q=<arama>",
                    "GET /api/buyuler/<id>",
                    "POST /api/buyuler",
                    "PUT /api/buyuler/<id>",
                    "DELETE /api/buyuler/<id>",
                ],
            }
        )

    @app.get("/api/buyuler")
    def buyu_listele():
        sorgu = request.args.get("q", "").strip()
        baglanti = db.get_db()

        if sorgu:
            satirlar = baglanti.execute(
                "SELECT * FROM buyu WHERE lower(ad) LIKE lower(?) ORDER BY id",
                (f"%{sorgu}%",),
            ).fetchall()
        else:
            satirlar = baglanti.execute("SELECT * FROM buyu ORDER BY id").fetchall()

        return jsonify([_satiri_json(satir) for satir in satirlar])

    @app.get("/api/buyuler/<int:buyu_id>")
    def buyu_getir(buyu_id):
        satir = db.get_db().execute(
            "SELECT * FROM buyu WHERE id = ?", (buyu_id,)
        ).fetchone()
        if satir is None:
            return _hata("Buyu bulunamadi", 404)
        return jsonify(_satiri_json(satir))

    @app.post("/api/buyuler")
    def buyu_olustur():
        veri, hata = _json_govdesi()
        if hata:
            return hata

        ad, hata = _metin_dogrula(veri, "ad", zorunlu=True)
        if hata:
            return hata
        okul, hata = _metin_dogrula(veri, "okul", zorunlu=True)
        if hata:
            return hata
        seviye, hata = _seviye_dogrula(veri)
        if hata:
            return hata

        baglanti = db.get_db()
        imlec = baglanti.execute(
            "INSERT INTO buyu (ad, okul, seviye) VALUES (?, ?, ?)",
            (ad, okul, seviye),
        )
        baglanti.commit()

        satir = baglanti.execute(
            "SELECT * FROM buyu WHERE id = ?", (imlec.lastrowid,)
        ).fetchone()
        return jsonify(_satiri_json(satir)), 201

    @app.put("/api/buyuler/<int:buyu_id>")
    def buyu_guncelle(buyu_id):
        veri, hata = _json_govdesi()
        if hata:
            return hata

        baglanti = db.get_db()
        mevcut = baglanti.execute(
            "SELECT * FROM buyu WHERE id = ?", (buyu_id,)
        ).fetchone()
        if mevcut is None:
            return _hata("Buyu bulunamadi", 404)

        alanlar = {}
        if "ad" in veri:
            ad, hata = _metin_dogrula(veri, "ad", zorunlu=False)
            if hata:
                return hata
            alanlar["ad"] = ad
        if "okul" in veri:
            okul, hata = _metin_dogrula(veri, "okul", zorunlu=False)
            if hata:
                return hata
            alanlar["okul"] = okul
        if "seviye" in veri:
            seviye, hata = _seviye_dogrula(veri)
            if hata:
                return hata
            alanlar["seviye"] = seviye

        if not alanlar:
            return _hata("Guncellenecek en az bir alan gerekli", 400)

        ifadeler = ", ".join(f"{alan} = ?" for alan in alanlar)
        degerler = list(alanlar.values())
        degerler.append(buyu_id)
        baglanti.execute(
            f"UPDATE buyu SET {ifadeler} WHERE id = ?", degerler
        )
        baglanti.commit()

        satir = baglanti.execute(
            "SELECT * FROM buyu WHERE id = ?", (buyu_id,)
        ).fetchone()
        return jsonify(_satiri_json(satir))

    @app.delete("/api/buyuler/<int:buyu_id>")
    def buyu_sil(buyu_id):
        baglanti = db.get_db()
        mevcut = baglanti.execute(
            "SELECT id FROM buyu WHERE id = ?", (buyu_id,)
        ).fetchone()
        if mevcut is None:
            return _hata("Buyu bulunamadi", 404)

        baglanti.execute("DELETE FROM buyu WHERE id = ?", (buyu_id,))
        baglanti.commit()
        return "", 204

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
