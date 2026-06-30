import PyPDF2
import docx
from io import BytesIO

async def parse_file(file) -> str:
    content = await file.read()
    filename = file.filename.lower()
    
    if filename.endswith('.pdf'):
        return _parse_pdf(content)
    elif filename.endswith('.docx'):
        return _parse_docx(content)
    else:
        return content.decode('utf-8')

def _parse_pdf(content: bytes) -> str:
    text = ""
    pdf_reader = PyPDF2.PdfReader(BytesIO(content))
    for page in pdf_reader.pages:
        text += page.extract_text() or ""
    return text

def _parse_docx(content: bytes) -> str:
    doc = docx.Document(BytesIO(content))
    return "\n".join([para.text for para in doc.paragraphs])