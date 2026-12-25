from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

from src.schemas import StudentProfile

ROOT_DIR = Path(__file__).resolve().parent.parent
PORTAL_URL = (ROOT_DIR / "mock_portal" / "index.html").as_uri()
PROFILE_PATH = ROOT_DIR / "data" / "extracted_profile.json"


def fill_and_submit(profile: StudentProfile, headless: bool = False) -> str:
    """Fill the local mock portal from a validated StudentProfile with human-in-the-loop approval."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(PORTAL_URL, wait_until="domcontentloaded")

        # Personal information
        page.fill("#first_name", profile.first_name)
        page.fill("#last_name", profile.last_name)
        page.fill("#email", profile.email)
        page.fill("#phone", profile.phone)
        page.fill("#nationality", profile.nationality)
        page.fill("#target_intake", profile.target_intake)
        page.fill("#target_program", profile.target_program)

        # Academic history (first education entry)
        edu = profile.education[0]
        page.fill("#institution", edu.institution)
        page.fill("#degree", edu.degree)
        page.fill("#field_of_study", edu.field_of_study)
        page.fill("#graduation_year", str(edu.graduation_year))
        page.fill("#gpa", str(edu.gpa))

        # Language proficiency (if present)
        if profile.language_scores:
            lang = profile.language_scores[0]
            page.select_option("#test_type", lang.test_type)
            page.fill("#overall_score", str(lang.overall_score))

        # Statement of Purpose
        if profile.statement_of_purpose:
            page.fill("#statement_of_purpose", profile.statement_of_purpose)

        print("\nForm filled successfully. Review the browser window before submitting.")
        approval = input("Human-in-the-loop check — submit application? [y/N]: ").strip().lower()

        if approval != "y":
            browser.close()
            return "Submission cancelled by reviewer."

        page.click("#submit-btn")
        page.wait_for_selector("#confirmation", state="visible", timeout=5000)
        confirmation = page.text_content("#confirmation") or "Submitted (no confirmation text found)."
        browser.close()
        return confirmation.strip()


if __name__ == "__main__":
    if not PROFILE_PATH.exists():
        raise FileNotFoundError(
            f"Missing {PROFILE_PATH}. Run `python3 -m src.extractor` first."
        )

    profile = StudentProfile.model_validate_json(PROFILE_PATH.read_text(encoding="utf-8"))
    result = fill_and_submit(profile, headless=False)
    print(f"\nResult: {result}")
