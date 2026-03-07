---
title: MongoDB Nedir?
subtitle: LinkedIn Carousel
topic: mongodb
---

## Slide 1: cover
**Başlık:** MongoDB - Document Database'i Doğru Kullanmak
**Alt başlık:** BSON modelleme, aggregation, index, replica set ve sharding
**İkon:** 🍃

## Slide 2: image
**Başlık:** MongoDB Genel Mimari
**Görsel:** cover.png

## Slide 3: bilingual
**Başlık:** MongoDB Nedir?
**İkon:** 📦
**EN:** MongoDB is a document database that stores data as BSON documents. It is designed for flexible schemas, high write throughput, and distributed deployments with replica sets and sharding.
**TR:** MongoDB, veriyi BSON dökümanları halinde saklayan bir doküman veritabanıdır. Esnek şema, yüksek yazma performansı ve replica set + sharding ile dağıtık mimari için tasarlanmıştır.

## Slide 4: content
**Başlık:** BSON ve Veri Modelleme Mantığı
**İkon:** 🧱
**İçerik:**
- JSON benzeri yapı kullanır ama BSON tipleri daha zengindir (date, binary, objectId)
- MongoDB'de tasarım tabloya göre değil erişim paternine göre yapılır
- Birlikte okunan veriler çoğunlukla aynı dökümanda tutulur (embedding)
- Sınırsız büyüme riski olan alt yapılar referansla ayrılır (referencing)
- Tek döküman boyutu üst sınırı 16 MiB olduğundan model buna göre planlanır

## Slide 5: image
**Başlık:** Embedding vs Referencing
**Görsel:** data_model.png

## Slide 6: bilingual
**Başlık:** WiredTiger Ne Sağlar?
**İkon:** ⚙️
**EN:** WiredTiger is the default storage engine. It provides compression and document-level concurrency control, improving both storage efficiency and concurrent write behavior.
**TR:** WiredTiger varsayılan storage engine'dir. Sıkıştırma ve document-level concurrency control sunar; böylece hem disk kullanımı hem de eşzamanlı yazma davranışı iyileşir.

## Slide 7: content
**Başlık:** Index Stratejisi Hayati
**İkon:** 🔍
**İçerik:**
- Compound index: filtre + sıralama paternine göre tasarlanmalı
- Multikey index: array alanlarında arama performansını yükseltir
- TTL index: süre dolan dokümanları otomatik temizler
- Text ve wildcard index belirli senaryolarda çok güçlüdür ama maliyetlidir
- Her index yazma maliyeti getirir; gereksiz index üretim performansını düşürür

## Slide 8: image
**Başlık:** MongoDB Index Tipleri
**Görsel:** indexes.png

## Slide 9: content
**Başlık:** Aggregation Pipeline Nasıl Düşünülmeli?
**İkon:** 🧪
**İçerik:**
- Pipeline aşamalıdır: $match -> $project -> $group -> $sort -> $limit
- Erken filtreleme ($match) çalışma setini küçülterek hız kazandırır
- Gerekli alanları erkenden seçmek memory kullanımını azaltır
- Ağır raporlar için index ve pipeline sırası birlikte optimize edilmelidir
- Analitik sorgularda explain() ile plan okumak zorunlu alışkanlık olmalı

## Slide 10: image
**Başlık:** Aggregation Pipeline Akışı
**Görsel:** aggregation.png

## Slide 11: bilingual
**Başlık:** Replica Set - Yüksek Erişilebilirlik
**İkon:** 🔗
**EN:** A replica set has one primary and one or more secondary nodes. Writes go to primary, secondaries replicate via oplog, and elections provide automatic failover.
**TR:** Replica set yapısında bir primary ve birden çok secondary bulunur. Yazmalar primary'e gider, secondaries oplog ile senkronize olur; seçim mekanizması otomatik failover sağlar.

## Slide 12: content
**Başlık:** Sharding - Yatay Ölçekleme
**İkon:** 🌐
**İçerik:**
- Veri shard key'e göre parçalanır ve farklı shard'lara dağıtılır
- mongos router sorguyu doğru shard'a yönlendirir
- Config server metadata tutar; balancer chunk dağılımını dengeler
- Shard key seçimi kritiktir: düşük kardinalite veya monotonic key hot-spot üretir
- Doğru shard key, cluster büyüdükçe lineer ölçeklenmeye yaklaşmayı sağlar

## Slide 13: image
**Başlık:** Replica Set + Sharded Cluster
**Görsel:** cluster.png

## Slide 14: content
**Başlık:** Transactions ve Tutarlılık
**İkon:** ✅
**İçerik:**
- Tek döküman işlemleri atomiktir ve çoğu kullanımda yeterlidir
- Çok döküman transaction desteklenir ama maliyeti daha yüksektir
- Gerçek ihtiyaç yoksa transaction yerine doğru veri modelleme tercih edilir
- Tutarlılık ihtiyacı read concern / write concern ile açık tanımlanmalıdır
- Dağıtık sistemde gecikme ve dayanıklılık arasında bilinçli trade-off yapılır

## Slide 15: closing
**Başlık:** MongoDB Güçlüdür, Ama Modelleme Belirleyicidir
**Mesaj:** MongoDB'de performansın anahtarı: erişim paternine göre model, doğru index, doğru shard key ve ölçülebilir pipeline optimizasyonu. Araç güçlü; başarı tasarım disiplininde.
**İkon:** 🏁

## Slide 16: thankyou
