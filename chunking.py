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