import pytest

from backend.services.chunking_service import chunk_pages


def test_chunk_generation():

    chunks = list(
        chunk_pages(
            [
                (
                    3,
                    "one two three four five"
                )
            ],
            size=3,
            overlap=1
        )
    )

    assert chunks == [
        {
            "page": 3,
            "text": "one two three"
        },
        {
            "page": 3,
            "text": "three four five"
        }
    ]


def test_empty_document():

    chunks = list(
        chunk_pages([(1, "")])
    )

    assert chunks == []


def test_page_reference():

    chunks = list(
        chunk_pages([
            (7, "Document AI Chatbot")
        ])
    )

    assert chunks[0]["page"] == 7


def test_invalid_overlap():

    with pytest.raises(ValueError):

        list(
            chunk_pages(
                [(1, "sample text")],
                size=5,
                overlap=5
            )
        )