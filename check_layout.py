"""Measure the unrotated, single-line text runs in a Sentinel PDF."""
from reportlab.pdfbase.pdfmetrics import getAscentDescent, stringWidth


def verify_page(page):
    boxes = []
    if list(page.mediabox) != [0, 0, 612, 792] or page.rotation:
        raise ValueError("Unexpected paper geometry")

    def measure(text, cm, tm, font, size):
        value = text.rstrip("\r\n")
        if not value.strip():
            return
        if size < 10 or cm != [1, 0, 0, 1, 0, 0] or tm[:4] != [1, 0, 0, 1]:
            raise ValueError("Small or transformed text")
        face = str(font["/BaseFont"]).lstrip("/")
        up, down = getAscentDescent(face, size)
        x, y = tm[4:]
        right, top, bottom = x + stringWidth(value, face, size), y + up, y + down
        if x < 36 or right > 576 or bottom < 36 or top > 762:
            raise ValueError("Text outside print area")
        for left, low, end, high in boxes:
            if x < end and right > left and bottom < high and top > low:
                raise ValueError("Overlapping text runs")
        boxes.append((x, bottom, right, top))

    page.extract_text(visitor_text=measure)
    if len(boxes) < 20:
        raise ValueError("Too few report labels")
