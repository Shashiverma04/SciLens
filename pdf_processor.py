import fitz

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(
    stream=pdf_path.read(),
    filetype="pdf"
)

    text = ""

    for page in doc:
        text += page.get_text()

    return text

def extract_pages_from_pdf(pdf_path):

    doc = fitz.open(pdf_path)

    pages = []

    for page_num, page in enumerate(doc):

        pages.append({
            "page": page_num + 1,
            "text": page.get_text()
        })

    return pages