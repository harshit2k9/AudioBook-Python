import pytest


def make_pdf(pages_text):
    """Build a minimal valid PDF with one page per entry in pages_text."""
    objects = []
    # 1: Catalog
    objects.append("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    # 2: Pages (filled after we know page ids)
    # We'll build page objects starting at 3.
    page_ids = []
    content_ids = []
    font_id = 3 + 2 * len(pages_text)
    # page objects: 3,5,7,... ; content: 4,6,8,...
    idx = 3
    page_obj_strings = []
    content_obj_strings = []
    for text in pages_text:
        content_id = idx + 1
        page_id = idx
        content = f"BT /F1 12 Tf 100 700 Td ({text}) Tj ET"
        content_obj = f"{content_id} 0 obj\n<< /Length {len(content)} >>\nstream\n{content}\nendstream\nendobj\n"
        page_obj = (
            f"{page_id} 0 obj\n<< /Type /Page /Parent 2 0 R "
            f"/MediaBox [0 0 612 792] /Resources << /Font << /F1 {font_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>\nendobj\n"
        )
        page_obj_strings.append(page_obj)
        content_obj_strings.append(content_obj)
        page_ids.append(page_id)
        content_ids.append(content_id)
        idx += 2

    font_obj = f"{font_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    pages_obj = f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>\nendobj\n"

    # Assemble in id order.
    by_id = {}
    by_id[1] = objects[0]
    by_id[2] = pages_obj
    for i in range(len(pages_text)):
        pid = 3 + 2 * i
        cid = pid + 1
        by_id[pid] = page_obj_strings[i]
        by_id[cid] = content_obj_strings[i]
    by_id[font_id] = font_obj

    max_id = font_id
    offsets = [0] * (max_id + 1)
    pdf = "%PDF-1.4\n"
    for oid in range(1, max_id + 1):
        offsets[oid] = len(pdf)
        pdf += by_id[oid]
    xref_offset = len(pdf)
    pdf += f"xref\n0 {max_id + 1}\n"
    pdf += "0000000000 65535 f \n"
    for oid in range(1, max_id + 1):
        pdf += f"{offsets[oid]:010d} 00000 n \n"
    pdf += f"trailer\n<< /Size {max_id + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"
    return pdf.encode("latin-1")


@pytest.fixture
def make_pdf_fixture(tmp_path):
    def _make(pages_text, name="test.pdf"):
        p = tmp_path / name
        p.write_bytes(make_pdf(pages_text))
        return p

    return _make
