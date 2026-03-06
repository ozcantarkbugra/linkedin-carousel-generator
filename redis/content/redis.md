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
**Başlık:** Redis Nedir? (Temel Tanım)
**İkon:** 📦
**EN:** Redis = Remote Dictionary Server. An open-source, in-memory data store. All data lives in RAM — not on disk. That's why it's blazing fast. Not just a cache — it's a database, queue, and lock mechanism.
**TR:** Redis, verileri RAM'de tutan açık kaynaklı bir veri deposudur. Disk kullanmaz. Bu yüzden MySQL/PostgreSQL'e kıyasla 100–1000x daha hızlı yanıt verir. "Sadece cache" değil; veritabanı, kuyruk ve kilit mekanizması olarak da kullanılır.

## Slide 3: content
**Başlık:** Redis Nasıl Çalışır?
**İkon:** ⚡
**İçerik:**
- Normal DB akışı: Client → Backend → Disk → Yanıt (~10ms)
- Redis ile: Client → Backend → RAM → Yanıt (~100µs)
- Disk erişimi: ~10 ms  |  RAM erişimi: ~100 ns  |  Fark: 100.000x
- Single-threaded event loop: kilit yok, deadlock imkansız
- Tüm işlemler atomik — race condition riski sıfır

## Slide 4: bilingual
**Başlık:** Cache-Aside Pattern
**İkon:** 🗄️
**EN:** HIT: GET product:42 → found → return instantly. MISS: GET product:42 → nil → query DB → SET product:42 value EX 300 → return. TTL prevents stale data automatically.
**TR:** HIT: Redis'te veri var → anında döndür. MISS: Redis'te yok → DB'den çek → TTL ile Redis'e yaz → döndür. TTL (Time to Live) süresi dolunca Redis otomatik siler, veri güncel kalır.

## Slide 5: image
**Başlık:** Cache-Aside Akışı
**Görsel:** cache_flow.png

## Slide 6: content
**Başlık:** Redis Veri Tipleri
**İkon:** 🧱
**İçerik:**
- String → SET user:name "Ali"  |  cache, sayaç, token
- Hash → HSET user:1 name "Ali" age 28  |  nesne saklama
- List → LPUSH jobs "task"  RPOP jobs  |  queue, feed
- Set → SADD tags "python"  SISMEMBER  |  benzersiz küme
- Sorted Set → ZADD rank 9500 "Ali"  |  leaderboard
- Stream → XADD events * action login  |  event log

## Slide 7: image
**Başlık:** Redis Veri Tipleri — Komutlar ve Kullanım
**Görsel:** data_types.png

## Slide 8: content
**Başlık:** Redis'in 4 Ana Kullanım Alanı
**İkon:** 🌐
**İçerik:**
- Cache: DB sorgusunu önbelleğe al, yanıt süresini 10ms'den 0.1ms'ye düşür
- Session Store: login oturumlarını Redis'te tut, tüm sunucular paylaşır
- Rate Limiting: INCR + EXPIRE ile dakikada 100 istek kuralı — atomik
- Pub/Sub & Queue: servisler arası mesajlaşma, background job sistemi

## Slide 9: bilingual
**Başlık:** Rate Limiting — Nasıl Çalışır?
**İkon:** 🚦
**EN:** INCR rate:{user_id} → if result == 1: EXPIRE key 60 → if result > 100: return 429. Single atomic operation. Works across 10 app servers simultaneously — no race condition possible.
**TR:** Her API isteğinde INCR ile sayacı artır. İlk istekte 60 saniyelik pencere başlat. 100'ü geçince 429 döndür. Tüm bunlar atomik — 10 sunucu aynı anda çalışsa bile sayaç asla yanlış olmaz.

## Slide 10: image
**Başlık:** Rate Limiting Akışı
**Görsel:** rate_limit.png

## Slide 11: content
**Başlık:** Replication ve Cluster
**İkon:** 🔗
**İçerik:**
- Replication: 1 master yazar, replica'lar okur — read-heavy sistemler için
- Sentinel: master çökerse replica'yı otomatik master yapar
- Cluster: 16384 slot'a böl, her shard kendi master+replica'sı — write-heavy
- Replication ne zaman? → < 100GB, okuma fazlaysa
- Cluster ne zaman? → > 100GB veya çok yazma varsa

## Slide 12: image
**Başlık:** Replication vs Cluster Mimarisi
**Görsel:** replication.png

## Slide 13: content
**Başlık:** Production'da Bilmen Gerekenler
**İkon:** ⚠️
**İçerik:**
- maxmemory-policy: mutlaka seç (allkeys-lru önerilir) — yoksa OOM crash
- TTL koymayı unutma — memory dolar, uygulama çöker
- KEYS * komutu production'da YASAK — tüm server'ı bloklar, SCAN kullan
- AOF (her write log) = güvenli ama yavaş / RDB (snapshot) = hızlı ama veri kaybı riski
- Connection pool kullan — her istekte yeni bağlantı açmak Redis'i ezer

## Slide 14: content
**Başlık:** Yazılımcılar Neden Redis Kullanır?
**İkon:** 🤔
**İçerik:**
- DB her sorgu için disk okur → yavaş; Redis RAM'de → aynı veri < 1ms'de döner
- 500 concurrent user → DB çöker; Redis önünde cache → DB sorgu sayısı %90 düşer
- Session'ı DB'de tutarsan her request'te JOIN; Redis'te key-value → anında
- Rate limiting için DB transaction yazılmaz — INCR atomik, tek satır kod
- Microservice'ler arası event için Kafka kurmak yerine Redis Pub/Sub yeter
- Leaderboard için SQL ORDER BY pahalı; ZADD/ZRANGE O(log N) — gerçek zamanlı

## Slide 15: closing
**Başlık:** Redis Sadece Cache Değil
**Mesaj:** Cache, session, rate limiting, distributed lock, leaderboard, pub/sub... Redis doğru kullanıldığında onlarca sorunu tek araçla, tek haneli milisaniyede çözer.
**İkon:** 🏆

## Slide 16: thankyou
