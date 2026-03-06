"""
MySQL diagram generator using Pillow.
Generates: cover.png, innodb.png, indexes.png, replication.png, optimization.png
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

    _cx(d, "MySQL", 450, 32, f_big, ACCENT)
    _cx(d, "InnoDB, indexing, replication and production basics", 450, 86, f_sm, SUBTEXT)

    layers = [
        (BLUE, "Client / Driver", "App, ORM, mysql client, connection pool"),
        (PURPLE, "SQL Layer", "Parser, optimizer, execution planner"),
        (ACCENT, "InnoDB Engine", "Buffer Pool, redo log, undo log, MVCC"),
        (GREEN, "Memory", "Buffer pool, query cache alternatives, temp memory"),
        (ORANGE, "Durability", "Redo log + binary log + fsync"),
        (CARD, "Disk", "Data pages, index pages, ibdata, binlog files"),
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
    badges = [("ACID", ACCENT), ("InnoDB", BLUE), ("MVCC", GREEN), ("Replication", ORANGE), ("Binlog", PURPLE)]
    for i, (label, color) in enumerate(badges):
        x = 90 + i * 152
        _box(d, x, 790, x + 120, 856, color, radius=8)
        _cx(d, label, x + 60, 812, _font(17, bold=True), WHITE)

    img.save(output_path, "PNG")


def generate_innodb(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(34, bold=True)
    f_bold = _font(21, bold=True)
    f_sm = _font(17)
    f_code = _font(15)

    _cx(d, "InnoDB Write Flow", 450, 30, f_big, ACCENT)
    _cx(d, "Change first in memory and logs, later on data pages", 450, 76, f_sm, SUBTEXT)

    steps = [
        (BLUE, "1. SQL arrives", "UPDATE users SET name='Ali' WHERE id=42"),
        (PURPLE, "2. Buffer Pool", "Page is updated in memory (dirty page)"),
        (ORANGE, "3. Redo Log", "WAL-style safety for crash recovery"),
        (GREEN, "4. Binlog", "Statement/row event for replication"),
        (ACCENT, "5. Flush to disk", "Checkpoint writes dirty pages"),
    ]

    for i, (color, title, desc) in enumerate(steps):
        y = 130 + i * 115
        _box(d, 70, y, 830, y + 86, CARD, radius=10, outline=color, outline_w=2)
        _box(d, 70, y, 98, y + 86, color, radius=10)
        _box(d, 86, y, 98, y + 86, color)
        d.text((118, y + 12), title, font=f_bold, fill=color)
        _box(d, 118, y + 44, 815, y + 76, CODE_BG, radius=6)
        d.text((130, y + 52), desc, font=f_code, fill=GREEN)
        if i < len(steps) - 1:
            _arrow_down(d, 450, y + 86, y + 115)

    _box(d, 70, 735, 830, 845, CARD, radius=10, outline=BLUE)
    _cx(d, "Redo Log = durability, Binlog = replication and PITR", 450, 762, f_bold, BLUE)
    _cx(d, "Both are critical: disable or misconfigure either and production risk rises.", 450, 800, f_sm, TEXT)

    img.save(output_path, "PNG")


def generate_indexes(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(34, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_code = _font(14)

    _cx(d, "MySQL Index Patterns", 450, 30, f_big, ACCENT)
    _cx(d, "Most performance issues are index design issues", 450, 76, f_sm, SUBTEXT)

    cards = [
        ("Primary Key", BLUE, "Clustered index in InnoDB", "PRIMARY KEY (id)"),
        ("Secondary Index", GREEN, "Speeds filtering/sorting", "INDEX idx_email (email)"),
        ("Composite Index", ORANGE, "Leftmost prefix matters", "INDEX idx_a_b_c (a,b,c)"),
        ("Covering Index", PURPLE, "Query served from index only", "INDEX idx_status_created (status,created_at)"),
        ("Unique Index", ACCENT, "Guarantees no duplicate", "UNIQUE INDEX idx_username (username)"),
        ("Anti-pattern", (130, 40, 40), "Function on indexed column", "WHERE DATE(created_at)=..."),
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
        d.text((x + 20, y + 126), code, font=f_code, fill=GREEN)

    img.save(output_path, "PNG")


def generate_replication(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(33, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_xs = _font(14)

    _cx(d, "MySQL Replication", 450, 30, f_big, ACCENT)
    _cx(d, "Primary writes binlog, replicas replay events", 450, 76, f_sm, SUBTEXT)

    _box(d, 50, 120, 850, 490, CARD, radius=12, outline=BLUE, outline_w=2)
    _box(d, 90, 170, 360, 250, (100, 20, 40), radius=10)
    _cx(d, "PRIMARY", 225, 185, f_bold, WHITE)
    _cx(d, "read + write", 225, 218, f_xs, SUBTEXT)
    _cx(d, "binlog", 450, 195, f_xs, ORANGE)
    d.line([(360, 210), (540, 210)], fill=ORANGE, width=3)
    d.polygon([(540, 210), (528, 202), (528, 218)], fill=ORANGE)

    for i, label in enumerate(["REPLICA 1", "REPLICA 2"]):
        rx = 620 + i * 0
        ry = 150 + i * 150
        _box(d, rx, ry, 810, ry + 80, BLUE, radius=10)
        _cx(d, label, 715, ry + 16, f_bold, WHITE)
        _cx(d, "read only", 715, ry + 46, f_xs, SUBTEXT)
        d.line([(540, 210), (620, ry + 40)], fill=GREEN, width=2)

    _box(d, 90, 300, 360, 400, CARD2, radius=10, outline=PURPLE)
    _cx(d, "Semi-sync option", 225, 315, f_sm, PURPLE)
    _cx(d, "wait for 1 replica ack", 225, 346, f_xs, TEXT)
    _cx(d, "better safety, slightly higher latency", 225, 370, f_xs, SUBTEXT)

    _box(d, 50, 525, 850, 850, CARD, radius=12)
    _cx(d, "Topology Choices", 450, 540, f_bold, ACCENT)

    rows = [
        ("Async replication", "Fastest writes", "Replica lag possible"),
        ("Semi-sync", "Lower data loss risk", "Commit latency higher"),
        ("Group Replication", "Built-in HA quorum", "Operationally more complex"),
        ("Read/write split", "Scales read traffic", "Needs app/router discipline"),
        ("GTID enabled", "Safer failover", "Must be standard in production"),
    ]
    for i, (a, b, c) in enumerate(rows):
        y = 585 + i * 50
        if i % 2 == 0:
            _box(d, 70, y - 4, 830, y + 36, (22, 32, 58), radius=4)
        d.text((90, y + 8), a, font=f_xs, fill=SUBTEXT)
        d.text((320, y + 8), b, font=f_xs, fill=GREEN)
        d.text((560, y + 8), c, font=f_xs, fill=ORANGE)

    img.save(output_path, "PNG")


def generate_optimization(output_path: str):
    img, d = _canvas(900, 900)
    f_big = _font(33, bold=True)
    f_bold = _font(20, bold=True)
    f_sm = _font(16)
    f_code = _font(14)

    _cx(d, "MySQL Performance Checklist", 450, 30, f_big, ACCENT)
    _cx(d, "Fast wins for most production bottlenecks", 450, 75, f_sm, SUBTEXT)

    checks = [
        ("Use EXPLAIN ANALYZE", "Detect full scan / wrong join order", BLUE),
        ("Tune buffer pool", "innodb_buffer_pool_size ~ 60-70% RAM", GREEN),
        ("Avoid SELECT *", "Read only needed columns", ORANGE),
        ("Add right composite index", "Align with WHERE + ORDER BY", PURPLE),
        ("Cap connection count", "Pool with app/proxy", ACCENT),
        ("Watch slow query log", "Top N offenders first", (30, 150, 160)),
    ]

    for i, (title, line, color) in enumerate(checks):
        col = i % 2
        row = i // 2
        x = 55 + col * 420
        y = 110 + row * 235
        _box(d, x, y, x + 390, y + 210, CARD, radius=12, outline=color, outline_w=2)
        _box(d, x, y, x + 390, y + 42, color, radius=12)
        _box(d, x, y + 30, x + 390, y + 42, color)
        d.text((x + 12, y + 10), title, font=f_bold, fill=WHITE)
        d.text((x + 12, y + 58), line, font=f_sm, fill=TEXT)
        _box(d, x + 10, y + 108, x + 380, y + 196, CODE_BG, radius=6)
        tip = {
            "Use EXPLAIN ANALYZE": "EXPLAIN ANALYZE SELECT ...",
            "Tune buffer pool": "SHOW VARIABLES LIKE 'innodb_buffer_pool_size';",
            "Avoid SELECT *": "SELECT id,name FROM users WHERE ...",
            "Add right composite index": "INDEX idx_status_created (status, created_at)",
            "Cap connection count": "max_connections + connection pool",
            "Watch slow query log": "long_query_time=0.5, analyze daily",
        }[title]
        d.text((x + 18, y + 140), tip, font=f_code, fill=GREEN)

    img.save(output_path, "PNG")


def generate_all(topic_dir: str):
    assets = os.path.join(topic_dir, "assets")
    os.makedirs(assets, exist_ok=True)
    tasks = [
        ("cover.png", generate_cover),
        ("innodb.png", generate_innodb),
        ("indexes.png", generate_indexes),
        ("replication.png", generate_replication),
        ("optimization.png", generate_optimization),
    ]
    for filename, func in tasks:
        path = os.path.join(assets, filename)
        func(path)
        print(f"  Generated: {path}")


if __name__ == "__main__":
    generate_all("mysql")
