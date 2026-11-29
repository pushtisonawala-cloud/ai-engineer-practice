import argparse
import json
import time
from pathlib import Path
from typing import Any

from groq import Groq
from dotenv import load_dotenv
from pydantic import BaseModel, Field

PROJECT_DIR = Path(__file__).resolve().parent
MODEL = "openai/gpt-oss-120b"
client: Groq | None = None


def get_client() -> Groq:
    global client
    if client is None:
        load_dotenv(PROJECT_DIR / ".env")
        import os

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY is missing. Copy .env.example to .env and add your Groq API key."
            )
        client = Groq(api_key=api_key)
    return client


job_description="""
Description
Do you want to solve real customer problems through innovative technology? Do you enjoy working on scalable services in a collaborative team environment? Do you want to see your code directly impact millions of customers worldwide?

At Amazon, we hire the best minds in technology to innovate and build on behalf of our customers. Customer obsession is part of our company DNA, which has made us one of the world's most beloved brands.

Our Software Development Engineers (SDEs) use modern technology to solve complex problems while seeing their work's impact first-hand. The challenges SDEs solve at Amazon are meaningful and influence millions of customers, sellers, and products globally. We seek individuals passionate about creating new products, features, and services while managing ambiguity in an environment where development cycles are measured in weeks, not years.

At Amazon, we believe in ownership at every level. As an SDE-I, you'll own the entire lifecycle of your code - from design through deployment and ongoing operations. This ownership mindset, combined with our commitment to operational excellence, ensures we deliver the highest quality solutions for our customers.

We're looking for curious minds who think big and want to define tomorrow's technology. At Amazon, you'll grow into the high-impact engineer you know you can be, supported by a culture of learning and mentorship. Every day brings exciting new challenges and opportunities for personal growth.
Key job responsibilities
• Collaborate and communicate effectively with experienced cross-disciplinary Amazonians to design, build, and operate innovative products and services that delight our customers, while participating in technical discussions to drive solutions forward.
• Design and develop scalable solutions using cloud-native architectures and microservices in a large distributed computing environment.
• Participate in code reviews and contribute to technical documentation.
• Build and maintain resilient distributed systems that are scalable, fault-tolerant, and cost-effective.
• Leverage and contribute to the development of GenAI and AI-powered tools to enhance development productivity while staying current with emerging technologies.
• Write clean, maintainable code following best practices and design patterns.
• Work in an agile environment practicing CI/CD principles while participating in operational responsibilities including on-call duties.
• Demonstrate operational excellence through monitoring, troubleshooting, and resolving production issues.
Basic Qualifications
- Experience with at least one general-purpose programming language such as Java, Python, C++, C#, Go, Rust, or TypeScript
- Experience with data structure implementation, basic algorithm development, and/or object-oriented design principles
- Currently has, or is in the process of obtaining a bachelor’s degree in Computer Science, Computer Engineering, Data Science, Information Systems, or related STEM fields
- Must be 18 years of age of older
Preferred Qualifications
- Experience from previous technical internship(s) or demonstrated project experience
- Experience with one or more of the following: AI tools for development productivity, Cloud platforms (preferably AWS), Database systems (SQL and NoSQL), Contributing to open-source projects, Version control systems, Debugging and troubleshooting complex systems
- Demonstrated ability to learn and adapt to new technologies quickly
- Basic understanding of software development lifecycle (SDLC)
- Strong problem-solving and analytical skills
- Excellent written and verbal communication skills
"""
class JobD(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str]
    responsibilities: list[str]

JOB_DESCRIPTION_SYSTEM_PROMPT = f"""
You are an expert HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return ONLY valid JSON matching this schema:

{JobD.model_json_schema()}
IMPORTANT:
Do NOT return the schema itself.
Do NOT return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not mentioned, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""



#parse real
class MatchResult(BaseModel):
    score: float
    details: dict[str, Any]
class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


resume_schema = Resume.model_json_schema()
def final_score(job,resume):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
    You are an HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    Return JSON matching this schema:

    {match_schema}

    Give me:

    1. Candidate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict

    Keep the response concise and easy to read.
    """
    message={
        "role": "user",
        "content" : prompt
    }
    messages=[message]
    response_format={
        "type": "json_object"
    }
    response = get_client().chat.completions.create(
        model=MODEL, messages=messages, response_format=response_format
    )
    raw_output = response.choices[0].message.content
    if raw_output is None:
        raise ValueError("Groq returned an empty resume-scoring response.")
    data = json.loads(raw_output)
    return MatchResult(**data)
def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Different resumes may use different headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Skills may also appear in the skills section, work experience,
    internships or projects.

    Return ONLY valid JSON matching this schema:

    {resume_schema}

    Important rules:

    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """
    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """
    message_system={
        "role" : "system",
        "content" : system_prompt
    }
    message_user={
        "role" : "user",
        "content" : user_prompt
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    response = get_client().chat.completions.create(
        model=MODEL, messages=messages, response_format=response_format
    )
    raw_output = response.choices[0].message.content
    if raw_output is None:
        raise ValueError("Groq returned an empty resume-parsing response.")
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume


from docx import Document
from pypdf import PdfReader


def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def read_docx(file_path):
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text


def read_resume(file_path: Path) -> str:
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    raise ValueError(f"Unsupported resume file type: {file_path.suffix}")


def parse_job_description() -> JobD:
    response = get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": JOB_DESCRIPTION_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Analyze the following job description:\n\n{job_description}",
            },
        ],
        response_format={"type": "json_object"},
    )
    raw_output = response.choices[0].message.content
    if raw_output is None:
        raise ValueError("Groq returned an empty job-description response.")
    return JobD(**json.loads(raw_output))


def process_resumes(resume_folder: Path) -> list[dict[str, Any]]:
    if not resume_folder.is_dir():
        raise FileNotFoundError(f"Resume folder does not exist: {resume_folder}")

    resume_files = sorted(
        file_path
        for file_path in resume_folder.iterdir()
        if file_path.is_file() and file_path.suffix.lower() in {".pdf", ".docx"}
    )
    if not resume_files:
        raise FileNotFoundError(
            f"No PDF or DOCX resumes found in {resume_folder}. Add resumes and run again."
        )

    job = parse_job_description()
    all_results = []
    for file_path in resume_files:
        print(f"\nProcessing: {file_path.name}")
        resume_text = read_resume(file_path)
        if not resume_text.strip():
            raise ValueError(f"No readable text found in resume: {file_path.name}")
        parsed_resume = parse_resume(resume_text)
        time.sleep(5)
        result = final_score(job, parsed_resume)
        time.sleep(5)
        print(f"Score: {result.score}")
        all_results.append(
            {
                "name": parsed_resume.name,
                "score": result.score,
                "details": result.details,
            }
        )

    all_results.sort(key=lambda candidate: candidate["score"], reverse=True)
    return all_results


def print_results(results: list[dict[str, Any]]) -> None:
    print("\nTOP 2 CANDIDATES")
    for candidate in results[:2]:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])

    print("\nLOWEST 2 CANDIDATES")
    for candidate in results[-2:]:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse and rank resume files.")
    parser.add_argument(
        "--resumes",
        type=Path,
        default=PROJECT_DIR / "resumes",
        help="Folder containing PDF or DOCX resumes (default: ./resumes).",
    )
    args = parser.parse_args()
    try:
        results = process_resumes(args.resumes.resolve())
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))
    print_results(results)


if __name__ == "__main__":
    main()