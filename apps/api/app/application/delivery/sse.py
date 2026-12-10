def answer_delta_chunks(text: str, *, max_chars: int = 64) -> tuple[str, ...]:
    """Split permitted Delivery text losslessly into bounded paragraph frames."""
    if max_chars < 1:
        raise ValueError("answer delta size must be positive")
    if not text:
        return (text,)
    chunks: list[str] = []
    for paragraph in text.splitlines(keepends=True):
        while len(paragraph) > max_chars:
            chunks.append(paragraph[:max_chars])
            paragraph = paragraph[max_chars:]
        if paragraph:
            chunks.append(paragraph)
    return tuple(chunks) or (text,)
