# Unified backend foundation
Python 3.11. From backend: `python -m pip install -r requirements.txt`, `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. Open http://localhost:8000/docs. Tests: `python -m unittest discover -s tests -v`. Synthetic event and seat inventory only. Authentication, booking, alerts, AI and frontend integration are not implemented in this foundation. Dependencies are provisional until tested and locked.

Authentication: register attendees via /api/auth/register. Create organiser accounts locally with `python create_organiser.py`. Sessions expire after one hour and logout revokes them. Local prototype only; rate limiting, TLS, password recovery and browser token handling are pending.
