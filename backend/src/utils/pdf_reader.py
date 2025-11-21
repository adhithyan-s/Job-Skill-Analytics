import pdfplumber

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract all text from a PDF resume using pdfplumber.

    Args:
        pdf_path (str): Path to a PDF file.

    Returns:
        str: Extracted plain text.
    """
    text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    # Clean text (removes unnecessary white spaces)
    return text.strip()

