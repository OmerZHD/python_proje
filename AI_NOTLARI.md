# Yapay Zekâ Kullanım Kaydı (AI_NOTLARI.md)

- **Kullanılan Araç:** GitHub Copilot (VS Code)
- **Model/Yaklaşım:** Adım adım modüler geliştirme ve kod inceleme

## Prompt 1: Proje Planı ve D&D Endpoint Tasarımı
- **Tarih:** 2027-01-01
- **Araç:** GitHub Copilot
- **Amaç:** D&D temalı Büyü Kataloğu API'sinin dosya yapısını, veritabanı alanlarını ve HTTP endpoint'lerini planlamak.
- **Prompt (Tam Metin):**
  > BPR281 dersi final projesi olarak Python 3.11+ ve Flask kullanarak SQLite tabanlı, Dungeons & Dragons (D&D) temalı bir REST API geliştireceğim.
  > Kaynak olarak "buyu" (spell) kullanacağım. Alanlar:
  > - id (INTEGER, PK, AUTOINCREMENT)
  > - ad (TEXT, zorunlu, max 200 karakter)
  > - okul (TEXT, zorunlu; ör. Evocation, Illusion, Necromancy)
  > - seviye (INTEGER, isteğe bağlı; 0 ile 9 arasında olmalı, 0 = Cantrip)
  > - olusturma (TEXT, otomatik CURRENT_TIMESTAMP)
  > Hedef kullanıcı: Masaüstü rol yapma oyunu (D&D) oturumlarında büyüleri hızlıca yönetmek ve aramak isteyen Dungeon Master'lar ve oyuncular.
  >
  > Henüz kod yazma. Bana sadece:
  > 1. Şartnameye uygun klasör/dosya yapısını (app.py, db.py, schema.sql, tests/, requirements.txt, README.md, AI_NOTLARI.md, TEST_NOTLARI.md),
  > 2. GET /, GET /api/buyuler (ve ?q= ile büyü adında arama), GET /api/buyuler/<id>, POST /api/buyuler, PUT /api/buyuler/<id>, DELETE /api/buyuler/<id> endpoint'lerinin döneceği HTTP durum kodlarını ve JSON örneklerini özetle.
- **Yanıt Özeti:** Proje mimarisi ve REST endpoint'lerinin HTTP yöntemleri, durum kodları (200, 201, 204, 400, 404) ile örnek JSON çıktıları özetlendi.
- **Karar ve Gerekçe:** **Kabul edildi.** Şartnamedeki tüm teknik ve yapısal isterleri birebir karşıladığı için bu plan üzerinden ilerlemeye karar verildi.

## Prompt 2: Veritabanı Şeması ve Bağlantı Katmanı
- **Tarih:** 2027-01-01
- **Araç:** GitHub Copilot
- **Amaç:** `schema.sql` tablo tanımını ve test/gerçek veritabanını ayıran `db.py` katmanını oluşturmak.
- **Prompt (Tam Metin):**
  > D&D Büyü Kataloğu API projem için schema.sql ve db.py dosyalarını oluşturmanı istiyorum.
  > Kurallar:
  > - schema.sql içinde IF NOT EXISTS ile 'buyu' tablosu tanımlansın (id, ad, okul, seviye, olusturma).
  > - db.py içinde Python'un dahili sqlite3 modülü kullanılsın.
  > - Veritabanı dosya yolu Flask config'ten (DATABASE) okunabilsin; varsayılan olarak 'dnd_buyuler.db' olsun. (Böylece pytest çalışırken ayrı bir test veritabanı kullanabileceğim.)
  > - Bağlantılar her işlem/istek sonunda düzgünce kapatılsın (g nesnesi ve teardown_appcontext kullan).
  > - row_factory = sqlite3.Row ayarlı olsun ki sorgu sonuçlarını JSON'a (dict) çevirmek kolaylaşsın.
  > Kodu yazdıktan sonra her fonksiyonun ne yaptığını kısa ve anlaşılır biçimde açıkla.
