# CardioWise AI
Django + SQLite educational cardiovascular wellness app using Google Gemini (`gemini-3.5-flash-lite` by default).

## Features
- Registration, login, per-user review history
- Lifestyle context, symptoms, known conditions, medicines and report text
- Upload JPG/JPEG/PNG/WEBP images and PDF/DOCX/TXT documents (10 MB max)
- Gemini summary, general lifestyle topics, clinician questions and missing information
- Responsive HTML/CSS/JavaScript interface and Django admin

## Medical safety
This is an educational prototype, not a medical device. It does not diagnose heart disease, calculate clinical risk, interpret ECG/echo/angiogram/X-ray/scan images, or recommend medication changes. A clinician must interpret all medical tests and reports. For current chest pain, severe breathlessness, fainting, sudden weakness or similar emergency symptoms, seek emergency care immediately (India: 112). Do not delay care based on AI output.
Remove personal identifiers before uploading. Files are stored under `media/`; configure secure private storage, access controls, deletion and retention before real patient use. Test with synthetic/non-identifiable examples first.

## Windows setup
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env`: set a strong `DJANGO_SECRET_KEY`, `GEMINI_API_KEY`, and `GEMINI_MODEL=gemini-3.5-flash-lite`.
```powershell
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Render
Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
Start: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
Environment: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS=your-service.onrender.com`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://your-service.onrender.com`, `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-3.5-flash-lite`.
SQLite and Render local files are not durable by default. Use managed PostgreSQL and private persistent file storage before relying on stored accounts, history or uploads. Confirm Gemini model availability/quota in AI Studio.
