from audiobook.clean import chunk_text, clean_text


def test_clean_text_normalizes():
    text = "Hello-\nworld\n\nfoo   bar"
    assert clean_text(text) == "Helloworld foo bar"


def test_chunk_text_small():
    assert chunk_text("short text", 100) == ["short text"]


def test_chunk_text_splits():
    text = "Sentence one. Sentence two. Sentence three."
    chunks = chunk_text(text, 20)
    assert all(len(c) <= 20 for c in chunks)
    assert "".join(chunks).replace(" ", "") == text.replace(" ", "")
