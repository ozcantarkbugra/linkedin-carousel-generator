---
title: PostgreSQL Nedir?
subtitle: LinkedIn Carousel
topic: postgresql
---

## Slide 1: cover
**Başlık:** PostgreSQL — Sadece Bir Veritabanı Değil
**Alt başlık:** MVCC, WAL, JSONB ve production'da bilmen gerekenler
**İkon:** 🐘

## Slide 2: image
**Başlık:** PostgreSQL Mimarisi
**Görsel:** cover.png

## Slide 3: bilingual
**Başlık:** PostgreSQL Nedir?
**İkon:** 📦
**EN:** PostgreSQL = open-source, ACID-compliant, object-relational database. Not just SQL — it supports JSON, arrays, custom types, full-text search, and 1000+ extensions (PostGIS, pgvector, TimescaleDB).
**TR:** PostgreSQL, SQL standardına en sıkı uyan açık kaynaklı ilişkisel veritabanıdır. JSONB, dizi tipleri, tam metin arama ve eklentilerle MySQL'in yapamadıklarını yapar. Netflix, Instagram, Shopify production'da PostgreSQL kullanır.

## Slide 4: bilingual
**Başlık:** MVCC — Yazarlar Okuyucuları Bloklamaz
**İkon:** 🔄
**EN:** MVCC = Multi-Version Concurrency Control. Every UPDATE creates a new row version (tuple). Old versions stay visible to active transactions. Result: readers never block writers, writers never block readers.
**TR:** Her UPDATE satırı silmez — yeni bir tuple ekler. xmin/xmax alanları hangi transaction'ın hangi versiyonu göreceğini belirler. SELECT sorgular INSERT/UPDATE'i beklemez. Dead tuple'lar VACUUM ile temizlenir.

## Slide 5: image
**Başlık:** MVCC — xmin/xmax Tuple Versiyonları
**Görsel:** mvcc.png

## Slide 6: content
**Başlık:** WAL — Veri Asla Kaybolmaz
**İkon:** 📝
**İçerik:**
- WAL = Write-Ahead Log: değişiklik önce log'a, sonra diske yazılır
- Crash olursa WAL replay ile son checkpoint'ten kurtarma yapılır
- fsync: commit anında WAL diske flushed → durability garantisi
- Streaming Replication WAL üzerinden çalışır — replica gerçek zamanlı
- Point-in-Time Recovery (PITR): WAL archive + base backup ile herhangi bir ana dön
- wal_buffers varsayılan 16MB — yüksek yazma varsa artır: wal_buffers = 64MB

## Slide 7: image
**Başlık:** WAL — Write-Ahead Log Akışı
**Görsel:** wal.png

## Slide 8: content
**Başlık:** Index Tipleri — Doğru Index = 100x Hız
**İkon:** 🔍
**İçerik:**
- B-tree (varsayılan): =, <, >, BETWEEN, ORDER BY — genel amaç
- Hash: yalnızca = karşılaştırması — eşitlik sorgularında en hızlı
- GIN: JSONB, array, full-text search — çoklu değer içeren kolonlar
- GiST: geometrik veriler, range tipler, PostGIS — yakınlık sorguları
- BRIN: zaman serisi gibi fiziksel sıralı büyük tablolar — çok küçük boyut
- Partial index: WHERE koşullu — CREATE INDEX ON orders(id) WHERE status='pending'

## Slide 9: image
**Başlık:** PostgreSQL Index Tipleri
**Görsel:** indexes.png

## Slide 10: bilingual
**Başlık:** JSONB — SQL mi, NoSQL mi? İkisi birden.
**İkon:** 📄
**EN:** JSONB stores JSON in binary, supports GIN indexes, and allows full SQL joins alongside document queries. SELECT data->>'name' FROM users WHERE data @> '{"role":"admin"}'. This is what MongoDB does — inside PostgreSQL.
**TR:** JSONB veriyi binary olarak saklar, GIN index ile milyonlarca JSON dökümanında anında arama yapar. @> operatörü içerik filtreler, jsonb_set günceller, jsonb_agg toplar. MongoDB'yi tek başına PostgreSQL ile karşılamak mümkün.

## Slide 11: content
**Başlık:** Replication ve Yüksek Erişilebilirlik
**İkon:** 🔗
**İçerik:**
- Streaming Replication: WAL primary'dan replica'ya gerçek zamanlı akar
- Synchronous: commit, replica onaylayana kadar bekler — sıfır veri kaybı
- Asynchronous: commit anında döner, replica biraz geride — yüksek performans
- Logical Replication: belirli tablolar seçilerek replike edilir — farklı PG sürümleri arası
- Patroni + etcd/Consul: otomatik failover — primary çökünce replica devralır
- pgBouncer: her bağlantı ~5-10MB RAM → 500 bağlantı = 5GB RAM → havuz zorunlu

## Slide 12: image
**Başlık:** Replication Mimarisi
**Görsel:** replication.png

## Slide 13: content
**Başlık:** Production'da Bilmen Gerekenler
**İkon:** ⚠️
**İçerik:**
- shared_buffers = RAM'in %25'i (örn. 8GB RAM → 2GB) — disk I/O'yu yarıya indirir
- work_mem = 4MB (varsayılan) — çok düşük: sort/join disk kullanır; çok yüksek: bellek patlar
- EXPLAIN ANALYZE kullan — EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) ile tam analiz
- pg_stat_statements: tüm sorgu istatistikleri — en yavaş sorguyu bul ve öldür
- PgBouncer zorunlu: her bağlantı ~5-10MB RAM → 500 bağlantı = 5GB RAM
- NEVER: SELECT *, implicit cast'lar, index'siz foreign key — hepsi sequential scan

## Slide 14: content
**Başlık:** Yazılımcılar Neden PostgreSQL Kullanır?
**İkon:** 🤔
**İçerik:**
- MySQL'de JSONB yok; PostgreSQL'de hem SQL hem döküman — iki araç yerine bir araç
- MVCC sayesinde yoğun okuma/yazma altında lock yok — concurrent işlemler çakışmaz
- PostGIS eklentisi ile coğrafi sorgular: "500m yakınımdaki restoranlar" tek satır SQL
- pgvector ile AI embedding'leri doğrudan veritabanında sakla — ayrı vektör DB'ye gerek yok
- WAL tabanlı replikasyon ile sıfır veri kaybı ve gerçek zamanlı replica — ücretsiz
- Shopify, Instagram, GitLab, Notion production'da PostgreSQL — kanıtlanmış ölçeklenebilirlik

## Slide 15: closing
**Başlık:** PostgreSQL Bir Dil, Bir Ekosistem
**Mesaj:** MVCC ile eşzamanlılık, WAL ile dayanıklılık, JSONB ile esneklik, GIN ile hız. PostgreSQL doğru yapılandırıldığında MySQL'i, MongoDB'yi ve çoğu NoSQL'i tek başına karşılar.
**İkon:** 🐘

## Slide 16: thankyou
