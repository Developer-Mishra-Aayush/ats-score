import pdfplumber
import json
from datetime import datetime
from groq import Groq
from django.conf import settings



# -------------------------------
# Extract text from PDF
# -------------------------------
def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
    return text.strip()

# -------------------------------
# Calculate total experience from date ranges
# -------------------------------
def calculate_experience(date_ranges: list[str]) -> str:
    if not date_ranges:   # ✅ New check
        return "0 years 0 months"
    total_months = 0
    current_date = datetime.now()

    month_map = {
        'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4,
        'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8,
        'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
    }

    for dr in date_ranges:
        try:
            start_str, end_str = dr.split("-")
            start_month, start_year = start_str.strip().split()
            start_date = datetime(int(start_year), month_map[start_month], 1)

            if "Present" in end_str:
                end_date = current_date
            else:
                end_month, end_year = end_str.strip().split()
                end_date = datetime(int(end_year), month_map[end_month], 1)

            diff_months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
            total_months += diff_months
        except Exception:
            continue

    years, months = divmod(total_months, 12)
    if years > 0 and months > 0:
        return f"{years} years {months} months"
    elif years > 0:
        return f"{years} years"
    elif months > 0:
        return f"{months} months"
    else:
        return "0 years"

# -------------------------------
# Analyze resume with Groq LLM
# -------------------------------
def analyze_resume_with_llm(resume_text: str, job_description: str) -> dict:
    prompt = f"""
    You are an AI classifier.
    Determine if the following text is a *resume*.
    A resume typically contains sections like 'Work Experience', 
    'Professional Experience', 'Projects', 'Education', or 'Skills'.
    
     If this is NOT a resume, return this exact JSON:
        {{
            "rank": "Not a Resume",
            "skills": ["Not a Resume"],
            "date_ranges": [],
            "project_category": ["Not a Resume"]
        }}

        1. Identify all Skills mentioned in the resume.
        2. From the **Work Experience / Employment History / Professional Experience section ONLY**:
            - Extract the raw date ranges for job roles (e.g., ["Jan 2023 - Present", "Feb 2021 - Dec 2022"]).
            - Do NOT use dates from Education, Projects, Certifications, or Awards.
            - If no valid Work Experience section exists, return an empty list [].
            - Do NOT calculate experience yourself.
        3. Categorize the projects based on the domain (e.g. AI, Web Development, Cloud etc).
        4. Rank the resume relevance to the job description on a scale of 0 to 100.

        Resume:
        {resume_text}

        Job Description:
        {job_description}

        Provide the output in valid JSON format with this structure:
        {{
            "rank": "<percentage>",
            "skills": ["skill1","skill2",...],
            "date_ranges": ["Jan 2023 - Present", "Feb 2021 - Dec 2022"],
            "project_category": ["category1","category2",...]
        }}
    """
    
    try:
        client = Groq(api_key=settings.API_KEY)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{
                "role": "user",
                "content": prompt,
            }],
            temperature=0.0,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        data = json.loads(result)

        # Calculate total experience in years/months using Python
        total_experience = calculate_experience(data.get("date_ranges", []))
        data["total_experience"] = total_experience

        return data

    except Exception as e:
        print("Error in analyze_resume_with_llm:", e)
        return {}

# -------------------------------
# Main resume processing function
# -------------------------------
def process_resume(pdf_path: str, job_description: str) -> dict:
    try:
        resume_text = extract_text_from_pdf(pdf_path)
        data = analyze_resume_with_llm(resume_text, job_description)
        return data
    except Exception as e:
        print("Error in process_resume:", e)
        return {}
