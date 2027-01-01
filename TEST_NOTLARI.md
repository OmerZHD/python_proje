### 2. Eksik Dosya: `TEST_NOTLARI.md`
```markdown
# Test Notları (TEST_NOTLARI.md)

Tüm testler `tests/test_api.py` dosyasında `pytest -v` ile çalıştırılmış olup, `tmp_path` fixture'ı sayesinde gerçek veritabanından (`dnd_buyuler.db`) tamamen ayrı geçici bir SQLite veritabanı üzerinde doğrulanmıştır.

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Durum |
| --- | --- | --- | --- | --- |
| T1 | Veri yokken `GET /api/buyuler` | 200 ve boş dizi `[]` | 200 ve `[]` döndü | GEÇTİ |
| T2 | Geçerli büyü (`Fireball`, `Evocation`, `3`) ile `POST /api/buyuler` | 201; yanıtta `id`, alanlar ve `olusturma` | 201; `id`, alanlar ve `olusturma` doğru döndü | GEÇTİ |
| T3 | `POST`'ta `ad` alanını çıkarın | 400 ve JSON `hata` mesajı | 400 ve `{"hata": "ad zorunlu bir alandir"}` döndü | GEÇTİ |
| T4 | `GET /api/buyuler/9999` | 404 | 404 ve `{"hata": "Buyu bulunamadi"}` döndü | GEÇTİ |
| T5 | `PUT` ile `okul` ve `seviye` alanını değiştirip `GET` yapın | 200; değişiklik `GET` yanıtında görünür | 200; `Abjuration` ve `4` olarak güncellendiği görüldü | GEÇTİ |
| T6 | `DELETE` yapın, ardından aynı `id` ile `GET` gönderin | `DELETE` 204; sonraki `GET` 404 | `DELETE` 204 (boş gövde), `GET` 404 döndü | GEÇTİ |
| T7 | `?q=fIrE` ile büyük/küçük harf karışık arama | Yalnızca eşleşen kayıtlar döner | 200 ve sadece `Fireball` döndü | GEÇTİ |
| T8 | Aynı DB dosyasıyla yeni `create_app` örneği açıp `GET` yapın | Önceki kayıtlar korunur | 200 ve `Eldritch Blast` korundu | GEÇTİ |
| T9 | Bozuk JSON gövdesiyle (`{"ad": "Fireball"`) `POST` | 400 | 400 ve JSON `hata` mesajı döndü | GEÇTİ |
| T10 | `GET /` | 200; API adı ve endpoint listesi | 200; `"D&D Büyü Kataloğu API"` ve liste döndü | GEÇTİ |