import pytest

from app import create_app


FIREBALL = {
    "ad": "Fireball",
    "okul": "Evocation",
    "seviye": 3,
}
ELDRITCH_BLAST = {
    "ad": "Eldritch Blast",
    "okul": "Evocation",
    "seviye": 0,
}
SHIELD = {
    "ad": "Shield",
    "okul": "Abjuration",
    "seviye": 1,
}


@pytest.fixture
def app(tmp_path):
    uygulama = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.db"),
        }
    )
    yield uygulama


@pytest.fixture
def client(app):
    return app.test_client()


def test_t1_bos_katalog(client):
    yanit = client.get("/api/buyuler")

    assert yanit.status_code == 200
    assert yanit.get_json() == []


def test_t2_gecerli_buyu_ile_post(client):
    yanit = client.post("/api/buyuler", json=FIREBALL)

    assert yanit.status_code == 201
    veri = yanit.get_json()
    assert isinstance(veri["id"], int)
    assert veri["ad"] == FIREBALL["ad"]
    assert veri["okul"] == FIREBALL["okul"]
    assert veri["seviye"] == FIREBALL["seviye"]
    assert veri["olusturma"]


def test_t3_ad_eksik_post(client):
    yanit = client.post(
        "/api/buyuler",
        json={"okul": "Evocation", "seviye": 3},
    )

    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_t4_varolmayan_buyu_get(client):
    yanit = client.get("/api/buyuler/9999")

    assert yanit.status_code == 404
    assert "hata" in yanit.get_json()


def test_t5_put_ile_okul_ve_seviye_guncelleme(client):
    olusturma = client.post("/api/buyuler", json=FIREBALL)
    buyu_id = olusturma.get_json()["id"]

    guncelleme = client.put(
        f"/api/buyuler/{buyu_id}",
        json={"okul": "Abjuration", "seviye": 4},
    )
    assert guncelleme.status_code == 200

    kontrol = client.get(f"/api/buyuler/{buyu_id}")
    assert kontrol.status_code == 200
    veri = kontrol.get_json()
    assert veri["okul"] == "Abjuration"
    assert veri["seviye"] == 4


def test_t6_delete_sonrasi_get_404(client):
    olusturma = client.post("/api/buyuler", json=SHIELD)
    buyu_id = olusturma.get_json()["id"]

    silme = client.delete(f"/api/buyuler/{buyu_id}")
    assert silme.status_code == 204
    assert silme.data == b""

    kontrol = client.get(f"/api/buyuler/{buyu_id}")
    assert kontrol.status_code == 404


def test_t7_buyu_adinda_buyuk_kucuk_harfsiz_arama(client):
    client.post("/api/buyuler", json=FIREBALL)
    client.post("/api/buyuler", json=ELDRITCH_BLAST)
    client.post("/api/buyuler", json=SHIELD)

    yanit = client.get("/api/buyuler?q=fIrE")

    assert yanit.status_code == 200
    veri = yanit.get_json()
    assert [buyu["ad"] for buyu in veri] == ["Fireball"]


def test_t8_veritabani_kaliciligi(tmp_path):
    database = str(tmp_path / "test.db")
    ilk_uygulama = create_app(
        {
            "TESTING": True,
            "DATABASE": database,
        }
    )
    with ilk_uygulama.test_client() as ilk_client:
        olusturma = ilk_client.post("/api/buyuler", json=ELDRITCH_BLAST)
        assert olusturma.status_code == 201

    yeni_uygulama = create_app(
        {
            "TESTING": True,
            "DATABASE": database,
        }
    )
    with yeni_uygulama.test_client() as yeni_client:
        yanit = yeni_client.get("/api/buyuler")

    assert yanit.status_code == 200
    assert len(yanit.get_json()) == 1
    assert yanit.get_json()[0]["ad"] == ELDRITCH_BLAST["ad"]


def test_t9_bozuk_json_ile_post(client):
    yanit = client.post(
        "/api/buyuler",
        data='{"ad": "Fireball"',
        content_type="application/json",
    )

    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_t10_kok_endpoint(client):
    yanit = client.get("/")

    assert yanit.status_code == 200
    veri = yanit.get_json()
    assert veri["ad"] == "D&D Büyü Kataloğu API"
    assert "endpointler" in veri
    assert isinstance(veri["endpointler"], list)
    assert "GET /api/buyuler" in veri["endpointler"]
