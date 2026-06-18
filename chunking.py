def chunk_text(text, chunk_size=10000):

    paragraphs = text.split("\n")

    chunks = []
    current_chunk = ""

    for para in paragraphs:

        if len(current_chunk) + len(para) < chunk_size:
            current_chunk += para + "\n"

        else:
            chunks.append(current_chunk)
            current_chunk = para + "\n"

    if current_chunk:
        chunks.append(current_chunk)

    return chunks

def chunk_pages(
    pages,
    chunk_size=3000
):

    chunks = []

    for page in pages:

        text = page["text"]

        for i in range(
            0,
            len(text),
            chunk_size
        ):

            chunks.append({
                "text": text[i:i+chunk_size],
                "page": page["page"]
            })

    return chunks