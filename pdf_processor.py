import fitz

def extract_pages_from_pdf(pdf_path):

    doc = fitz.open(pdf_path)

    pages = []

    for page_num, page in enumerate(doc):

        pages.append({
            "page": page_num + 1,
            "text": page.get_text()
        })

    return pages