# LinkedIn Carousel Generator

> Markdown dosyasından LinkedIn carousel PDF'i üreten Python aracı.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)

Her konu için bir `.md` dosyası yazarsın, araç bunu 1080×1080 kare slaytlar halinde PPTX ve PDF'e çevirir. PDF'i LinkedIn'de **Döküman postu** olarak yüklediğinde interaktif bir carousel oluşur.

---

## Özellikler

- Markdown'dan otomatik PPTX + PDF üretimi
- 6 farklı slayt tipi: `cover`, `content`, `bilingual`, `image`, `closing`, `thankyou`
- EN + TR ikili kart layout (bilingual)
- Programatik diyagram üretimi (Pillow)
- Her sayfada otomatik sayfa numarası ve yazar watermark
- Konu bazlı klasör yapısı — birden fazla konu yan yana

---

## Kurulum

```bash
git clone https://github.com/ozcantarkbugra/linkedin-carousel-generator.git
cd linkedin-carousel-generator
pip install -r requirements.txt
```

> **Not:** PDF export için Windows'ta Microsoft PowerPoint kurulu olması gerekir. Yoksa araç yalnızca PPTX üretir.

---

## Kullanım

```bash
# Konu adıyla (otomatik path çözümlemesi)
python main.py --topic redis

# Manuel path
python main.py --input redis/content/redis.md --output redis/output/redis_carousel

# Sadece PPTX, PDF export yok
python main.py --topic redis --no-pdf
```

### Parametreler

| Parametre | Kısaltma | Açıklama |
|-----------|----------|----------|
| `--topic` | `-t` | Konu adı. `{topic}/content/{topic}.md` yolunu otomatik kullanır |
| `--input` | `-i` | Markdown dosyasının tam yolu. `--topic` yerine kullanılabilir |
| `--output` | `-o` | Çıktı dosyası yolu (uzantısız). Varsayılan: `{topic}/output/{topic}_carousel` |
| `--no-pdf` | — | PDF export adımını atlar, yalnızca PPTX üretir |

---

## Klasör Yapısı

```
linkedin-carousel-generator/
├── main.py
├── requirements.txt
├── README.md
├── carousel_generator/
│   ├── __init__.py
│   ├── content_parser.py       # Markdown → slide data
│   ├── generator.py            # Slide renderer (python-pptx)
│   ├── themes.py               # Renkler, fontlar, boyutlar
│   ├── diagram_generator.py    # Redis diyagramları (Pillow)
│   ├── postgresql_diagrams.py  # PostgreSQL diyagramları (Pillow)
│   └── mysql_diagrams.py       # MySQL diyagramları (Pillow)
├── redis/
│   ├── content/redis.md
│   ├── assets/                 # Otomatik üretilen PNG'ler
│   └── output/                 # redis_carousel.pptx / .pdf
├── postgresql/
│   ├── content/postgresql.md
│   ├── assets/
│   └── output/
└── mysql/
    ├── content/mysql.md
    ├── assets/
    └── output/
```

---

## Markdown İçerik Formatı

Her `.md` dosyası YAML front matter ile başlar, ardından slaytlar `## Slide N: tip` başlıklarıyla tanımlanır.

```markdown
---
title: Redis Nedir?
subtitle: LinkedIn Carousel
topic: redis
---

## Slide 1: cover
**Başlık:** Redis Nedir?
**Alt başlık:** Cache'den çok daha fazlası — bir backend developer'ın rehberi
**İkon:** 🚀

## Slide 2: bilingual
**Başlık:** Redis Nedir?
**İkon:** 📦
**EN:** Redis = Remote Dictionary Server. An open-source, in-memory data store...
**TR:** Redis, verileri RAM'de tutan açık kaynaklı bir veri deposudur...

## Slide 3: content
**Başlık:** Redis Nasıl Çalışır?
**İkon:** ⚡
**İçerik:**
- Normal DB akışı: Client → Backend → Disk → Yanıt (~10ms)
- Redis ile: Client → Backend → RAM → Yanıt (~100µs)
- Single-threaded event loop: kilit yok, deadlock imkansız

## Slide 4: image
**Başlık:** Cache-Aside Akışı
**Görsel:** cache_flow.png

## Slide 5: closing
**Başlık:** Redis Sadece Cache Değil
**Mesaj:** Cache, session, rate limiting, pub/sub... Redis doğru kullanıldığında onlarca sorunu tek araçla çözer.
**İkon:** 🏆

## Slide 6: thankyou
```

### Slayt Tipleri

| Tip | Açıklama | Alanlar |
|-----|----------|---------|
| `cover` | Kapak sayfası | `Başlık`, `Alt başlık`, `İkon` |
| `content` | Madde listesi | `Başlık`, `İkon`, `İçerik` (her satır bir madde) |
| `bilingual` | EN + TR iki kart | `Başlık`, `İkon`, `EN`, `TR` |
| `image` | Tam alan görsel | `Başlık`, `Görsel` (assets/ klasöründen PNG adı) |
| `closing` | Özet kapanış | `Başlık`, `Mesaj`, `İkon` |
| `thankyou` | Son sayfa, yazar bilgisi | Alan gerekmez, sabit layout |

---

## Mevcut Konular

| Konu | İçerik | Diyagramlar |
|------|--------|-------------|
| `redis` | Mimari, veri tipleri, rate limiting, replication | `cover`, `cache_flow`, `data_types`, `rate_limit`, `replication` |
| `postgresql` | MVCC, WAL, index tipleri, replication | `cover`, `mvcc`, `wal`, `indexes`, `replication` |
| `mysql` | InnoDB, index tasarımı, replication, optimizasyon | `cover`, `innodb`, `indexes`, `replication`, `optimization` |

---

## Yeni Konu Eklemek

1. Klasör yapısını oluştur:
   ```bash
   mkdir -p yeni_konu/content yeni_konu/assets yeni_konu/output
   ```

2. `yeni_konu/content/yeni_konu.md` dosyasını yaz (yukarıdaki formatı kullan).

3. Carousel'i üret:
   ```bash
   python main.py --topic yeni_konu
   ```

4. *(İsteğe bağlı)* Diyagram desteği için `carousel_generator/yeni_konu_diagrams.py` oluştur ve içine `generate_all(topic)` fonksiyonu tanımla. Araç onu otomatik algılar.

---

## Mimari

```
main.py
  └── parse_content_file()     → content_parser.py
  └── _generate_diagrams()     → {topic}_diagrams.py  (opsiyonel)
  └── create_carousel()        → generator.py
        └── _render_cover()
        └── _render_content()
        └── _render_bilingual()
        └── _render_image_full()
        └── _render_closing()
        └── _render_thankyou()
        └── _add_footer()
  └── export_to_pdf()          → PowerPoint COM (Windows)
```

---

## Gereksinimler

| Paket | Kullanım |
|-------|----------|
| `python-pptx >= 0.6.21` | PPTX slayt üretimi |
| `Pillow >= 10.0.0` | Diyagram PNG üretimi |
| Microsoft PowerPoint | PDF export (yalnızca Windows, opsiyonel) |

---

## Katkı

1. Fork'la
2. Feature branch aç: `git checkout -b feature/yeni-ozellik`
3. Değişikliklerini commit'le
4. Pull request aç

---

## Lisans

MIT License — dilediğin gibi kullanabilirsin.

---

*Tarık Buğra Özcan — [linkedin.com/in/ozcantarkbugra](https://linkedin.com/in/ozcantarkbugra)*

