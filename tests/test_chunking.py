from app.rag.chunking import chunk_text


def test_chunk_text_preserves_all_text_and_adds_overlap() -> None:
    text = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda"

    chunks = chunk_text(text, chunk_size=24, overlap=6)

    assert len(chunks) > 1
    assert chunks[0].index == 0
    assert chunks[-1].index == len(chunks) - 1
    assert "alpha" in chunks[0].content
    assert "lambda" in chunks[-1].content


def test_chunk_text_rejects_invalid_overlap() -> None:
    try:
        chunk_text("A useful support document", chunk_size=10, overlap=10)
    except ValueError as error:
        assert "smaller" in str(error)
    else:
        raise AssertionError("Expected an invalid overlap to raise ValueError")
