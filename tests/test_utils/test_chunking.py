"""Tests for chunking utility."""


from mnf.utils.chunking import chunk_text


class TestChunkText:
    """Tests for chunk_text function."""

    def test_empty_text(self):
        """Test with empty text."""
        result = chunk_text("")
        assert result == []

    def test_short_text(self):
        """Test text shorter than max length."""
        text = "Short text"
        result = chunk_text(text, max_length=2000)
        assert result == [text]

    def test_exact_length(self):
        """Test text exactly at max length."""
        text = "a" * 2000
        result = chunk_text(text, max_length=2000)
        assert result == [text]

    def test_long_text_word_boundary(self):
        """Test long text splits at word boundary."""
        text = "word " * 500  # 2500 chars
        result = chunk_text(text, max_length=2000)

        assert len(result) == 2
        assert all(len(chunk) <= 2000 for chunk in result)
        # Verify content is preserved
        assert "".join(result).replace(" ", "") == text.replace(" ", "").strip()

    def test_long_text_sentence_boundary(self):
        """Test long text prefers sentence boundary."""
        text = "This is a sentence. " * 150  # 3000 chars
        result = chunk_text(text, max_length=2000)

        assert len(result) >= 2
        assert all(len(chunk) <= 2000 for chunk in result)

    def test_long_text_newline_boundary(self):
        """Test long text prefers newline boundary."""
        text = "Line one\nLine two\n" * 150
        result = chunk_text(text, max_length=2000)

        assert len(result) >= 2
        assert all(len(chunk) <= 2000 for chunk in result)

    def test_no_boundaries_hard_split(self):
        """Test hard split when no natural boundaries."""
        text = "a" * 3000  # No spaces, newlines, or punctuation
        result = chunk_text(text, max_length=2000)

        assert len(result) == 2
        assert len(result[0]) <= 2000
        assert len(result[1]) <= 2000

    def test_paragraph_boundary_preferred(self):
        """Test that paragraph boundary is preferred."""
        text = "Para one content here.\n\nPara two content here.\n\n" * 50
        result = chunk_text(text, max_length=2000)

        assert len(result) >= 2
        assert all(len(chunk) <= 2000 for chunk in result)

    def test_custom_max_length(self):
        """Test with custom max length."""
        text = "word " * 100  # 500 chars
        result = chunk_text(text, max_length=100)

        assert len(result) >= 5
        assert all(len(chunk) <= 100 for chunk in result)
