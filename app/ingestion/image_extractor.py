
from pathlib import Path
from typing import TypedDict

import pymupdf


class ExtractedImage(TypedDict):
    source: str
    page: int
    image_path: str
    image_index: int


__all__ = ["ExtractedImage", "extract_images"]


def extract_images(pdf_path: str, output_dir: str) -> list[ExtractedImage]:
    """
    Extract embedded images from a PDF.

    Returns:
        A list of dictionaries containing:
        - source: PDF filename
        - page: Page number
        - image_path: Saved image path
        - image_index: Image number
    """

    pdf_file = Path(pdf_path)
    output_folder = Path(output_dir)

    if pdf_file.suffix.lower() != ".pdf":
        raise ValueError("File must have a PDF extension")

    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_file}")

    output_folder.mkdir(parents=True, exist_ok=True)

    extracted_images: list[ExtractedImage] = []

    with pymupdf.open(pdf_file) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            image_list = page.get_images(full=True)

            for image_index, image_info in enumerate(image_list, start=1):
                xref = image_info[0]
                image_data = pdf.extract_image(xref)

                image_bytes = image_data.get("image")
                image_extension = image_data.get("ext")
                if not image_bytes or not image_extension:
                    continue

                image_name = (
                    f"{pdf_file.stem}_page_{page_number}_"
                    f"image_{image_index}.{image_extension}"
                )
                image_path = output_folder / image_name
                image_path.write_bytes(image_bytes)

                extracted_images.append(
                    {
                        "source": pdf_file.name,
                        "page": page_number,
                        "image_path": str(image_path),
                        "image_index": image_index,
                    }
                )

    return extracted_images
