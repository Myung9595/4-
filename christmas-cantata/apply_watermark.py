#!/usr/bin/env python3
"""Lay a faint logo page under every page of the given PDFs (in place).

Usage: python3 apply_watermark.py WATERMARK.pdf score1.pdf [score2.pdf ...]
"""
import sys

from pypdf import PdfReader, PdfWriter, Transformation
from pypdf._page import PageObject


def stamp(wm_path, pdf_path):
    wm = PdfReader(wm_path).pages[0]
    ww, wh = float(wm.mediabox.width), float(wm.mediabox.height)
    reader = PdfReader(pdf_path)
    writer = PdfWriter()
    for page in reader.pages:
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        base = PageObject.create_blank_page(width=w, height=h)
        base.merge_transformed_page(wm, Transformation().scale(w / ww, h / wh))
        base.merge_page(page)          # music drawn on top of the logo
        writer.add_page(base)
    writer.add_metadata({"/Author": "조명환", "/Copyright": "Copyright © MHcScore",
                         "/Subject": "Copyright © MHcScore"})
    with open(pdf_path, "wb") as f:
        writer.write(f)


if __name__ == "__main__":
    wm_file = sys.argv[1]
    for p in sys.argv[2:]:
        stamp(wm_file, p)
        print("watermarked", p)
