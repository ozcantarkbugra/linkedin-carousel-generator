"""
Parse markdown files into structured slide data.

Markdown format:
---
title: Topic Title
subtitle: LinkedIn Carousel
topic: topic_name
---

## Slide 1: cover
**Başlık:** Main Title
**Alt başlık:** Subtitle text

## Slide 2: content
**Başlık:** Slide Title
**İçerik:**
- Bullet point 1
- Bullet point 2

## Slide 3: bilingual
**Başlık:** Slide Title
**EN:** English technical term explanation
**TR:** Türkçe açıklama

## Slide N: closing
**Başlık:** Closing Title
**Mesaj:** Closing message text
**CTA:** Call to action text
"""

import re


def parse_content_file(filepath: str) -> tuple[dict, list[dict]]:
    """Parse a markdown content file. Returns (metadata, slides)."""
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    metadata = _parse_frontmatter(text)
    slides = _parse_slides(text)
    return metadata, slides


def _parse_frontmatter(text: str) -> dict:
    meta = {}
    match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if match:
        for line in match.group(1).splitlines():
            if ":" in line:
                key, _, value = line.partition(":")
                meta[key.strip()] = value.strip()
    return meta


def _parse_slides(text: str) -> list[dict]:
    # Remove frontmatter
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)

    # Split by ## Slide headers
    sections = re.split(r"\n## Slide \d+:", text)
    slides = []

    for section in sections:
        if not section.strip():
            continue

        slide = {}
        lines = section.strip().splitlines()

        # First line is the slide type (after the colon in "## Slide N: type")
        slide_type_line = lines[0].strip().lower() if lines else ""
        slide["type"] = slide_type_line if slide_type_line else "content"

        remaining = "\n".join(lines[1:])

        # Extract fields
        slide["title"] = _extract_field(remaining, "Başlık")
        slide["subtitle"] = _extract_field(remaining, "Alt başlık")
        slide["en"] = _extract_field(remaining, "EN")
        slide["tr"] = _extract_field(remaining, "TR")
        slide["message"] = _extract_field(remaining, "Mesaj")
        slide["cta"] = _extract_field(remaining, "CTA")
        slide["tag"] = _extract_field(remaining, "Etiket")
        slide["icon"] = _extract_field(remaining, "İkon")
        slide["image"] = _extract_field(remaining, "Görsel")
        slide["bullets"] = _extract_bullets(remaining)

        slides.append(slide)

    return slides


def _extract_field(text: str, field: str) -> str:
    """Extract **Field:** value from text. Returns empty string if not found."""
    pattern = rf"\*\*{re.escape(field)}:\*\*\s*(.+?)(?=\n\*\*|\n-\s|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""


def _extract_bullets(text: str) -> list[str]:
    """Extract bullet points (lines starting with - or *)."""
    bullets = []
    # Find the İçerik section first
    content_match = re.search(r"\*\*İçerik:\*\*\n(.*?)(?=\n\*\*|\Z)", text, re.DOTALL)
    source = content_match.group(1) if content_match else text

    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith("- ") or stripped.startswith("* "):
            bullets.append(stripped[2:].strip())

    return bullets
