import os
from pathlib import Path
from parser import extract_text_from_pdf
from model import generate_final_csv

# Настройки
TEAM_NAME = "DDMIT.TJ"  
DATA_DIR = Path("data")
JOBS_DIR = DATA_DIR / "jobs"
RESUMES_DIR = DATA_DIR / "resumes"
OUTPUT_DIR = Path("output")

def load_pdfs(pdf_dir: Path) -> dict:
    files = list(pdf_dir.glob("*.pdf"))
    data = {}
    for f in files:
        text = extract_text_from_pdf(str(f))
        data[f.name] = text
    return data

if __name__ == "__main__":
    print("Загружаем вакансии...")
    jobs = load_pdfs(JOBS_DIR)
    print(f"Найдено {len(jobs)} вакансий.")

    print("Загружаем резюме...")
    resumes = load_pdfs(RESUMES_DIR)
    print(f"Найдено {len(resumes)} резюме.")

    # Генерируем финальный CSV 
    generate_final_csv(jobs, resumes, team_name=TEAM_NAME, output_dir=str(OUTPUT_DIR))
    print("Готово! Файл для сдачи находится в папке output/")
