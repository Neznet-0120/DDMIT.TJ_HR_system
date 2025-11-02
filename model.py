"""
model.py
Финальная версия для хакатона:
- вычисляет score резюме для каждой вакансии
- генерирует умное объяснение
- сохраняет CSV с ранжированием (job_file, rank, resume_file)
"""

from sentence_transformers import SentenceTransformer, util
import pandas as pd
from pathlib import Path
import re

# === Настройки ===
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
SKILL_WORDS = [
    "python", "flask", "django", "sql", "nlp", "machine learning", "deep learning",
    "data analysis", "communication", "teamwork", "javascript", "react",
    "java", "linux", "docker", "git", "api", "html", "css"
]

print(f"Загрузка модели {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)

# === Вспомогательные функции ===

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-zа-я0-9\s\-\+]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def extract_keywords(text: str, keyword_list=None):
    if keyword_list is None:
        keyword_list = SKILL_WORDS
    text = clean_text(text)
    found = [kw for kw in keyword_list if kw in text]
    return list(set(found))

def skill_score(job_text, resume_text):
    job_skills = extract_keywords(job_text)
    resume_skills = extract_keywords(resume_text)
    if not job_skills or not resume_skills:
        return 0.0, []
    common = set(job_skills) & set(resume_skills)
    ratio = len(common) / len(set(job_skills))
    return round(ratio, 3), list(common)

def generate_explanation(semantic_score, skill_score, common_skills):
    explanation = ""
    if semantic_score > 0.7:
        explanation += "Резюме хорошо соответствует вакансии. "
    elif semantic_score > 0.5:
        explanation += "Резюме частично соответствует вакансии. "
    else:
        explanation += "Резюме слабо соответствует описанию вакансии. "

    if common_skills:
        skills_str = ", ".join(common_skills)
        explanation += f"Совпали ключевые навыки: {skills_str}. "
    else:
        explanation += "Совпадений по навыкам не найдено. "

    if semantic_score > 0.8 and len(common_skills) >= 3:
        explanation += "Это сильное совпадение, кандидат почти идеально подходит!"
    elif semantic_score > 0.6:
        explanation += "Есть потенциал соответствия при дополнительном обучении или опыте."
    else:
        explanation += "Возможно, кандидат не полностью соответствует требованиям."

    return explanation

# === Основная функция — генерируем ранги ===

def compute_ranks(jobs: dict, resumes: dict, team_name: str = "MyTeam", output_dir: str = "output"):
    """
    Вычисляет ранжирование резюме для каждой вакансии.
    Сохраняет CSV в формате хакатона: job_file, rank, resume_file
    """
    job_names = list(jobs.keys())
    resume_names = list(resumes.keys())

    # Эмбеддинги
    job_texts = [clean_text(text) for text in jobs.values()]
    resume_texts = [clean_text(text) for text in resumes.values()]

    job_embeddings = model.encode(job_texts, convert_to_tensor=True, show_progress_bar=True)
    resume_embeddings = model.encode(resume_texts, convert_to_tensor=True, show_progress_bar=True)

    # Список для итогового CSV
    rows = []

    print("Вычисляем ранжирование резюме для каждой вакансии...")

    for i, job_name in enumerate(job_names):
        scores = []

        for j, resume_name in enumerate(resume_names):
            semantic = util.cos_sim(job_embeddings[i], resume_embeddings[j]).item()
            skill_ratio, matched_skills = skill_score(job_texts[i], resume_texts[j])
            final_score = 0.8 * semantic + 0.2 * skill_ratio
            explanation = generate_explanation(semantic, skill_ratio, matched_skills)

            # Сохраняем score и explanation для возможной отладки
            scores.append((resume_name, final_score, explanation))

        # Сортируем по финальному score (убывание)
        scores.sort(key=lambda x: x[1], reverse=True)

        # Добавляем rank
        for rank, (resume_name, score_val, explanation) in enumerate(scores, start=1):
            rows.append({
                "job_file": job_name,
                "rank": rank,
                "resume_file": resume_name,
                "score": round(score_val, 4),
                "explanation": explanation
            })

    # Сохраняем CSV
    output_path = Path(output_dir) / f"AI_HR2005_{team_name}.CSV"
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    print(f"✅ Итоговое ранжирование сохранено: {output_path}")
    print(df.head(10))
    return df

def generate_final_csv(jobs: dict, resumes: dict, team_name: str = "MyTeam", output_dir: str = "output"):
    """
    Вычисляет ранжирование резюме для каждой вакансии и сохраняет CSV в формате:
    job_file, rank, resume_file
    """
    from sentence_transformers import util

    job_names = list(jobs.keys())
    resume_names = list(resumes.keys())

    # Эмбеддинги
    job_texts = [clean_text(text) for text in jobs.values()]
    resume_texts = [clean_text(text) for text in resumes.values()]

    job_embeddings = model.encode(job_texts, convert_to_tensor=True, show_progress_bar=True)
    resume_embeddings = model.encode(resume_texts, convert_to_tensor=True, show_progress_bar=True)

    rows = []

    print("Вычисляем ранжирование для финального CSV...")

    for i, job_name in enumerate(job_names):
        scores = []
        for j, resume_name in enumerate(resume_names):
            semantic_score = util.cos_sim(job_embeddings[i], resume_embeddings[j]).item()
            skill_ratio, _ = skill_score(job_texts[i], resume_texts[j])
            final_score = 0.8 * semantic_score + 0.2 * skill_ratio
            scores.append((resume_name, final_score))

        # Сортируем по убыванию
        scores.sort(key=lambda x: x[1], reverse=True)

        # Добавляем rank
        for rank, (resume_name, _) in enumerate(scores, start=1):
            rows.append({
                "job_file": job_name,
                "rank": rank,
                "resume_file": resume_name
            })

    # Сохраняем CSV
    output_path = Path(output_dir) / f"AI_HR2005_{team_name}.CSV"
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    print(f"✅ Финальный CSV готов: {output_path}")
    return df


# === Тест ===
if __name__ == "__main__":
    jobs = {
        "Vacancy1.pdf": "We are looking for a Python developer skilled in Flask, SQL, and machine learning."
    }
    resumes = {
        "Resume1.pdf": "Experienced Python developer with Flask and SQL background.",
        "Resume2.pdf": "Front-end React developer skilled in HTML, CSS, and teamwork."
    }
    compute_ranks(jobs, resumes, team_name="TestTeam")
