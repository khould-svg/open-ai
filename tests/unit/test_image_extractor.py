from pathlib import Path

import pytest

from app.ingestion.image_extractor import extract_images


PDF_PATH = Path("data/pdfs/practice.pdf")


def test_extract_images_returns_saved_image_metadata(tmp_path):
    images = extract_images(str(PDF_PATH), str(tmp_path))

    assert len(images) > 0

    first_image = images[0]
    assert first_image["source"] == "practice.pdf"
    assert first_image["page"] >= 1
    assert first_image["image_index"] >= 1
    assert Path(first_image["image_path"]).exists()
    assert Path(first_image["image_path"]).is_file()


def test_extract_images_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_images("data/pdfs/missing.pdf", str(tmp_path))


def test_extract_images_rejects_non_pdf_file(tmp_path):
    with pytest.raises(ValueError):
        extract_images("data/pdfs/example.txt", str(tmp_path))
