from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from src.schemas import StudentProfile

load_dotenv()

DEFAULT_CV_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_student_cv.txt"
DEFAULT_OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "extracted_profile.json"


def _build_client() -> tuple[OpenAI, str]:
    api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing LLM_API_KEY in .env file.")

    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    return OpenAI(api_key=api_key, base_url=base_url), model


def extract_student_profile(cv_text: str) -> StudentProfile:
    """Extract and validate a StudentProfile from raw CV/application text."""
    client, model = _build_client()
    schema_json = json.dumps(StudentProfile.model_json_schema(), indent=2)

    system_prompt = (
        "You are AdmitOps, a precise academic admissions data extractor. "
        "Extract student details from the provided document and return ONLY a valid JSON object "
        "that conforms strictly to this JSON Schema. Do not invent missing values.\n\n"
        f"JSON Schema:\n{schema_json}"
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": cv_text},
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
    )

    raw_json = response.choices[0].message.content or "{}"
    return StudentProfile.model_validate_json(raw_json)


if __name__ == "__main__":
    cv_text = DEFAULT_CV_PATH.read_text(encoding="utf-8")
    profile = extract_student_profile(cv_text)

    formatted = profile.model_dump_json(indent=2)
    DEFAULT_OUTPUT_PATH.write_text(formatted, encoding="utf-8")

    print("Extracted & validated StudentProfile:\n")
    print(formatted)
