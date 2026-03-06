"""
Core carousel generator. Converts slide data into a PPTX file.
Each slide type has its own layout function.
"""

import os
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from .themes import (
    SLIDE_WIDTH, SLIDE_HEIGHT, MARGIN,
    COLOR_BG, COLOR_ACCENT, COLOR_TEXT, COLOR_SUBTEXT,
    COLOR_CARD_BG, COLOR_HIGHLIGHT,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BULLET, FONT_FOOTER, FONT_TAG,
)


def create_carousel(slides_data: list[dict], output_path: str, metadata: dict = None) -> str:
    """
    Generate a PPTX carousel file from slide data.
    Returns the path to the saved .pptx file.
    """
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    # Use blank layout (index 6) for full control
    blank_layout = prs.slide_layouts[6]

    topic = (metadata or {}).get("topic", "carousel")
    total = len(slides_data)
    # Assets folder: {topic}/assets/
    assets_dir = os.path.join(topic, "assets")

    for i, slide_data in enumerate(slides_data):
        slide = prs.slides.add_slide(blank_layout)
        _set_background(slide, COLOR_BG)
        # Resolve image path relative to assets folder
        if slide_data.get("image"):
            img_name = slide_data["image"]
            img_path = os.path.join(assets_dir, img_name)
            slide_data = dict(slide_data, _image_path=img_path if os.path.exists(img_path) else None)

        slide_type = slide_data.get("type", "content")

        if slide_type == "cover":
            _render_cover(slide, slide_data, topic)
        elif slide_type == "bilingual":
            _render_bilingual(slide, slide_data)
        elif slide_type == "closing":
            _render_closing(slide, slide_data, topic)
        elif slide_type == "thankyou":
            _render_thankyou(slide, slide_data)
        elif slide_type == "image":
            _render_image_full(slide, slide_data)
        elif slide_type == "bullets":
            _render_bullets(slide, slide_data)
        else:
            _render_content(slide, slide_data)

        # Slide number footer (skip on cover)
        if slide_type != "cover":
            _add_footer(slide, i + 1, total, topic)

    if not output_path.endswith(".pptx"):
        output_path += ".pptx"

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    prs.save(output_path)
    print(f"  Saved PPTX: {output_path}")
    return output_path


def export_to_pdf(pptx_path: str, pdf_path: str = None) -> "str | None":
    """
    Export PPTX to PDF using Windows PowerPoint COM automation.
    Returns pdf_path on success, None if PowerPoint is not available.
    """
    if pdf_path is None:
        pdf_path = pptx_path.replace(".pptx", ".pdf")

    pdf_path = os.path.abspath(pdf_path)
    pptx_path = os.path.abspath(pptx_path)

    try:
        import comtypes.client
        powerpoint = comtypes.client.CreateObject("Powerpoint.Application")
        powerpoint.Visible = 1
        deck = powerpoint.Presentations.Open(pptx_path)
        deck.SaveAs(pdf_path, 32)  # 32 = ppSaveAsPDF
        deck.Close()
        powerpoint.Quit()
        print(f"  Saved PDF:  {pdf_path}")
        return pdf_path
    except Exception as e:
        print(f"\n  [!] PDF export failed: {e}")
        print(f"  To create PDF manually:")
        print(f"    1. Open {pptx_path} in PowerPoint")
        print(f"    2. File > Save As > PDF")
        return None


# ---------------------------------------------------------------------------
# Slide rendering helpers
# ---------------------------------------------------------------------------