- **Yanıt Özeti:** `CHECK` kısıtlamalı `schema.sql` dosyası ve `get_db`, `close_db`, `init_db`, `init_app` fonksiyonlarını içeren `db.py` oluşturuldu.
- **Karar ve Gerekçe:** **Kabul edildi.** `g` nesnesi ve `teardown_appcontext` ile bağlantı sızıntısı önlendi; `DATABASE` config ayarı sayesinde test veritabanı gerçek veriden ayrıldı.

## Prompt 3: Flask Uygulaması, CRUD Endpoint'leri ve Doğrulama
- **Tarih:** 2027-01-01
- **Araç:** GitHub Copilot
- **Amaç:** `create_app` factory desenini kullanarak tüm CRUD rotalarını, veri doğrulama kurallarını ve JSON hata yönetimini yazmak.
- **Prompt (Tam Metin):**
  > Şimdi db.py'yi kullanarak app.py dosyasını oluştur. Uygulama create_app(test_config=None) factory desenini kullansın ki testlerde farklı bir veritabanı yolu verebileyim.
  >
  > Gereksinimler:
  > 1. GET / -> API adını ("D&D Büyü Kataloğu API"), kısa açıklamasını ve tüm endpoint listesini JSON olarak (200) döndür.
  > 2. GET /api/buyuler -> Tüm büyüleri JSON dizi (array) olarak (200) döndür. Eğer ?q= parametresi doluysa 'ad' alanında büyük/küçük harf duyarsız arama yap; boşsa tüm kayıtları döndür.
  > 3. GET /api/buyuler/<int:buyu_id> -> Tek kayıt (200), yoksa {"hata": "..."} ile 404.
  > 4. POST /api/buyuler -> JSON gövdesi al, doğrula, ekle ve yeni kaydı (id ve olusturma dahil) 201 ile döndür.
  > 5. PUT /api/buyuler/<int:buyu_id> -> Mevcut kaydı bul (yoksa 404), gelen alanları doğrula, güncelle ve güncel kaydı 200 ile döndür.
  > 6. DELETE /api/buyuler/<int:buyu_id> -> Kayıt yoksa 404, varsa sil ve 204 (boş gövde) döndür.
  >
  > Doğrulama ve hata yönetimi:
  > - Bozuk/geçersiz JSON gelirse veya Content-Type JSON değilse 400 ve JSON hata mesajı döndür.
  > - ad boş/eksik veya 200 karakterden uzunsa 400; okul boş/eksikse 400; seviye verilmişse tamsayı değilse veya 0 ile 9 arasında değilse 400 döndür (bool değerlerini tamsayı olarak kabul etme).
  > - Tüm hatalar (400, 404, 500) HTML değil, {"hata": "açıklama"} formatında JSON dönsün.
  > Kodu yazdıktan sonra POST route fonksiyonunun adım adım isteği nasıl işlediğini anlat.
- **Yanıt Özeti:** `_json_govdesi`, `_metin_dogrula`, `_seviye_dogrula` yardımcı fonksiyonları ve tüm endpoint'leri içeren `app.py` üretildi.
- **Karar ve Gerekçe:** **Kabul edildi.** Doğrulama mantığının ayrı fonksiyonlara bölünmesi kod okunabilirliğini artırdı ve tüm hataların JSON formatında dönmesini garanti etti.

