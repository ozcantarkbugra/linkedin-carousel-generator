"""
LinkedIn Carousel PDF Generator
Usage:
  python main.py --topic redis
  python main.py --input redis/content/redis.md --output redis/output/redis_carousel
"""

import argparse
import os
import sys

from carousel_generator import create_carousel, export_to_pdf, parse_content_file


def _generate_diagrams(topic: str):
    """Run the topic-specific diagram generator if one exists."""
    generators = {
        "redis":      "carousel_generator.diagram_generator",
        "postgresql": "carousel_generator.postgresql_diagrams",
        "mysql":      "carousel_generator.mysql_diagrams",
        "mongodb":    "carousel_generator.mongodb_diagrams",
    }
    module_name = generators.get(topic)
    if not module_name:
        return
    try:
        import importlib
        mod = importlib.import_module(module_name)
        print(f"\nGenerating diagrams for '{topic}'...")
        mod.generate_all(topic)
    except Exception as e:
        print(f"  [!] Diagram generation failed: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert markdown content to a LinkedIn carousel PPTX/PDF."
    )
    parser.add_argument(
        "--topic", "-t", default=None,
        help="Topic name (e.g. redis). Uses {topic}/content/{topic}.md automatically."
    )
    parser.add_argument(
        "--input", "-i", default=None,
        help="Path to the markdown content file. Overrides --topic."
    )
    parser.add_argument(
        "--output", "-o", default=None,
        help="Output path without extension. Defaults to {topic}/output/{topic}_carousel"
    )
    parser.add_argument(
        "--no-pdf", action="store_true",
        help="Skip PDF export (only generate PPTX)"
    )
    args = parser.parse_args()

    if not args.topic and not args.input:
        print("[ERROR] Provide --topic or --input")
        sys.exit(1)

    if args.input:
        input_path = args.input
    else:
        input_path = os.path.join(args.topic, "content", f"{args.topic}.md")

    if not os.path.exists(input_path):
        print(f"[ERROR] Input file not found: {input_path}")
        sys.exit(1)

    print(f"\nParsing: {input_path}")
    metadata, slides = parse_content_file(input_path)
    topic = metadata.get("topic", args.topic or "carousel")
    print(f"  Topic:  {topic}")
    print(f"  Slides: {len(slides)}")

    if args.output:
        output_base = args.output
    else:
        output_base = os.path.join(topic, "output", f"{topic}_carousel")
    pptx_path = output_base if output_base.endswith(".pptx") else output_base + ".pptx"

    # Generate diagrams for the topic if a generator exists
    _generate_diagrams(topic)

    print(f"\nGenerating carousel...")
    pptx_path = create_carousel(slides, pptx_path, metadata=metadata)

    if not args.no_pdf:
        print(f"\nExporting to PDF...")
        pdf_path = export_to_pdf(pptx_path)
        if pdf_path:
            print(f"\nDone! Upload this file to LinkedIn as a Document post:")
            print(f"  {pdf_path}")
        else:
            print(f"\nDone! Open the PPTX in PowerPoint and save as PDF:")
            print(f"  {pptx_path}")
    else:
        print(f"\nDone!")
        print(f"  {pptx_path}")


if __name__ == "__main__":
    main()
