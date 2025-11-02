"""
parser.py
Функции для извлечения текста из PDF и загрузки всех PDF из папки.

Функции:
- extract_text_from_pdf(pdf_path) -> str
- load_all_pdfs(folder_path) -> dict: {filename: text}
"""
from pathlib import Path
import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Извлекает текст из PDF файла.
    Возвращает строку (utf-8). В случае ошибки — возвращает пустую строку.
    """
    text = ""
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            # get_text("text") — даёт простой, читаемый текст
            text += page.get_text("text") + "\n"
        doc.close()
    except Exception as e:
        print(f"[extract_text_from_pdf] Ошибка при обработке {pdf_path}: {e}")
    return text.strip()

def load_all_pdfs(folder_path: str) -> dict:
    """
    Обходит папку и извлекает текст из всех .pdf файлов.
    Возвращает dict: {filename: text}
    """
    p = Path(folder_path)
    if not p.exists():
        print(f"[load_all_pdfs] Папка не найдена: {folder_path}")
        return {}

    pdf_texts = {}
    for file in sorted(p.iterdir()):
        if file.is_file() and file.suffix.lower() == ".pdf":
            text = extract_text_from_pdf(str(file))
            pdf_texts[file.name] = text
    return pdf_texts
