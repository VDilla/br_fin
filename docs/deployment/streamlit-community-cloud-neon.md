# Streamlit Community Cloud + Neon

Briefly deploys as one Streamlit Community Cloud app connected to one Neon PostgreSQL database. FastAPI is embedded in the Streamlit process; a separate backend service is not required.

1. Create a Neon project and copy its PostgreSQL connection string.
2. Push this repository to GitHub.
3. In Streamlit Community Cloud, create an app from this repository and branch main.
4. Set Main file path to frontend/streamlit_app/app.py.
5. Choose Python 3.12 in Advanced settings.
6. Add these values under Streamlit Secrets:

GEMINI_API_KEY = "YOUR_REAL_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-3.5-flash-lite"
DATABASE_URL = "YOUR_REAL_NEON_CONNECTION_STRING"

Gemini is optional: rule-based functions still work without its key. Never commit real keys or connection strings.
