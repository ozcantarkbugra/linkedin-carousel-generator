"""
MongoDB diagram generator using Pillow.
Generates: cover.png, data_model.png, indexes.png, cluster.png, aggregation.png
"""

import os
from PIL import Image, ImageDraw, ImageFont


BG = (26, 26, 46)
ACCENT = (233, 69, 96)
TEXT = (234, 234, 234)
SUBTEXT = (168, 178, 216)
CARD = (30, 40, 70)
CARD2 = (20, 30, 55)
GREEN = (72, 199, 116)
ORANGE = (255, 169, 64)
BLUE = (64, 156, 255)
PURPLE = (160, 90, 220)
WHITE = (255, 255, 255)
CODE_BG = (15, 20, 40)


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
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=outline_w)


def _arrow_down(draw, cx, y1, y2, color=SUBTEXT, w=3):
    draw.line([(cx, y1), (cx, y2 - 10)], fill=color, width=w)
    draw.polygon([(cx - 8, y2 - 12), (cx + 8, y2 - 12), (cx, y2)], fill=color)


def generate_cover(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(40, bold=True)
    f_med = _font(23, bold=True)
    f_sm = _font(18)

    _cx(d, "MongoDB", 450, 32, f_big, ACCENT)
    _cx(d, "Document model, aggregation, replica set, sharding", 450, 86, f_sm, SUBTEXT)

    layers = [
        (BLUE, "Application Layer", "Node/Java/.NET/Python drivers + API services"),
        (PURPLE, "Document Model", "JSON-like BSON documents in collections"),
        (ACCENT, "Query Engine", "Find API + Aggregation Pipeline + indexes"),
        (GREEN, "Storage Engine", "WiredTiger: compression + document-level concurrency"),
        (ORANGE, "Durability", "Journaling + write concern + replication"),
        (CARD, "Scale Out", "Replica sets for HA, sharding for horizontal scale"),
    ]

    for i, (color, title, desc) in enumerate(layers):
        y = 155 + i * 100
        _box(d, 55, y, 845, y + 78, CARD, radius=10, outline=color, outline_w=2)
        _box(d, 55, y, 245, y + 78, color, radius=10)
        _box(d, 225, y, 245, y + 78, color)
        _cx(d, title, 150, y + 24, _font(17, bold=True), WHITE)
        d.text((260, y + 14), desc, font=f_sm, fill=TEXT)
        if i < len(layers) - 1:
            _arrow_down(d, 450, y + 78, y + 100, SUBTEXT, w=2)

    _box(d, 55, 775, 845, 868, CARD, radius=10, outline=(60, 70, 110))
    badges = [("BSON", ACCENT), ("WiredTiger", BLUE), ("Replica Set", GREEN), ("Sharding", ORANGE), ("Pipeline", PURPLE)]
    for i, (label, color) in enumerate(badges):
        x = 90 + i * 152
        _box(d, x, 790, x + 120, 856, color, radius=8)
        _cx(d, label, x + 60, 812, _font(16, bold=True), WHITE)

    img.save(output_path, "PNG")


def generate_data_model(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(33, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_code = _font(14)

    _cx(d, "Embedding vs Referencing", 450, 30, f_big, ACCENT)
    _cx(d, "Model around access patterns, not table-first design", 450, 76, f_sm, SUBTEXT)

    # Left card: embedding
    _box(d, 40, 120, 430, 540, CARD, radius=12, outline=GREEN, outline_w=2)
    _cx(d, "Embedding", 235, 135, f_bold, GREEN)
    d.text((60, 165), "Use when child data is read together", font=f_sm, fill=TEXT)
    _box(d, 55, 205, 415, 520, CODE_BG, radius=8)
    embed_doc = [
        "{",
        "  _id: 42,",
        "  customer: \"Ali\",",
        "  items: [",
        "    { sku: \"KB-1\", qty: 2 },",
        "    { sku: \"MS-9\", qty: 1 }",
        "  ],",
        "  total: 1499",
        "}",
    ]
    for i, line in enumerate(embed_doc):
        d.text((70, 220 + i * 30), line, font=f_code, fill=GREEN)

    # Right card: referencing
    _box(d, 470, 120, 860, 540, CARD, radius=12, outline=ORANGE, outline_w=2)
    _cx(d, "Referencing", 665, 135, f_bold, ORANGE)
    d.text((490, 165), "Use for large or shared sub-documents", font=f_sm, fill=TEXT)
    _box(d, 485, 205, 845, 520, CODE_BG, radius=8)
    ref_doc = [
        "orders:",
        "{ _id: 42, customerId: 7, itemIds:[91,92] }",
        "",
        "customers:",
        "{ _id: 7, name: \"Ali\" }",
        "",
        "items:",
        "{ _id: 91, sku:\"KB-1\" }",
    ]
    for i, line in enumerate(ref_doc):
        d.text((500, 220 + i * 35), line, font=f_code, fill=ORANGE if ":" in line else TEXT)

    _box(d, 40, 575, 860, 860, CARD, radius=12)
    _cx(d, "Modeling Rules", 450, 592, f_bold, ACCENT)
    rules = [
        "1) Data frequently read together -> embed.",
        "2) Unbounded growth arrays -> reference.",
        "3) Reused entities across many docs -> reference.",
        "4) Keep document size under 16 MiB limit.",
        "5) Validate with real query patterns and indexes.",
    ]
    for i, r in enumerate(rules):
        d.text((70, 635 + i * 40), r, font=f_sm, fill=SUBTEXT if i % 2 else TEXT)

    img.save(output_path, "PNG")


def generate_indexes(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(34, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_code = _font(14)

    _cx(d, "MongoDB Index Types", 450, 30, f_big, ACCENT)
    _cx(d, "Correct index selection dominates query performance", 450, 76, f_sm, SUBTEXT)

    cards = [
        ("Single/Compound", BLUE, "Most common for filter + sort", "db.orders.createIndex({status:1,createdAt:-1})"),
        ("Multikey", GREEN, "Indexes array values automatically", "db.posts.createIndex({tags:1})"),
        ("Text", ORANGE, "Text search on string fields", "db.articles.createIndex({content:'text'})"),
        ("TTL", PURPLE, "Auto-delete expired documents", "db.sessions.createIndex({expiresAt:1},{expireAfterSeconds:0})"),
        ("Hashed", ACCENT, "Sharding/distribution support", "db.users.createIndex({userId:'hashed'})"),
        ("Wildcard", (30, 150, 160), "Dynamic field patterns", "db.ev.createIndex({'meta.$**':1})"),
    ]

    bw, bh = 400, 236
    for i, (title, color, desc, code) in enumerate(cards):
        col = i % 2
        row = i // 2
        x = 50 + col * 450
        y = 100 + row * 255
        _box(d, x, y, x + bw, y + bh, CARD, radius=12, outline=color, outline_w=2)
        _box(d, x, y, x + bw, y + 44, color, radius=12)
        _box(d, x, y + 30, x + bw, y + 44, color)
        d.text((x + 14, y + 10), title, font=f_bold, fill=WHITE)
        d.text((x + 14, y + 54), desc, font=f_sm, fill=TEXT)
        _box(d, x + 10, y + 110, x + bw - 10, y + bh - 10, CODE_BG, radius=6)
        d.text((x + 18, y + 132), code, font=f_code, fill=GREEN)

    img.save(output_path, "PNG")


def generate_cluster(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(33, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_xs = _font(14)

    _cx(d, "Replica Set + Sharded Cluster", 450, 30, f_big, ACCENT)
    _cx(d, "High availability and horizontal scale together", 450, 76, f_sm, SUBTEXT)

    # Router and config servers
    _box(d, 315, 120, 585, 190, PURPLE, radius=10)
    _cx(d, "mongos routers", 450, 142, f_bold, WHITE)
    _cx(d, "app queries route by shard key", 450, 166, f_xs, WHITE)

    _box(d, 300, 220, 600, 280, CARD2, radius=10, outline=SUBTEXT)
    _cx(d, "Config Servers (metadata)", 450, 242, f_sm, SUBTEXT)

    # Three shards (each as replica set)
    shard_x = [160, 450, 740]
    for i, cx in enumerate(shard_x):
        _box(d, cx - 115, 320, cx + 115, 620, CARD, radius=12, outline=BLUE, outline_w=2)
        _cx(d, f"Shard {i+1}", cx, 336, f_bold, BLUE)

        _box(d, cx - 90, 365, cx + 90, 430, (100, 20, 40), radius=8)
        _cx(d, "Primary", cx, 386, f_sm, WHITE)
        _cx(d, "read+write", cx, 407, f_xs, SUBTEXT)

        _box(d, cx - 95, 455, cx - 5, 515, GREEN, radius=8)
        _cx(d, "Replica", cx - 50, 475, f_xs, WHITE)
        _box(d, cx + 5, 455, cx + 95, 515, GREEN, radius=8)
        _cx(d, "Replica", cx + 50, 475, f_xs, WHITE)

        d.line([(cx, 430), (cx - 50, 455)], fill=GREEN, width=2)
        d.line([(cx, 430), (cx + 50, 455)], fill=GREEN, width=2)

    # Routing arrows
    d.line([(450, 190), (160, 320)], fill=ORANGE, width=2)
    d.line([(450, 190), (450, 320)], fill=ORANGE, width=2)
    d.line([(450, 190), (740, 320)], fill=ORANGE, width=2)

    _box(d, 40, 665, 860, 860, CARD, radius=12)
    _cx(d, "Shard Key Rules", 450, 683, f_bold, ACCENT)
    notes = [
        "Choose high-cardinality key to avoid jumbo chunks.",
        "Avoid monotonic shard keys that hot-spot a single shard.",
        "Use zones when data locality by region is needed.",
        "Balancer redistributes chunks to keep shards even.",
    ]
    for i, n in enumerate(notes):
        d.text((70, 725 + i * 34), f"- {n}", font=f_sm, fill=TEXT if i % 2 == 0 else SUBTEXT)

    img.save(output_path, "PNG")


def generate_aggregation(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(33, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_code = _font(14)

    _cx(d, "Aggregation Pipeline", 450, 30, f_big, ACCENT)
    _cx(d, "Build analytics in stages, push filters early", 450, 76, f_sm, SUBTEXT)

    stages = [
        ("$match", BLUE, "Filter early -> smaller working set"),
        ("$project", PURPLE, "Keep only required fields"),
        ("$group", ORANGE, "Aggregate totals, counts, averages"),
        ("$sort", GREEN, "Sort result, ideally by indexed field"),
        ("$limit", ACCENT, "Cap output and memory usage"),
    ]

    for i, (name, color, desc) in enumerate(stages):
        y = 130 + i * 110
        _box(d, 70, y, 830, y + 82, CARD, radius=10, outline=color, outline_w=2)
        _box(d, 70, y, 205, y + 82, color, radius=10)
        _box(d, 190, y, 205, y + 82, color)
        _cx(d, name, 138, y + 27, f_bold, WHITE)
        d.text((220, y + 25), desc, font=f_sm, fill=TEXT)
        if i < len(stages) - 1:
            _arrow_down(d, 450, y + 82, y + 110)

    _box(d, 70, 700, 830, 855, CODE_BG, radius=10, outline=SUBTEXT)
    sample = [
        "db.orders.aggregate([",
        " { $match: { status: 'paid' } },",
        " { $group: { _id: '$country', total: { $sum: '$amount' } } },",
        " { $sort: { total: -1 } },",
        " { $limit: 5 }",
        "])",
    ]
    for i, line in enumerate(sample):
        d.text((90, 725 + i * 22), line, font=f_code, fill=GREEN)

    img.save(output_path, "PNG")


def generate_all(topic_dir: str):
    assets = os.path.join(topic_dir, "assets")
    os.makedirs(assets, exist_ok=True)
    tasks = [
        ("cover.png", generate_cover),
        ("data_model.png", generate_data_model),
        ("indexes.png", generate_indexes),
        ("cluster.png", generate_cluster),
        ("aggregation.png", generate_aggregation),
    ]
    for filename, func in tasks:
        path = os.path.join(assets, filename)
        func(path)
        print(f"  Generated: {path}")


if __name__ == "__main__":
    generate_all("mongodb")
