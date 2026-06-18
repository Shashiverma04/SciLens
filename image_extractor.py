import fitz
import os

def extract_images(pdf_path):

    doc = fitz.open(pdf_path)

    image_paths = []

    os.makedirs(
        "extracted_images",
        exist_ok=True
    )

    for page_index in range(len(doc)):

        page = doc[page_index]

        images = page.get_images(
            full=True
        )

        for img_index, img in enumerate(images):

            xref = img[0]

            base_image = doc.extract_image(
                xref
            )

            width = base_image["width"]
            height = base_image["height"]

            if width < 200 or height < 200:
                continue
            
            image_bytes = base_image["image"]

            ext = base_image["ext"]

            image_path = (
                f"extracted_images/"
                f"page_{page_index+1}_"
                f"img_{img_index}.{ext}"
            )

            with open(
                image_path,
                "wb"
            ) as f:

                f.write(image_bytes)

            image_paths.append({
                "page": page_index + 1,
                "path": image_path
            })

    return image_paths