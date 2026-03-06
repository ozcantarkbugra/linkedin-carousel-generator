"""
PostgreSQL diagram generator using Pillow.
Generates: cover.png, mvcc.png, wal.png, indexes.png, replication.png
"""

from PIL import Image, ImageDraw, ImageFont
import os


BG       = (26, 26, 46)
ACCENT   = (233, 69, 96)
TEXT     = (234, 234, 234)
SUBTEXT  = (168, 178, 216)
CARD     = (30, 40, 70)
CARD2    = (20, 30, 55)
GREEN    = (72, 199, 116)
ORANGE   = (255, 169, 64)
BLUE     = (64, 156, 255)
PURPLE   = (160, 90, 220)
WHITE    = (255, 255, 255)
DARK     = (10, 12, 25)
CODE_BG  = (15, 20, 40)


def _font(size=22, bold=False):
    candidates = [
        ("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        ("C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"),
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _canvas(w=900, h=900):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    return img, d


def _cx(draw, text, cx, y, font, color=TEXT):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text((cx - tw // 2, y), text, font=font, fill=color)


def _box(draw, x1, y1, x2, y2, fill, radius=10, outline=None, outline_w=2):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill,
                            outline=outline, width=outline_w)


def _arrow_down(draw, cx, y1, y2, color=SUBTEXT, w=3):
    draw.line([(cx, y1), (cx, y2 - 10)], fill=color, width=w)
    draw.polygon([(cx - 8, y2 - 12), (cx + 8, y2 - 12), (cx, y2)], fill=color)


def _arrow_right(draw, x1, x2, cy, color=SUBTEXT, w=3):
    draw.line([(x1, cy), (x2 - 10, cy)], fill=color, width=w)
    draw.polygon([(x2 - 12, cy - 7), (x2 - 12, cy + 7), (x2, cy)], fill=color)


# ─────────────────────────────────────────────
# 1. Cover — PostgreSQL Architecture Overview
# ─────────────────────────────────────────────
def generate_cover(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(40, bold=True)
    f_med  = _font(24, bold=True)
    f_sm   = _font(19)
    f_xs   = _font(16)

    _cx(d, "PostgreSQL", 450, 30, f_big, ACCENT)
    _cx(d, "Advanced Open-Source RDBMS", 450, 84, f_sm, SUBTEXT)

    # Architecture layers
    layers = [
        (BLUE,   "Client Layer",      "psql / app driver / pgAdmin / JDBC"),
        (PURPLE, "Query Processing",  "Parser → Planner → Executor"),
        (ACCENT, "Storage Engine",    "Heap Pages  |  MVCC Tuples  |  WAL"),
        (GREEN,  "Shared Memory",     "shared_buffers  |  WAL buffer  |  work_mem"),
        (ORANGE, "Background Procs",  "Autovacuum  |  WAL Writer  |  Checkpointer"),
        (CARD,   "Disk / OS",         "Data Files  |  WAL Segments  |  pg_wal/"),
    ]

    for i, (color, title, desc) in enumerate(layers):
        y = 155 + i * 100
        _box(d, 60, y, 840, y + 78, CARD, radius=10, outline=color, outline_w=2)
        _box(d, 60, y, 240, y + 78, color, radius=10)
        _box(d, 220, y, 240, y + 78, color)  # square right side of label
        _cx(d, title, 150, y + 24, _font(17, bold=True), WHITE)
        d.text((255, y + 14), desc, font=f_sm, fill=TEXT)
        if i < len(layers) - 1:
            _arrow_down(d, 450, y + 78, y + 100, SUBTEXT, w=2)

    # Feature row
    _box(d, 60, 775, 840, 870, CARD, radius=10, outline=(60, 70, 110))
    feats = [
        (ACCENT, "ACID"),
        (BLUE,   "MVCC"),
        (GREEN,  "JSONB"),
        (ORANGE, "GIN / GiST"),
        (PURPLE, "Extensions"),
    ]
    for i, (color, label) in enumerate(feats):
        x = 100 + i * 155
        _box(d, x, 790, x + 120, 858, color, radius=8)
        _cx(d, label, x + 60, 812, _font(18, bold=True), WHITE)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 2. MVCC — Multi-Version Concurrency Control
# ─────────────────────────────────────────────
def generate_mvcc(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(34, bold=True)
    f_bold = _font(21, bold=True)
    f_sm   = _font(18)
    f_xs   = _font(15)
    f_code = _font(16)

    _cx(d, "MVCC — Multi-Version Concurrency Control", 450, 28, f_big, ACCENT)
    _cx(d, "Readers never block writers. Writers never block readers.", 450, 78, f_sm, SUBTEXT)

    # Before UPDATE — row versions table
    _box(d, 40, 120, 860, 380, CARD, radius=12, outline=BLUE, outline_w=2)
    _cx(d, "Heap (Tablo Sayfasi) — Bir Satirin Versiyonlari", 450, 132, f_bold, BLUE)

    headers = ["xmin", "xmax", "name", "price", "Durum"]
    col_x = [70, 175, 280, 450, 590]
    header_y = 172

    for ci, h in enumerate(headers):
        d.text((col_x[ci], header_y), h, font=_font(16, bold=True), fill=ACCENT)

    row_data = [
        ("100", "200", "Kulaklık", "499.00", "DEAD  (tx 200 sildi)"),
        ("200", "350", "Kulaklık", "549.00", "DEAD  (tx 350 güncelledi)"),
        ("350", "0",   "Kulaklık", "599.00", "LIVE  (aktif versiyon)"),
    ]
    row_colors = [(80, 20, 20), (80, 40, 10), (20, 60, 20)]
    status_colors = [ACCENT, ORANGE, GREEN]

    for ri, (xmin, xmax, name, price, status) in enumerate(row_data):
        y = header_y + 42 + ri * 52
        _box(d, 50, y, 840, y + 42, row_colors[ri], radius=6)
        for ci, val in enumerate([xmin, xmax, name, price]):
            d.text((col_x[ci], y + 12), val, font=f_code, fill=TEXT)
        d.text((col_x[4], y + 12), status, font=f_code, fill=status_colors[ri])

    # MVCC guarantee boxes
    boxes = [
        (40,  405, GREEN,  "Transaction A (xid=300)",
         "SELECT price FROM products WHERE id=1",
         "→ 599.00  (canlı versiyon)",
         "Okuma anında kilitsiz. Hiçbir yazma beklemez."),
        (460, 405, ORANGE, "Transaction B (xid=351)",
         "UPDATE products SET price=649 WHERE id=1",
         "→ Yeni tuple ekler (xmin=351, xmax=0)",
         "Yazma eski versiyonu silmez — sadece xmax yazar."),
    ]

    for x, y, color, title, q1, q2, note in boxes:
        _box(d, x, y, x + 400, y + 260, CARD, radius=12, outline=color, outline_w=2)
        _cx(d, title, x + 200, y + 14, _font(17, bold=True), color)
        _box(d, x + 16, y + 50, x + 384, y + 120, CODE_BG, radius=6)
        d.text((x + 26, y + 58), q1, font=f_code, fill=GREEN)
        d.text((x + 26, y + 88), q2, font=f_code, fill=SUBTEXT)
        d.text((x + 16, y + 134), note, font=f_xs, fill=TEXT)

    # VACUUM note
    _box(d, 40, 695, 860, 780, (50, 20, 20), radius=10, outline=ACCENT)
    _cx(d, "Dead Tuple Birikimi → VACUUM Gerekli", 450, 707, f_bold, ACCENT)
    _cx(d, "MVCC dead tuple'lar bırakır → tablo şişer → VACUUM temizler → alan geri kazanılır", 450, 742, f_sm, TEXT)

    # Key insight
    _box(d, 40, 800, 860, 878, CARD, radius=10, outline=GREEN)
    _cx(d, "xmin = oluşturan transaction ID     xmax = silen/güncelleyen transaction ID", 450, 818, f_xs, SUBTEXT)
    _cx(d, "xmax = 0 ise tuple hala canlı. Snapshot tuple'ın xmin'i kapsıyorsa görünür.", 450, 846, f_xs, SUBTEXT)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 3. WAL — Write-Ahead Log
# ─────────────────────────────────────────────
def generate_wal(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(34, bold=True)
    f_bold = _font(21, bold=True)
    f_sm   = _font(18)
    f_xs   = _font(15)
    f_code = _font(16)

    _cx(d, "WAL — Write-Ahead Log", 450, 28, f_big, ACCENT)
    _cx(d, "Önce yaz, sonra uygula. Crash olursa replay ile kurtar.", 450, 76, f_sm, SUBTEXT)

    # Write flow steps
    steps = [
        (BLUE,   "1. Sorgu Geldi",         "INSERT INTO orders VALUES (42, 'shipped')"),
        (PURPLE, "2. WAL Record Oluştur",  "WAL buffer'a LSN(Log Sequence Number) ile kaydet"),
        (ORANGE, "3. Commit — fsync!",     "WAL segmenti diske flush edilir  →  Durability garantisi"),
        (GREEN,  "4. Heap Page Güncelle",  "Asenkron: data dosyaları sonradan yazılır (bgwriter)"),
        (ACCENT, "5. Checkpoint",          "Dirty buffer'lar diske yazılır, WAL temizlenebilir"),
    ]

    for i, (color, title, desc) in enumerate(steps):
        y = 128 + i * 108
        _box(d, 60, y, 840, y + 82, CARD, radius=10, outline=color, outline_w=2)
        _box(d, 60, y, 90, y + 82, color, radius=10)
        _box(d, 78, y, 90, y + 82, color)
        _cx(d, str(i + 1), 75, y + 28, _font(20, bold=True), WHITE)
        d.text((108, y + 12), title, font=f_bold, fill=color)
        d.text((108, y + 46), desc, font=f_code, fill=SUBTEXT)
        if i < len(steps) - 1:
            _arrow_down(d, 450, y + 82, y + 108, SUBTEXT, w=2)

    # Benefits row
    _box(d, 40, 680, 860, 880, CARD, radius=12, outline=(60, 70, 110))
    _cx(d, "WAL ile Kazanilan 3 Super Guc", 450, 694, f_bold, ACCENT)

    benefits = [
        (GREEN,  "Crash Recovery",      "Son checkpoint'ten\nWAL replay → sıfır veri kaybı"),
        (BLUE,   "Streaming Replication","WAL primary'dan\nreplica'ya gerçek zamanlı akar"),
        (ORANGE, "PITR",                 "Point-in-Time Recovery\nHerhangi bir ana dön"),
    ]
    for i, (color, title, desc) in enumerate(benefits):
        x = 65 + i * 275
        _box(d, x, 730, x + 245, 868, color, radius=10)
        _cx(d, title, x + 122, 742, _font(17, bold=True), WHITE)
        lines = desc.split("\n")
        for li, line in enumerate(lines):
            _cx(d, line, x + 122, 778 + li * 30, f_xs, WHITE)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 4. Index Types
# ─────────────────────────────────────────────
def generate_indexes(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(34, bold=True)
    f_bold = _font(20, bold=True)
    f_sm   = _font(17)
    f_xs   = _font(14)
    f_code = _font(15)

    _cx(d, "PostgreSQL Index Tipleri", 450, 28, f_big, ACCENT)
    _cx(d, "Dogru index = 100x hiz. Yanlis index = daha da yavas.", 450, 76, f_sm, SUBTEXT)

    index_types = [
        ("B-tree", BLUE,
         "Varsayilan. Sirali veri icin ideal.",
         "=  <  >  BETWEEN  ORDER BY  LIKE 'abc%'",
         "CREATE INDEX ON users(email);"),
        ("Hash", GREEN,
         "Yalnizca esitlik karsilastirmasi.",
         "=  (sadece)  —  B-tree'den hizli tek kullanim",
         "CREATE INDEX ON sessions USING hash(token);"),
        ("GIN", ORANGE,
         "Coklu deger iceren kolonlar.",
         "JSONB @>  ||  Array @>  ||  Full-text @@",
         "CREATE INDEX ON docs USING gin(body_tsvector);"),
        ("GiST", PURPLE,
         "Geometrik, range, yakinlik sorgulari.",
         "PostGIS  ||  Range overlap  ||  Nearest neighbor",
         "CREATE INDEX ON places USING gist(location);"),
        ("BRIN", ACCENT,
         "Fiziksel siradaki cok buyuk tablolar.",
         "Zaman serisi / insert-only tablolar — cok kucuk boyut",
         "CREATE INDEX ON logs USING brin(created_at);"),
        ("Partial", (30, 150, 160),
         "Sadece belirli satirlari indexle.",
         "WHERE kosuluyla filtrelenmi satir kumesi",
         "CREATE INDEX ON orders(id) WHERE status='pending';"),
    ]

    cols, rows_n = 2, 3
    bw, bh = 400, 232
    gx, gy = 48, 108

    for i, (name, color, desc, ops, code) in enumerate(index_types):
        col = i % cols
        row = i // cols
        x = gx + col * (bw + 52)
        y = gy + row * (bh + 18)

        _box(d, x, y, x + bw, y + bh, CARD, radius=12, outline=color, outline_w=2)
        _box(d, x, y, x + bw, y + 44, color, radius=12)
        _box(d, x, y + 30, x + bw, y + 44, color)
        d.text((x + 14, y + 10), name, font=f_bold, fill=WHITE)

        d.text((x + 14, y + 52), desc, font=f_sm, fill=TEXT)
        d.text((x + 14, y + 80), ops, font=f_xs, fill=SUBTEXT)

        _box(d, x + 10, y + 110, x + bw - 10, y + bh - 10, CODE_BG, radius=6)
        d.text((x + 22, y + 122), code, font=f_code, fill=GREEN)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 5. Replication — Streaming + Logical + Patroni
# ─────────────────────────────────────────────
def generate_replication(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(32, bold=True)
    f_bold = _font(20, bold=True)
    f_sm   = _font(17)
    f_xs   = _font(14)
    f_code = _font(15)

    _cx(d, "PostgreSQL Replication", 450, 28, f_big, ACCENT)

    # ── LEFT: Streaming Replication ──
    _box(d, 20, 78, 430, 460, CARD, radius=12, outline=BLUE, outline_w=2)
    _cx(d, "Streaming Replication", 225, 90, f_bold, BLUE)

    # Primary
    _box(d, 90, 130, 360, 200, (100, 20, 40), radius=10)
    _cx(d, "PRIMARY", 225, 140, f_bold, WHITE)
    _cx(d, "Okuma + Yazma", 225, 170, f_xs, SUBTEXT)

    # WAL arrow
    _cx(d, "WAL Stream", 225, 210, f_xs, ORANGE)
    _arrow_down(d, 225, 200, 250, ORANGE)

    # PgBouncer
    _box(d, 90, 250, 360, 305, (40, 60, 90), radius=8, outline=SUBTEXT)
    _cx(d, "pgBouncer  (connection pool)", 225, 265, f_xs, SUBTEXT)

    # Replicas
    for i, (rx, label, note) in enumerate([(120, "REPLICA 1", "Sync"), (330, "REPLICA 2", "Async")]):
        _box(d, rx - 90, 330, rx + 90, 400, BLUE, radius=8)
        _cx(d, label, rx, 340, f_xs, WHITE)
        _cx(d, "Sadece Okuma", rx, 362, f_xs, WHITE)
        col = GREEN if note == "Sync" else ORANGE
        _cx(d, note, rx, 382, f_xs, col)
        d.line([(225, 305), (rx, 330)], fill=BLUE, width=2)

    _box(d, 40, 415, 410, 452, (30, 50, 30), radius=6, outline=GREEN)
    _cx(d, "Patroni + etcd  →  Otomatik Failover", 225, 426, f_xs, GREEN)

    # ── RIGHT: Logical Replication ──
    _box(d, 470, 78, 880, 460, CARD, radius=12, outline=ORANGE, outline_w=2)
    _cx(d, "Logical Replication", 675, 90, f_bold, ORANGE)

    _box(d, 510, 130, 840, 195, (100, 50, 10), radius=10)
    _cx(d, "Publisher (PG 14)", 675, 145, f_bold, WHITE)

    _cx(d, "PUBLICATION my_pub FOR TABLE orders;", 675, 210, f_code, ORANGE)
    _cx(d, "Yalnizca secili tablolar replike edilir", 675, 240, f_xs, SUBTEXT)
    _arrow_down(d, 675, 255, 290, ORANGE)

    _box(d, 510, 290, 840, 355, (60, 80, 10), radius=10)
    _cx(d, "Subscriber (PG 16)", 675, 305, f_bold, WHITE)
    _cx(d, "SUBSCRIPTION my_sub ...", 675, 333, f_code, GREEN)

    use_cases = [
        "Farkli PG surumu migrasyonu",
        "Partial replication (sadece bazi tablolar)",
        "Cross-region veri dagitimi",
    ]
    for i, uc in enumerate(use_cases):
        d.text((490, 372 + i * 28), f"• {uc}", font=f_xs, fill=TEXT)

    # ── BOTTOM: Comparison ──
    _box(d, 20, 475, 880, 880, CARD, radius=12)
    _cx(d, "Sync vs Async Replication", 450, 488, f_bold, ACCENT)

    rows_data = [
        ("Commit davranisi", "Replica onaylayana kadar bekler", "Aninda commit doner"),
        ("Veri kaybi riski", "Sifir — garantili", "Replica biraz geride kalabilir"),
        ("Performans",       "Dusuk  (network RTT ekler)",     "Yuksek  (non-blocking)"),
        ("Kullanim",         "Finansal sistemler, kritik veri", "Analytics, reporting replica"),
        ("Ayar",             "synchronous_standby_names = '1'", "synchronous_commit = off"),
    ]
    headers = ["Ozellik", "Synchronous", "Asynchronous"]
    col_x = [40, 300, 580]

    for ci, h in enumerate(headers):
        d.text((col_x[ci], 530), h, font=_font(16, bold=True), fill=ACCENT)

    for ri, row in enumerate(rows_data):
        y = 562 + ri * 60
        if ri % 2 == 0:
            _box(d, 25, y - 4, 870, y + 44, (22, 32, 58), radius=4)
        col_colors = [SUBTEXT, GREEN, ORANGE]
        for ci, (cell, color) in enumerate(zip(row, col_colors)):
            d.text((col_x[ci], y + 8), cell, font=f_xs, fill=color)

    img.save(output_path, "PNG")


def generate_all(topic_dir: str):
    assets = os.path.join(topic_dir, "assets")
    os.makedirs(assets, exist_ok=True)
    tasks = [
        ("cover.png",       generate_cover),
        ("mvcc.png",        generate_mvcc),
        ("wal.png",         generate_wal),
        ("indexes.png",     generate_indexes),
        ("replication.png", generate_replication),
    ]
    for filename, func in tasks:
        path = os.path.join(assets, filename)
        func(path)
        print(f"  Generated: {path}")


if __name__ == "__main__":
    generate_all("postgresql")