def _set_background(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_text_box(slide, text: str, left, top, width, height,
                  font_size=None, bold=False, color=None,
                  align=PP_ALIGN.LEFT, word_wrap=True) -> object:
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = word_wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = font_size or FONT_BODY
    run.font.bold = bold
    run.font.color.rgb = color or COLOR_TEXT
    return txBox


def _add_multiline_text_box(slide, lines: list[tuple], left, top, width, height,
                             word_wrap=True) -> object:
    """
    lines: list of (text, font_size, bold, color, align)
    Each tuple is a paragraph.
    """
    from pptx.util import Pt
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = word_wrap

    for idx, (text, font_size, bold, color, align) in enumerate(lines):
        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(2)
        run = p.add_run()
        run.text = text
        run.font.size = font_size
        run.font.bold = bold
        run.font.color.rgb = color

    return txBox


def _add_image(slide, img_path: str, left, top, width, height):
    """Add a PNG/JPG image to slide, maintaining aspect ratio within given bounds."""
    try:
        from PIL import Image as PILImage
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        # Scale to fit within bounds while preserving aspect ratio
        scale = min(width / iw, height / ih)
        dw = int(iw * scale)
        dh = int(ih * scale)
        # Center within bounds
        offset_x = (width - dw) // 2
        offset_y = (height - dh) // 2
        slide.shapes.add_picture(img_path, left + offset_x, top + offset_y, dw, dh)
    except Exception:
        # If image fails, add a placeholder rect
        _add_rect(slide, left, top, width, height, COLOR_CARD_BG)


def _add_rect(slide, left, top, width, height, fill_color: RGBColor, line_color: RGBColor = None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
    else:
        shape.line.fill.background()
    return shape


def _render_cover(slide, data: dict, topic: str):
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN

    img_path = data.get("_image_path")
    has_image = bool(img_path)

    # Accent bar at top
    _add_rect(slide, 0, 0, sw, Emu(int(sh * 0.012)), COLOR_ACCENT)

    if has_image:
        # Layout: text left 50%, image right 45%
        text_w = Emu(int(sw * 0.50))
        img_left = m + text_w + Emu(int(sw * 0.02))
        img_w = sw - img_left - m
        _add_image(slide, img_path, img_left, Emu(int(sh * 0.10)), img_w, Emu(int(sh * 0.78)))

        # Topic tag
        tag_w = Emu(int(sw * 0.38))
        tag_h = Emu(int(sh * 0.07))
        _add_rect(slide, m, Emu(int(sh * 0.10)), tag_w, tag_h, COLOR_ACCENT)
        _add_text_box(slide, f"#{topic.upper()}", m + Emu(30000), Emu(int(sh * 0.11)),
                      tag_w, tag_h, font_size=FONT_TAG, bold=True, color=COLOR_TEXT)

        # Title
        _add_text_box(slide, data.get("title", ""), m, Emu(int(sh * 0.24)),
                      text_w, Emu(int(sh * 0.32)),
                      font_size=FONT_TITLE, bold=True, color=COLOR_TEXT)
        # Subtitle
        _add_text_box(slide, data.get("subtitle", ""), m, Emu(int(sh * 0.58)),
                      text_w, Emu(int(sh * 0.22)),
                      font_size=Pt(20), color=COLOR_SUBTEXT, word_wrap=True)
    else:
        # No image: centered layout
        tag_w = Emu(int(sw * 0.45))
        tag_h = Emu(int(sh * 0.07))
        _add_rect(slide, m, Emu(int(sh * 0.10)), tag_w, tag_h, COLOR_ACCENT)
        _add_text_box(slide, f"#{topic.upper()}", m + Emu(40000), Emu(int(sh * 0.11)),
                      tag_w, tag_h, font_size=FONT_TAG, bold=True, color=COLOR_TEXT)

        icon = data.get("icon", "")
        if icon:
            _add_text_box(slide, icon, sw - m - Emu(int(sw * 0.18)), Emu(int(sh * 0.08)),
                          Emu(int(sw * 0.18)), Emu(int(sh * 0.18)),
                          font_size=Pt(64), align=PP_ALIGN.CENTER)

        title_top = Emu(int(sh * 0.28))
        title_h = Emu(int(sh * 0.28))
        _add_text_box(slide, data.get("title", ""), m, title_top,
                      sw - 2 * m, title_h,
                      font_size=FONT_TITLE, bold=True, color=COLOR_TEXT)

        sub_top = title_top + title_h + Emu(int(sh * 0.02))
        _add_text_box(slide, data.get("subtitle", ""), m, sub_top,
                      sw - 2 * m, Emu(int(sh * 0.18)),
                      font_size=Pt(18), color=COLOR_SUBTEXT, word_wrap=True)

    # Bottom accent line
    _add_rect(slide, 0, sh - Emu(int(sh * 0.012)), sw, Emu(int(sh * 0.012)), COLOR_ACCENT)


def _render_content(slide, data: dict):
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN

    img_path = data.get("_image_path")
    has_image = bool(img_path)

    # Full width — no image support (use 'image' slide type for diagrams)
    text_w = sw - 2 * m

    # Title region
    title_top = Emu(int(sh * 0.07))
    title_h = Emu(int(sh * 0.13))
    body_top = title_top + title_h + Emu(int(sh * 0.02))
    footer_reserve = Emu(int(sh * 0.11))
    body_h = sh - body_top - footer_reserve

    # Icon (top-right corner)
    icon = data.get("icon", "")
    if icon:
        icon_w = Emu(int(sw * 0.13))
        _add_text_box(slide, icon, sw - m - icon_w, title_top,
                      icon_w, title_h,
                      font_size=Pt(44), align=PP_ALIGN.CENTER)

    # Title accent bar
    _add_rect(slide, m, title_top + Emu(int(title_h * 0.1)), Emu(int(sw * 0.008)), Emu(int(title_h * 0.8)), COLOR_ACCENT)

    icon_reserve = Emu(int(sw * 0.15)) if icon else Emu(0)
    title_max_w = text_w - Emu(int(sw * 0.025)) - icon_reserve
    _add_text_box(slide, data.get("title", ""),
                  m + Emu(int(sw * 0.025)), title_top,
                  title_max_w, title_h,
                  font_size=FONT_SUBTITLE, bold=True, color=COLOR_TEXT)

    # Body content area
    bullets = data.get("bullets", [])
    if bullets:
        _render_bullet_list(slide, bullets, m, body_top, text_w, body_h)
    elif data.get("message"):
        _add_text_box(slide, data.get("message", ""), m, body_top,
                      text_w, body_h,
                      font_size=FONT_BODY, color=COLOR_TEXT, word_wrap=True)


def _render_bullets(slide, data: dict):
    _render_content(slide, data)


def _render_image_full(slide, data: dict):
    """Full-slide image with small title caption at bottom."""
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN

    img_path = data.get("_image_path")

    # Title bar at top
    title_h = Emu(int(sh * 0.11))
    _add_rect(slide, 0, 0, sw, title_h, COLOR_CARD_BG)
    _add_rect(slide, 0, title_h - Emu(int(sh * 0.006)), sw, Emu(int(sh * 0.006)), COLOR_ACCENT)
    _add_text_box(slide, data.get("title", ""),
                  m, Emu(int(title_h * 0.15)), sw - 2 * m, Emu(int(title_h * 0.75)),
                  font_size=Pt(26), bold=True, color=COLOR_TEXT)

    # Image fills remaining space above footer
    footer_reserve = Emu(int(sh * 0.09))
    img_top = title_h + Emu(int(sh * 0.01))
    img_h = sh - img_top - footer_reserve

    if img_path:
        _add_image(slide, img_path, m, img_top, sw - 2 * m, img_h)
    else:
        _add_rect(slide, m, img_top, sw - m, img_top + img_h, COLOR_CARD_BG)


def _render_bullet_list(slide, bullets: list[str], left, top, width, height):
    from pptx.util import Pt
    from pptx.oxml.ns import qn
    from lxml import etree

    # Auto-scale font: fewer bullets = bigger font, more bullets = smaller
    count = len(bullets)
    if count <= 4:
        bullet_font = Pt(22)
        spacing = Pt(10)
    elif count <= 6:
        bullet_font = Pt(20)
        spacing = Pt(7)
    else:
        bullet_font = Pt(17)
        spacing = Pt(4)

    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True

    for idx, bullet in enumerate(bullets):
        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_before = spacing

        dot_run = p.add_run()
        dot_run.text = "• "
        dot_run.font.size = bullet_font
        dot_run.font.bold = True
        dot_run.font.color.rgb = COLOR_ACCENT

        text_run = p.add_run()
        text_run.text = bullet
        text_run.font.size = bullet_font
        text_run.font.color.rgb = COLOR_TEXT


def _render_bilingual(slide, data: dict):
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN

    img_path = data.get("_image_path")
    has_image = bool(img_path)

    # Icon (top-right corner, only if no image)
    icon = data.get("icon", "")
    title_top = Emu(int(sh * 0.07))
    title_h = Emu(int(sh * 0.12))

    if icon and not has_image:
        icon_w = Emu(int(sw * 0.13))
        _add_text_box(slide, icon, sw - m - icon_w, title_top,
                      icon_w, title_h,
                      font_size=Pt(44), align=PP_ALIGN.CENTER)

    # Title accent bar
    _add_rect(slide, m, title_top + Emu(int(title_h * 0.1)), Emu(int(sw * 0.008)), Emu(int(title_h * 0.8)), COLOR_ACCENT)

    # Title — reduced font so cards get more space
    title_max_w = sw - 2 * m - (Emu(int(sw * 0.15)) if (icon and not has_image) else 0)
    _add_text_box(slide, data.get("title", ""),
                  m + Emu(int(sw * 0.025)), title_top,
                  title_max_w, title_h,
                  font_size=Pt(26), bold=True, color=COLOR_TEXT)

    # Cards: full width, maximize vertical space
    card_top = title_top + title_h + Emu(int(sh * 0.025))
    footer_reserve = Emu(int(sh * 0.10))
    gap = Emu(int(sh * 0.02))
    available_h = sh - card_top - footer_reserve
    card_h = (available_h - gap) // 2
    card_w = sw - 2 * m
    label_w = Emu(int(sw * 0.10))
    inner_pad = Emu(30000)
    body_font = Pt(18)

    # EN card
    _add_rect(slide, m, card_top, card_w, card_h, COLOR_CARD_BG)
    _add_rect(slide, m, card_top, label_w, card_h, COLOR_ACCENT)
    _add_text_box(slide, "EN", m + Emu(8000), card_top + Emu(int(card_h * 0.38)),
                  label_w, Emu(int(card_h * 0.35)),
                  font_size=FONT_TAG, bold=True, color=COLOR_TEXT, align=PP_ALIGN.CENTER)
    _add_text_box(slide, data.get("en", ""),
                  m + label_w + inner_pad, card_top + Emu(int(card_h * 0.07)),
                  card_w - label_w - inner_pad * 2, card_h - Emu(int(card_h * 0.14)),
                  font_size=body_font, color=COLOR_TEXT, word_wrap=True)

    # TR card
    tr_top = card_top + card_h + gap
    _add_rect(slide, m, tr_top, card_w, card_h, COLOR_HIGHLIGHT)
    _add_rect(slide, m, tr_top, label_w, card_h, COLOR_SUBTEXT)
    _add_text_box(slide, "TR", m + Emu(8000), tr_top + Emu(int(card_h * 0.38)),
                  label_w, Emu(int(card_h * 0.35)),
                  font_size=FONT_TAG, bold=True, color=COLOR_BG, align=PP_ALIGN.CENTER)
    _add_text_box(slide, data.get("tr", ""),
                  m + label_w + inner_pad, tr_top + Emu(int(card_h * 0.07)),
                  card_w - label_w - inner_pad * 2, card_h - Emu(int(card_h * 0.14)),
                  font_size=body_font, color=COLOR_TEXT, word_wrap=True)


def _render_thankyou(slide, data: dict):
    """Thanks for reading — author card with LinkedIn info."""
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN

    # Top accent bar
    _add_rect(slide, 0, 0, sw, Emu(int(sh * 0.012)), COLOR_ACCENT)
    # Bottom accent bar
    _add_rect(slide, 0, sh - Emu(int(sh * 0.012)), sw, Emu(int(sh * 0.012)), COLOR_ACCENT)

    # "Thanks for reading" — title at top
    _add_text_box(slide, "Thanks for reading \U0001f64f",
                  m, Emu(int(sh * 0.08)),
                  sw - 2 * m, Emu(int(sh * 0.14)),
                  font_size=Pt(42), bold=True, color=COLOR_TEXT, align=PP_ALIGN.CENTER)

    # Thin divider line below title
    divider_w = Emu(int(sw * 0.60))
    divider_h = Emu(int(sh * 0.004))
    _add_rect(slide, (sw - divider_w) // 2, Emu(int(sh * 0.24)), divider_w, divider_h, COLOR_ACCENT)

    # Name — centered
    _add_text_box(slide, "Tarık Buğra Özcan",
                  m, Emu(int(sh * 0.30)),
                  sw - 2 * m, Emu(int(sh * 0.13)),
                  font_size=Pt(38), bold=True, color=COLOR_ACCENT, align=PP_ALIGN.CENTER)

    # Job title — centered
    _add_text_box(slide, "Full Stack Developer",
                  m, Emu(int(sh * 0.43)),
                  sw - 2 * m, Emu(int(sh * 0.09)),
                  font_size=Pt(24), color=COLOR_SUBTEXT, align=PP_ALIGN.CENTER)

    # Thin divider line above LinkedIn
    _add_rect(slide, (sw - divider_w) // 2, Emu(int(sh * 0.54)), divider_w, divider_h, COLOR_ACCENT)

    # LinkedIn label
    _add_text_box(slide, "LinkedIn",
                  m, Emu(int(sh * 0.57)),
                  sw - 2 * m, Emu(int(sh * 0.07)),
                  font_size=Pt(16), bold=True, color=COLOR_SUBTEXT, align=PP_ALIGN.CENTER)

    # LinkedIn URL
    _add_text_box(slide, "linkedin.com/in/ozcantarkbugra",
                  m, Emu(int(sh * 0.64)),
                  sw - 2 * m, Emu(int(sh * 0.10)),
                  font_size=Pt(26), bold=True, color=COLOR_ACCENT, align=PP_ALIGN.CENTER)


def _render_closing(slide, data: dict, topic: str):
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN

    # Full accent strip at top
    _add_rect(slide, 0, 0, sw, Emu(int(sh * 0.015)), COLOR_ACCENT)

    # Icon (centered, upper area)
    icon = data.get("icon", "")
    if icon:
        _add_text_box(slide, icon, (sw - Emu(int(sw * 0.2))) // 2, Emu(int(sh * 0.08)),
                      Emu(int(sw * 0.2)), Emu(int(sh * 0.14)),
                      font_size=Pt(64), align=PP_ALIGN.CENTER)

    # Title
    title_top = Emu(int(sh * 0.24)) if icon else Emu(int(sh * 0.15))
    _add_text_box(slide, data.get("title", ""), m, title_top,
                  sw - 2 * m, Emu(int(sh * 0.15)),
                  font_size=FONT_TITLE, bold=True, color=COLOR_ACCENT, align=PP_ALIGN.CENTER)

    # Message — contained above bottom accent
    msg_top = title_top + Emu(int(sh * 0.16))
    msg_h = sh - msg_top - Emu(int(sh * 0.08))
    _add_text_box(slide, data.get("message", ""), m, msg_top,
                  sw - 2 * m, msg_h,
                  font_size=Pt(22), color=COLOR_TEXT, align=PP_ALIGN.CENTER, word_wrap=True)

    # Bottom accent
    _add_rect(slide, 0, sh - Emu(int(sh * 0.015)), sw, Emu(int(sh * 0.015)), COLOR_ACCENT)


def _add_footer(slide, current: int, total: int, topic: str):
    sw, sh = SLIDE_WIDTH, SLIDE_HEIGHT
    m = MARGIN
    footer_h = Emu(int(sh * 0.055))
    footer_top = sh - footer_h - Emu(int(sh * 0.02))

    # Topic name (left)
    _add_text_box(slide, f"#{topic.upper()}", m, footer_top,
                  Emu(int(sw * 0.4)), footer_h,
                  font_size=FONT_FOOTER, color=COLOR_ACCENT)

    # Slide number (center)
    _add_text_box(slide, f"{current}/{total}", (sw - Emu(int(sw * 0.12))) // 2, footer_top,
                  Emu(int(sw * 0.12)), footer_h,
                  font_size=FONT_FOOTER, color=COLOR_SUBTEXT, align=PP_ALIGN.CENTER)

    # Author watermark (right)
    _add_text_box(slide, "ozcantarkbugra", sw - m - Emu(int(sw * 0.28)), footer_top,
                  Emu(int(sw * 0.28)), footer_h,
                  font_size=FONT_FOOTER, color=RGBColor(0x60, 0x70, 0x90), align=PP_ALIGN.RIGHT)
