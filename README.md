# D&D Büyü Kataloğu API

Bu proje, Dungeon Master'lar ve oyuncuların D&D büyülerini hızlıca yönetmesi ve
araması için Python 3.11+ ve Flask kullanılarak geliştirilmiş SQLite tabanlı bir
REST API'dir.

## Kurulum

Python 3.11 veya üzeri kurulu olmalıdır. Proje dizininde aşağıdaki komutu
çalıştırın:

```powershell
pip install -r requirements.txt
```

## Çalıştırma

```powershell
python app.py
```

API varsayılan olarak `http://127.0.0.1:5000` adresinde çalışır.

## Testler

```powershell
pytest -v
```

Testler `tmp_path` ile oluşturulan geçici SQLite veritabanlarını kullanır; gerçek
veri tabanına dokunmaz.

## Endpointler

| Yöntem | Adres | Açıklama | Başarılı durum |
| --- | --- | --- | --- |
| `GET` | `/` | API bilgisi ve endpoint listesini döndürür | 200 |
| `GET` | `/api/buyuler` | Tüm büyüleri döndürür | 200 |
| `GET` | `/api/buyuler?q=fIrE` | Büyük/küçük harfe duyarsız büyü adı araması yapar | 200 |
| `GET` | `/api/buyuler/<id>` | Tek bir büyüyü döndürür | 200 |
| `POST` | `/api/buyuler` | Yeni büyü oluşturur | 201 |
| `PUT` | `/api/buyuler/<id>` | Mevcut büyüyü günceller | 200 |
| `DELETE` | `/api/buyuler/<id>` | Mevcut büyüyü siler | 204 |

Geçersiz/güncellenmeyen kayıtlar ve doğrulama hataları JSON içinde `hata`
anahtarıyla döner.

## GitHub

Proje deposu: [https://github.com/KULLANICI_ADI/python_proje](https://github.com/KULLANICI_ADI/python_proje)

Bu adresi GitHub kullanıcı adınız ve depo adınızla güncelleyin.
