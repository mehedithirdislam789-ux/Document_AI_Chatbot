def chunk_pages(
    pages,
    size=350,
    overlap=60
):

    if not 0 <= overlap < size:
        raise ValueError("Invalid chunk settings.")

    for page, text in pages:

        words = text.split()

        for start in range(
            0,
            len(words),
            size - overlap
        ):

            yield {
                "page": page,
                "text": " ".join(
                    words[start:start + size]
                )
            }

            if start + size >= len(words):
                break