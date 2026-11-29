# Resume Parser

Extract resume details from PDF and DOCX files, then compare candidates with
the job description in `resume_parser.py`. The parser uses the Groq API.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- A Groq API key

## Setup

From this directory, install the project and its dependencies:

```bash
uv sync
```

Create a local `.env` file and add your API key:

```bash
cp .env.example .env
```

Edit `.env` and replace the example value with your `GROQ_API_KEY`. Keep this
file private; it is ignored by Git.

Add `.pdf` and/or `.docx` resume files to the `resumes/` directory.

## Run

```bash
uv run resume-parser
```

To use a different resume directory:

```bash
uv run resume-parser --resumes /path/to/resumes
```

The script prints the two highest- and lowest-scoring candidates. Resume text
is sent to Groq for parsing and scoring, so only process documents you are
authorized to share with that service.
