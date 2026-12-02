
import json
from pathlib import Path

from docx import Document
from pypdf import PdfReader
from google import genai
from google.genai import types
from django.conf import settings


class GeminiAnalysisError(Exception):
    pass


def extract_document_text(path, ext):
    try:
        if ext == ".txt":
            return Path(path).read_text(
                encoding="utf-8",
                errors="ignore"
            )[:18000]

        elif ext == ".docx":
            document = Document(path)
            return "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )[:18000]

        elif ext == ".pdf":
            reader = PdfReader(path)
            return "\n".join(
                page.extract_text() or ""
                for page in reader.pages[:20]
            )[:18000]

    except Exception as exc:
        raise GeminiAnalysisError(
            f"Could not read document: {type(exc).__name__}: {exc}"
        )

    return ""


def analyze_health_review(review):

    # Check Gemini API key
    if not settings.GEMINI_API_KEY:
        raise GeminiAnalysisError(
            "GEMINI_API_KEY is missing in environment settings."
        )

    # Prepare AI prompt
    prompt = f"""
You are an educational cardiovascular health information assistant,
NOT a doctor or clinician.

Do not diagnose heart disease or calculate clinical risk.

Do not claim to reliably interpret ECG, echocardiogram, angiogram,
X-ray, scan or other medical images. If an image is attached,
explain that a qualified clinician must interpret it.

Never recommend starting, stopping or changing medicines.
Never advise delaying medical care.

If current chest pain or pressure, severe shortness of breath,
fainting, sudden weakness, or chest discomfort with sweating
or pain spreading to the arm or jaw is described, flag urgent care
and recommend seeking emergency medical help immediately.
In India, the emergency number is 112.

Otherwise provide cautious general lifestyle topics to discuss
with a healthcare professional, including heart-healthy eating,
salt awareness, physical activity only if medically cleared,
tobacco cessation, sleep, stress management and follow-up.

Use only the supplied information. Identify uncertainty.

Return ONLY valid JSON with these keys:

urgent_care_flag (boolean)
plain_language_summary (string)
what_the_uploaded_material_can_and_cannot_tell_us (string)
lifestyle_changes (array of objects: area, suggestion, caution)
questions_for_clinician (array, maximum 8)
missing_information (array, maximum 8)
limitations (string)

USER INFORMATION:

Age: {review.age or "Not provided"}
Sex: {review.sex or "Not provided"}
Height: {review.height_cm or "Not provided"} cm
Weight: {review.weight_kg or "Not provided"} kg
Activity: {review.activity_level or "Not provided"}
Tobacco: {review.smoking or "Not provided"}

Known conditions:
{review.known_conditions or "Not provided"}

Medicines:
{review.medications or "Not provided"}

Symptoms:
{review.symptoms or "Not provided"}

Report text:
{review.report_text[:9000] or "Not provided"}
"""

    # Prepare Gemini input
    contents = [prompt]

    if review.uploaded_file:

        extension = Path(
            review.uploaded_file.name
        ).suffix.lower()

        file_path = Path(
            review.uploaded_file.path
        )

        # Image uploads
        if extension in [".jpg", ".jpeg", ".png", ".webp"]:

            mime_types = {
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
                ".webp": "image/webp"
            }

            image_part = types.Part.from_bytes(
                data=file_path.read_bytes(),
                mime_type=mime_types[extension]
            )

            contents.append(image_part)

        # Document uploads
        elif extension in [".pdf", ".docx", ".txt"]:

            extracted_text = extract_document_text(
                file_path,
                extension
            )

            contents.append(
                "Extracted document text "
                "(scanned PDFs may not extract):\n"
                + extracted_text
            )

    try:

        # Create Gemini client
        client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        # Generate AI response
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2
            )
        )

        raw = (response.text or "").strip()

        if not raw:
            raise GeminiAnalysisError(
                "Gemini returned an empty response."
            )

        # Remove Markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1]
            raw = raw.rsplit("```", 1)[0].strip()

        # Parse JSON
        data = json.loads(raw)

        # Validate list fields
        lifestyle_changes = data.get(
            "lifestyle_changes", []
        )

        questions = data.get(
            "questions_for_clinician", []
        )

        missing = data.get(
            "missing_information", []
        )

        if not isinstance(lifestyle_changes, list):
            lifestyle_changes = []

        if not isinstance(questions, list):
            questions = []

        if not isinstance(missing, list):
            missing = []

        # Return analysis
        return {
            "urgent_care_flag": bool(
                data.get("urgent_care_flag", False)
            ),

            "plain_language_summary": str(
                data.get("plain_language_summary", "")
            )[:5000],

            "what_the_uploaded_material_can_and_cannot_tell_us": str(
                data.get(
                    "what_the_uploaded_material_can_and_cannot_tell_us",
                    ""
                )
            )[:5000],

            "lifestyle_changes": lifestyle_changes[:10],

            "questions_for_clinician": questions[:8],

            "missing_information": missing[:8],

            "limitations": str(
                data.get("limitations", "")
            )[:3000]
        }

    except GeminiAnalysisError:
        raise

    except Exception as exc:

        # Print actual error in terminal / Render logs
        print(
            f"GEMINI API ERROR: {type(exc).__name__}: {exc}",
            flush=True
        )

        raise GeminiAnalysisError(
            f"Gemini request failed: {type(exc).__name__}. "
            "Check your API key, model availability and API quota."
        ) from exc
