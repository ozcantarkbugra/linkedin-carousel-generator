"""
Professional diagram generator using Pillow.
Clean, readable diagrams for each Redis concept.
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


def _code_block(draw, img, x, y, w, lines, font):
    """Draw a dark code block with monospace text."""
    line_h = font.getbbox("A")[3] + 10
    h = len(lines) * line_h + 20
    _box(draw, x, y, x + w, y + h, CODE_BG, radius=6, outline=(50, 60, 100))
    for i, line in enumerate(lines):
        # Syntax highlight: keywords in accent, rest in green
        draw.text((x + 14, y + 10 + i * line_h), line, font=font, fill=GREEN)
    return h


# ─────────────────────────────────────────────
# 1. Cover — Redis Architecture Overview
# ─────────────────────────────────────────────
def generate_redis_logo(output_path: str):
    img, d = _canvas(900, 900)

    # Title
    f_big  = _font(42, bold=True)
    f_med  = _font(26, bold=True)
    f_sm   = _font(20)
    f_code = _font(19)

    _cx(d, "Redis Mimarisi", 450, 40, f_big, ACCENT)
    _cx(d, "Remote Dictionary Server", 450, 95, f_med, SUBTEXT)

    # Flow diagram: Client → Redis → DB
    nodes = [
        (150, 220, 260, 290, ACCENT,  "CLIENT"),
        (375, 220, 525, 290, (180,30,45), "REDIS"),
        (640, 220, 750, 290, BLUE,   "DATABASE"),
    ]
    for x1, y1, x2, y2, c, label in nodes:
        _box(d, x1, y1, x2, y2, c, radius=12)
        _cx(d, label, (x1+x2)//2, y1 + 22, f_med, WHITE)

    # Arrows between nodes
    _arrow_right(d, 260, 375, 255, color=GREEN)
    _arrow_right(d, 525, 640, 255, color=ORANGE)
    d.text((290, 225), "1. Check", font=f_sm, fill=GREEN)
    d.text((535, 225), "2. Miss→DB", font=f_sm, fill=ORANGE)

    # Return arrows (below)
    d.line([(375, 295), (260, 295)], fill=GREEN, width=2)
    d.polygon([(260, 290), (260, 300), (248, 295)], fill=GREEN)
    d.text((275, 298), "HIT ✓", font=f_sm, fill=GREEN)

    d.line([(640, 305), (525, 305)], fill=ORANGE, width=2)
    d.polygon([(525, 300), (525, 310), (513, 305)], fill=ORANGE)
    d.text((527, 308), "Store+TTL", font=f_sm, fill=ORANGE)

    # Performance box
    _box(d, 60, 360, 840, 480, CARD, radius=10)
    _cx(d, "Neden Bu Kadar Hızlı?", 450, 370, f_med, ACCENT)

    perf = [
        ("💾  Disk Erişimi",   "~10 ms",  ORANGE),
        ("🧠  RAM Erişimi",    "~100 ns", GREEN),
        ("⚡  Redis Yanıtı",   "< 1 ms",  ACCENT),
    ]
    for i, (label, val, color) in enumerate(perf):
        x = 100 + i * 270
        _box(d, x, 400, x + 230, 470, CARD2, radius=8)
        d.text((x + 12, 408), label, font=f_sm, fill=TEXT)
        _cx(d, val, x + 115, 430, _font(22, bold=True), color)

    # Features list
    _cx(d, "Redis Ne Değildir?  →  Sadece cache değil!", 450, 505, f_med, TEXT)

    features = [
        ("🗄️  Cache",          "Sık kullanılan veriyi önbelleğe alır"),
        ("🔐  Session Store",  "Kullanıcı oturumlarını saklar"),
        ("🚦  Rate Limiter",   "API istek sınırlandırma"),
        ("📨  Message Queue",  "Servisler arası mesajlaşma"),
        ("🏆  Leaderboard",    "Sorted Set ile anlık sıralama"),
        ("🔒  Dist. Lock",     "Redlock ile dağıtık kilit"),
    ]
    for i, (title, desc) in enumerate(features):
        col = i % 2
        row = i // 2
        x = 60 + col * 430
        y = 545 + row * 95
        _box(d, x, y, x + 390, y + 80, CARD, radius=8, outline=(60,70,110))
        d.text((x + 14, y + 10), title, font=_font(20, bold=True), fill=ACCENT)
        d.text((x + 14, y + 42), desc, font=f_sm, fill=TEXT)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 2. Cache Flow — Step by step
# ─────────────────────────────────────────────
def generate_cache_flow(output_path: str):
    img, d = _canvas(900, 900)

    f_bold = _font(24, bold=True)
    f_med  = _font(20, bold=True)
    f_sm   = _font(18)
    f_code = _font(17)

    _cx(d, "Cache-Aside Pattern", 450, 35, _font(36, bold=True), ACCENT)
    _cx(d, "Redis'i cache olarak kullanmanın en yaygın yöntemi", 450, 85, f_sm, SUBTEXT)

    # HIT path (left column)
    _cx(d, "✅  CACHE HIT", 225, 140, f_med, GREEN)
    hit_steps = [
        (ACCENT,    "1. İstek Geldi",     "GET /product/42"),
        (CARD,      "2. Redis'e Bak",     "GET product:42"),
        (GREEN,     "3. Veri Bulundu!",   "Sonuç: {name: 'Kulaklık'}"),
        (CARD,      "4. Yanıt Döndür",    "200 OK → Client"),
    ]
    for i, (color, title, sub) in enumerate(hit_steps):
        y = 180 + i * 130
        _box(d, 40, y, 410, y + 90, color if color != CARD else CARD, radius=10,
             outline=GREEN if color == GREEN else (60,70,110))
        d.text((60, y + 12), title, font=f_med, fill=WHITE)
        _box(d, 55, y + 42, 395, y + 78, CODE_BG, radius=5)
        d.text((68, y + 50), sub, font=f_code, fill=GREEN)
        if i < len(hit_steps) - 1:
            _arrow_down(d, 225, y + 90, y + 130, GREEN)

    # MISS path (right column)
    _cx(d, "❌  CACHE MISS", 675, 140, f_med, ORANGE)
    miss_steps = [
        (ACCENT,    "1. İstek Geldi",       "GET /product/42"),
        (CARD,      "2. Redis'e Bak",       "GET product:42  →  nil"),
        ((80,40,10),"3. DB'den Çek",        "SELECT * FROM products"),
        (CARD,      "4. Redis'e Yaz+TTL",   "SET product:42 ... EX 300"),
        (CARD,      "5. Yanıt Döndür",      "200 OK → Client"),
    ]
    for i, (color, title, sub) in enumerate(miss_steps):
        y = 180 + i * 105
        bcolor = color if isinstance(color, tuple) and color != CARD else CARD
        _box(d, 490, y, 860, y + 82, bcolor, radius=10,
             outline=ORANGE if color == (80,40,10) else (60,70,110))
        d.text((510, y + 10), title, font=f_med, fill=WHITE)
        _box(d, 505, y + 38, 845, y + 72, CODE_BG, radius=5)
        d.text((518, y + 45), sub, font=f_code, fill=ORANGE)
        if i < len(miss_steps) - 1:
            _arrow_down(d, 675, y + 82, y + 105, ORANGE)

    # Divider
    d.line([(450, 140), (450, 720)], fill=(60, 70, 110), width=2)

    # TTL note at bottom
    _box(d, 40, 730, 860, 840, CARD, radius=10, outline=ACCENT)
    _cx(d, "📌  TTL (Time To Live)", 450, 742, f_med, ACCENT)
    _cx(d, "SET key value EX 300   →   300 saniye sonra Redis otomatik siler", 450, 775, f_code, TEXT)
    _cx(d, "Stale data önlenir. Cache her zaman taze kalır.", 450, 808, f_sm, SUBTEXT)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 3. Data Types — one per card
# ─────────────────────────────────────────────
def generate_data_types(output_path: str):
    img, d = _canvas(900, 900)

    f_title = _font(34, bold=True)
    f_bold  = _font(21, bold=True)
    f_sm    = _font(17)
    f_code  = _font(16)

    _cx(d, "Redis Veri Tipleri", 450, 30, f_title, ACCENT)

    types = [
        ("String", ACCENT,
         "En temel tip. Metin, sayı veya binary.",
         ["SET user:name \"Ahmet\"", "GET user:name   # → Ahmet", "INCR page:views  # sayaç"]),
        ("Hash", BLUE,
         "Nesne saklamak için. SQL'deki row gibi.",
         ["HSET user:1 name \"Ali\" age 28", "HGET user:1 name  # → Ali", "HGETALL user:1"]),
        ("List", GREEN,
         "Sıralı liste. Sol/sağ ekleme ile queue.",
         ["LPUSH jobs \"email:send\"", "RPOP jobs   # ilk işi al", "LLEN jobs   # kaç iş var?"]),
        ("Sorted Set", ORANGE,
         "Skorlu sıralı küme. Leaderboard için ideal.",
         ["ZADD leaderboard 9500 \"Ali\"", "ZADD leaderboard 8200 \"Veli\"", "ZRANGE leaderboard 0 2 REV"]),
        ("Set", (160, 90, 220),
         "Benzersiz öğe kümesi. Tekrar kabul etmez.",
         ["SADD online:users \"user:1\"", "SISMEMBER online:users \"user:1\"", "SCARD online:users # kaç kişi"]),
        ("Stream", (30, 160, 180),
         "Event log akışı. Kafka benzeri kullanım.",
         ["XADD events * action login user 1", "XREAD COUNT 10 STREAMS events 0", "# Consumer group desteği"]),
    ]

    cols, rows = 2, 3
    bw, bh = 400, 240
    gx, gy = 50, 10
    sy = 90

    for i, (name, color, desc, code_lines) in enumerate(types):
        col = i % cols
        row = i // cols
        x = gx + col * (bw + 50)
        y = sy + row * (bh + 18)

        # Card
        _box(d, x, y, x + bw, y + bh, CARD, radius=12, outline=color, outline_w=2)
        # Color header strip
        _box(d, x, y, x + bw, y + 44, color, radius=12)
        _box(d, x, y + 30, x + bw, y + 44, color)  # square bottom corners of header
        d.text((x + 14, y + 10), name, font=f_bold, fill=WHITE)

        d.text((x + 14, y + 52), desc, font=f_sm, fill=SUBTEXT)

        # Code block
        _box(d, x + 10, y + 84, x + bw - 10, y + bh - 10, CODE_BG, radius=6)
        for ci, line in enumerate(code_lines):
            col_line = GREEN if not line.startswith("#") else SUBTEXT
            d.text((x + 22, y + 94 + ci * 44), line, font=f_code, fill=col_line)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 4. Rate Limiting — clear flow
# ─────────────────────────────────────────────
def generate_rate_limit(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(34, bold=True)
    f_bold = _font(22, bold=True)
    f_sm   = _font(19)
    f_code = _font(18)

    _cx(d, "Rate Limiting with Redis", 450, 30, f_big, ACCENT)
    _cx(d, "INCR + EXPIRE ile atomik istek sınırlandırma", 450, 80, f_sm, SUBTEXT)

    # Flow steps
    steps = [
        (GREEN,  "1. API İsteği Geldi",         "POST /api/login   user_id=42"),
        (BLUE,   "2. Sayacı Artır",              "INCR rate:42:2024-01-01-14:30"),
        (ORANGE, "3. İlk İstekse TTL Başlat",   "EXPIRE rate:42:2024-01-01-14:30 60"),
        (ACCENT, "4. Limit Kontrolü",            "Sayaç > 100  ?"),
    ]

    for i, (color, title, sub) in enumerate(steps):
        y = 130 + i * 135
        _box(d, 80, y, 820, y + 100, CARD, radius=12, outline=color, outline_w=2)
        # Left color bar
        _box(d, 80, y, 110, y + 100, color, radius=12)
        _box(d, 100, y, 110, y + 100, color)
        d.text((125, y + 12), title, font=f_bold, fill=color)
        _box(d, 125, y + 48, 810, y + 88, CODE_BG, radius=6)
        d.text((138, y + 56), sub, font=f_code, fill=GREEN)
        if i < len(steps) - 1:
            _arrow_down(d, 450, y + 100, y + 135)

    # Branch: allow vs reject
    branch_y = 130 + 4 * 135 - 5
    _box(d, 80, branch_y, 430, branch_y + 90, (20, 80, 30), radius=12, outline=GREEN, outline_w=2)
    _cx(d, "✅  İzin Ver", 255, branch_y + 10, f_bold, GREEN)
    _cx(d, "200 OK → devam et", 255, branch_y + 50, f_sm, TEXT)

    _box(d, 470, branch_y, 820, branch_y + 90, (80, 20, 20), radius=12, outline=ACCENT, outline_w=2)
    _cx(d, "🚫  Reddet", 645, branch_y + 10, f_bold, ACCENT)
    _cx(d, "429 Too Many Requests", 645, branch_y + 50, f_sm, TEXT)

    # Arrows to branches
    d.line([(450, branch_y - 5), (255, branch_y)], fill=GREEN, width=2)
    d.line([(450, branch_y - 5), (645, branch_y)], fill=ACCENT, width=2)

    # Why Redis note
    note_y = branch_y + 105
    _box(d, 80, note_y, 820, note_y + 95, CARD, radius=10, outline=BLUE)
    _cx(d, "Neden Redis?", 450, note_y + 10, f_bold, BLUE)
    _cx(d, "INCR atomiktir → iki sunucu aynı anda çalışsa bile race condition olmaz", 450, note_y + 45, f_sm, TEXT)
    _cx(d, "Memory'de çalışır → her istekte DB sorgusu yok, ultra hızlı", 450, note_y + 72, f_sm, SUBTEXT)

    img.save(output_path, "PNG")


# ─────────────────────────────────────────────
# 5. Replication & Cluster
# ─────────────────────────────────────────────
def generate_replication(output_path: str):
    img, d = _canvas(900, 900)

    f_big  = _font(32, bold=True)
    f_bold = _font(21, bold=True)
    f_sm   = _font(18)
    f_xs   = _font(15)

    _cx(d, "Redis: Replication vs Cluster", 450, 30, f_big, ACCENT)

    # ── LEFT: Replication ──
    _box(d, 20, 80, 430, 530, CARD, radius=12, outline=GREEN, outline_w=2)
    _cx(d, "Replication", 225, 90, f_bold, GREEN)
    _cx(d, "Okuma yükünü dağıtmak için", 225, 122, f_xs, SUBTEXT)

    # Master node
    _box(d, 100, 160, 350, 230, (160, 30, 50), radius=10)
    _cx(d, "MASTER", 225, 170, f_bold, WHITE)
    _cx(d, "Okuma + Yazma", 225, 200, f_xs, SUBTEXT)

    # Replica nodes
    for i, (rx, label) in enumerate([(80, "REPLICA 1"), (225, "REPLICA 2"), (370, "REPLICA 3")]):
        _box(d, rx - 60, 310, rx + 60, 375, BLUE, radius=8)
        _cx(d, label, rx, 318, f_xs, WHITE)
        _cx(d, "Sadece Okuma", rx, 344, f_xs, SUBTEXT)
        d.line([(225, 230), (rx, 310)], fill=GREEN, width=2)

    # Sentinel
    _box(d, 60, 400, 390, 445, (40, 60, 80), radius=8, outline=SUBTEXT)
    _cx(d, "🛡️  Sentinel — Otomatik Failover", 225, 410, f_xs, SUBTEXT)

    # Use case
    _cx(d, "Kullanım: Okuma ağırlıklı sistemler", 225, 465, f_xs, TEXT)
    _cx(d, "Örn: sosyal medya feed, ürün listesi", 225, 490, f_xs, SUBTEXT)

    # ── RIGHT: Cluster ──
    _box(d, 470, 80, 880, 530, CARD, radius=12, outline=ORANGE, outline_w=2)
    _cx(d, "Cluster", 675, 90, f_bold, ORANGE)
    _cx(d, "Yatay ölçekleme için", 675, 122, f_xs, SUBTEXT)

    shards = [
        (560, 170, "Shard 1",  "Slot 0–5460"),
        (675, 170, "Shard 2",  "Slot 5461–10922"),
        (790, 170, "Shard 3",  "Slot 10923–16383"),
    ]
    for sx, sy2, name, slots in shards:
        _box(d, sx - 70, sy2, sx + 70, sy2 + 90, (100, 60, 20), radius=8, outline=ORANGE)
        _cx(d, name, sx, sy2 + 8, f_xs, WHITE)
        _cx(d, "Master", sx, sy2 + 30, f_xs, ORANGE)
        _box(d, sx - 50, sy2 + 52, sx + 50, sy2 + 85, CARD2, radius=5)
        _cx(d, slots, sx, sy2 + 60, f_xs, SUBTEXT)

    # Replica per shard
    for sx, _, _, _ in shards:
        _box(d, sx - 55, 290, sx + 55, 340, CARD2, radius=6, outline=(80,80,80))
        _cx(d, "Replica", sx, 305, f_xs, SUBTEXT)
        d.line([(sx, 260), (sx, 290)], fill=(80,80,80), width=2)

    _cx(d, "16384 hash slot → tüm node'lara dağıtılır", 675, 370, f_xs, TEXT)
    _cx(d, "Kullanım: Yazma ağırlıklı / büyük veri", 675, 400, f_xs, TEXT)
    _cx(d, "Örn: gaming, real-time analytics", 675, 425, f_xs, SUBTEXT)

    # ── BOTTOM: Comparison table ──
    _box(d, 20, 555, 880, 860, CARD, radius=12)
    _cx(d, "Hangisini Seçmeli?", 450, 565, f_bold, ACCENT)

    headers = ["Özellik", "Replication", "Cluster"]
    rows_data = [
        ["Amaç",           "Okuma ölçekleme",   "Yazma + depolama ölçekleme"],
        ["Veri dağılımı",  "Her node full copy", "Sharding (parçalara bölme)"],
        ["Failover",       "Sentinel yönetir",   "Otomatik (dahili)"],
        ["Kurulum",        "Basit",               "Daha karmaşık"],
        ["Ne zaman?",      "< 100GB, read-heavy", "> 100GB veya write-heavy"],
    ]
    col_x = [50, 320, 590]
    row_start = 600

    for ci, h in enumerate(headers):
        d.text((col_x[ci], row_start), h, font=f_bold, fill=ACCENT)

    for ri, row in enumerate(rows_data):
        y = row_start + 44 + ri * 48
        if ri % 2 == 0:
            _box(d, 30, y - 4, 870, y + 36, (22, 32, 58), radius=4)
        for ci, cell in enumerate(row):
            color = SUBTEXT if ci == 0 else TEXT
            d.text((col_x[ci], y), cell, font=f_xs, fill=color)

    img.save(output_path, "PNG")


def generate_all(topic_dir: str):
    assets = os.path.join(topic_dir, "assets")
    os.makedirs(assets, exist_ok=True)
    tasks = [
        ("cover.png",       generate_redis_logo),
        ("cache_flow.png",  generate_cache_flow),
        ("data_types.png",  generate_data_types),
        ("rate_limit.png",  generate_rate_limit),
        ("replication.png", generate_replication),
    ]
    for filename, func in tasks:
        path = os.path.join(assets, filename)
        func(path)
        print(f"  Generated: {path}")


if __name__ == "__main__":
    generate_all("redis")
