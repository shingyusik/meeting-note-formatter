"""Text chunking utilities for Notion API limits."""


def chunk_text(text: str, max_length: int = 2000) -> list[str]:
    """
    Split text into chunks that don't exceed max_length.

    Tries to split at natural boundaries (newlines, sentences, words)
    to maintain readability.

    Args:
        text: Text to split
        max_length: Maximum length per chunk (default: 2000 for Notion API)

    Returns:
        List of text chunks, each <= max_length characters
    """
    if not text:
        return []

    if len(text) <= max_length:
        return [text]

    chunks: list[str] = []
    remaining = text

    while remaining:
        if len(remaining) <= max_length:
            chunks.append(remaining)
            break

        # Try to find a good break point
        chunk = remaining[:max_length]

        # Priority 1: Break at paragraph (double newline)
        break_point = chunk.rfind("\n\n")

        # Priority 2: Break at single newline
        if break_point == -1 or break_point < max_length // 2:
            break_point = chunk.rfind("\n")

        # Priority 3: Break at sentence end
        if break_point == -1 or break_point < max_length // 2:
            for delim in [". ", "! ", "? "]:
                pos = chunk.rfind(delim)
                if pos > max_length // 2:
                    break_point = pos + len(delim) - 1
                    break

        # Priority 4: Break at word boundary (space)
        if break_point == -1 or break_point < max_length // 2:
            break_point = chunk.rfind(" ")

        # Fallback: Hard break at max_length
        if break_point == -1 or break_point < max_length // 4:
            break_point = max_length - 1

        # Add chunk and continue
        chunks.append(remaining[: break_point + 1].rstrip())
        remaining = remaining[break_point + 1 :].lstrip()

    return [c for c in chunks if c]  # Filter out empty chunks