## Prompt 4: Otomatik Testler (pytest)
- **Tarih:** 2027-01-01
- **Araç:** GitHub Copilot
- **Amaç:** Şartnamedeki T1–T10 senaryolarını D&D örnek verileriyle kapsayan `tests/test_api.py` dosyasını oluşturmak.
- **Prompt (Tam Metin):**
  > Şartnamedeki T1-T10 test senaryolarının tamamını kapsayan tests/test_api.py dosyasını pytest ile yaz.
  > Önemli:
  > - Her test için pytest'in tmp_path fixture'ını kullanarak geçici ve gerçek veriden tamamen ayrı bir SQLite test veritabanı oluştur (create_app({'TESTING': True, 'DATABASE': str(tmp_path / 'test.db')})).
  > - Örnek D&D büyüleri kullan (ör. Fireball / Evocation / 3, Eldritch Blast / Evocation / 0, Shield / Abjuration / 1).
  > - Testler şu 10 senaryoyu doğrulasın:
  >   T1: Veri yokken GET /api/buyuler -> 200 ve boş liste []
  >   T2: Geçerli büyü ile POST -> 201, id ve alanlar doğru
  >   T3: 'ad' alanı eksik POST -> 400 ve JSON 'hata' anahtarı
  >   T4: GET /api/buyuler/9999 -> 404
  >   T5: PUT ile 'okul' veya 'seviye' güncelleme ve sonra GET ile doğrulama -> 200
  >   T6: DELETE sonrası aynı id'ye GET -> DELETE 204, GET 404
  >   T7: ?q= ile büyük/küçük harf karışık büyü adı araması (ör. ?q=fIrE) -> sadece eşleşenler
  >   T8: Veritabanı kalıcılığı (aynı DB dosyasıyla yeni bir create_app örneği açıp GET ile verinin durduğunu doğrula)
  >   T9: Bozuk JSON gövdesiyle POST -> 400
  >   T10: GET / -> 200, API adı ve endpoint listesi
- **Yanıt Özeti:** `tmp_path` fixture'ı ile izole çalışan ve T1–T10 arası tüm senaryoları test eden 10 pytest fonksiyonu yazıldı.
- **Karar ve Gerekçe:** **Kabul edildi.** Her testin kendi geçici veritabanında çalışması testlerin birbirini etkilemesini engelledi.

## Prompt 5: Dokümantasyon (README.md) ve Test Komutları
- **Tarih:** 2027-01-01
- **Araç:** GitHub Copilot
- **Amaç:** Kurulum, çalıştırma, test ve endpoint tablosunu içeren `README.md` dosyasını hazırlamak.
- **Prompt (Tam Metin):**
  > D&D Büyü Kataloğu API projemi tamamlamak üzereyim. Bana şunlarda yardımcı ol:
  > 1. Kök dizin için şartnameye uygun bir README.md içeriği yaz: proje amacı, kurulum (pip install -r requirements.txt), çalıştırma (python app.py), test (pytest -v), endpoint tablosu ve GitHub bağlantısı için yer tutucu.
  > 2. Windows PowerShell'de 201 (POST Fireball), 400 (hatalı/eksik alan) ve 404 (olmayan id) ekran görüntülerini alabilmem için kopyalayıp çalıştırabileceğim örnek Invoke-RestMethod veya curl.exe komutlarını ver.
- **Yanıt Özeti:** Şartnameye uygun `README.md` içeriği ve PowerShell test komutları üretildi.
- **Karar ve Gerekçe:** **Değiştirildi.** README içindeki GitHub bağlantısı yer tutucusu gerçek depo adresi (`https://github.com/OmerZHD/python_proje`) ile güncellendi.

## Kod Açıklamaları

### 1. Route Fonksiyonu: `buyu_olustur()` (`app.py`)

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

### 2. Doğrulama Koşulu: `_seviye_doğrula()` (`app.py`)


def _seviye_dogrula(veri: dict[str, Any]) -> tuple[int | None, Any]:
    if "seviye" not in veri:
        return None, None

    seviye = veri["seviye"]
    if isinstance(seviye, bool) or not isinstance(seviye, int):
        return None, _hata("seviye bir tamsayi olmalidir", 400)
    if seviye < 0 or seviye > 9:
        return None, _hata("seviye 0 ile 9 arasinda olmalidir", 400)

    return seviye, None