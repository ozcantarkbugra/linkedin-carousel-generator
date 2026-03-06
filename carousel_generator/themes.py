from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Slide dimensions: 1080x1080 (square, LinkedIn carousel standard)
SLIDE_WIDTH = Emu(9144000)   # 10 inches in EMU
SLIDE_HEIGHT = Emu(9144000)  # 10 inches in EMU

# Color palette
COLOR_BG = RGBColor(0x1A, 0x1A, 0x2E)        # Deep navy
COLOR_ACCENT = RGBColor(0xE9, 0x45, 0x60)    # Red-pink accent
COLOR_TEXT = RGBColor(0xEA, 0xEA, 0xEA)      # Off-white
COLOR_SUBTEXT = RGBColor(0xA8, 0xB2, 0xD8)   # Soft blue-grey
COLOR_CARD_BG = RGBColor(0x16, 0x21, 0x3E)   # Slightly lighter navy for cards
COLOR_HIGHLIGHT = RGBColor(0x0F, 0x3A, 0x60) # Mid-blue highlight

# Font sizes
FONT_TITLE = Pt(48)
FONT_SUBTITLE = Pt(32)
FONT_BODY = Pt(26)
FONT_BULLET = Pt(24)
FONT_FOOTER = Pt(16)
FONT_TAG = Pt(18)

# Layout margins (in EMU, 1 inch = 914400 EMU)
MARGIN = int(SLIDE_WIDTH * 0.07)  # 7% margin
