import fitz
import base64

MAX_PAGES = 500
CHUNK_SIZE = 15000

def extract_text_and_images(pdf_path, max_pages=MAX_PAGES):
    doc = fitz.open(pdf_path)
    full_text = []
    images = []
    for page_index in range(min(len(doc), max_pages)):
        page = doc[page_index]
        full_text.append(page.get_text("text"))
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            b64_img = base64.b64encode(image_bytes).decode("utf-8")
            images.append({
                "page": page_index + 1,
                "image_index": img_index + 1,
                "ext": image_ext,
                "data": b64_img
            })
    return "\n".join(full_text), images

def chunk_text(text, chunk_size=CHUNK_SIZE):
    chunks = []
    text = text.strip()
    i = 0
    while i < len(text):
        chunk = text[i:i+chunk_size]
        if i + chunk_size < len(text):
            end = chunk.rfind('\n')
            if end == -1:
                end = chunk.rfind('.')
            if end != -1:
                chunk = chunk[:end+1]
                i += end + 1
            else:
                i += chunk_size
        else:
            i += chunk_size
        chunks.append(chunk.strip())
    return [c for c in chunks if c]
