# Health Diagnosis System

A Flask patient portal for exploring symptom checks, understanding measurement ranges and managing simulated outpatient visits in Andhra Pradesh.

[Open the live demo](https://health-diagnosis-system-5vx7.onrender.com/) · [Download the walkthrough](https://raw.githubusercontent.com/saiharish14/Health-Diagnosis-System/main/docs/Patient-Portal-Demo.mp4) · [Browse the file guide](PROJECT_SUMMARY.md)

> **Educational demo.** Use fictional personal and health details and a unique test password. The model learns from synthetic examples and has no clinical validation. This portal cannot diagnose or rule out illness. Bookings do not reach hospitals and no money changes hands.

## Video walkthrough

[![Patient profile with measurements and report history. Open the demonstration video.](docs/portal-preview.jpg)](https://raw.githubusercontent.com/saiharish14/Health-Diagnosis-System/main/docs/Patient-Portal-Demo.mp4)

[Open the MP4 in the repository](docs/Patient-Portal-Demo.mp4) · 1 min 48 sec · 1280 × 720 · Silent

This walkthrough follows a fictional patient in a visible Microsoft Edge session with an isolated test database.

| Time | What you'll see |
| --- | --- |
| 0:03 | Sign in and open the dashboard |
| 0:10 | Enter measurements, check live ranges and select symptoms |
| 0:28 | Review the ML prediction, precautions and saved results |
| 0:40 | Edit the patient profile, review health information and reopen a previous report |
| 1:02 | Select a hospital and complete outpatient registration |
| 1:18 | Verify a simulated UPI payment |
| 1:29 | Open the confirmed visit from the profile and download the PDF receipt |

## What you can do

| Area | Actions |
| --- | --- |
| Account | Register, sign in and sign out. The overview lists recent reports and visits. |
| Profile | View email, patient ID and join date. Edit your name, mobile, birth date, gender, address, conditions, allergies and medications. Open previous reports, bookings and receipts. |
| Health check | Enter measurements and six symptoms. Compare live reading labels against expandable adult reference ranges. |
| Results | Review the possible match, reported symptoms, precautions, urgent warnings and source links. Reopen a saved check from your account. |
| Hospital directory | Filter by district, name or specialty. View example fees and an optional Google map. |
| Outpatient visits | Book directly or start from a report to attach that check. Resume an unpaid visit from **Visits**. |
| Payment and receipts | Simulate a scan, verify a six-digit code and download the receipt. A pending payment can be cancelled with its visit. |

## Run locally

Install Git and **Python 3.12** for the pinned dependencies. Flask serves the templates, JavaScript, CSS and API together. There is no Node build or separate frontend server.

```sh
git clone https://github.com/saiharish14/Health-Diagnosis-System.git
cd Health-Diagnosis-System/Backend
```

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

### macOS or Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [localhost:5000](http://localhost:5000/) and select **Register**. Use the same hostname throughout the session so the browser sends the correct cookies. Stop Flask with **Ctrl+C**.

On first startup, the application creates SQLite tables, seeds the hospital database and trains the classifier if the local model file is missing. The training run can take longer than subsequent starts. You can also start the same server with `python run.py`.

### Try a complete visit

1. Register a fictional account and choose **New health check**.
2. Try age 34, pressure 120/75 mmHg, fasting blood sugar 95 mg/dL and total cholesterol 180 mg/dL. Select cough and answer the remaining questions.
3. Open the report and choose **Find a hospital**. Select Guntur and a facility.
4. Complete outpatient registration with sample data, a future date and a time.
5. Choose **Simulate Mobile Scan**. Enter the displayed code within five minutes and verify the payment.
6. Download the PDF. Open **Profile** to revisit the report and visit, or **Receipts** to download it again.

## Technology stack

| Layer | Tools and role |
| --- | --- |
| Browser | HTML, CSS, vanilla JavaScript, Fetch, SVG, Jinja templates and jsPDF via CDN |
| Web server | Python, Flask, Flask blueprints, Flask-CORS and Gunicorn on Render |
| Authentication | Flask-JWT-Extended, HttpOnly access cookies, CSRF headers and Flask-Bcrypt password hashing |
| Data | SQLite, Flask-SQLAlchemy, Flask-Migrate, Alembic and python-dotenv |
| Machine learning | NumPy, pandas, scikit-learn, StandardScaler, RandomForestClassifier and joblib |
| Testing | Python unittest, Flask test client, Requests and Playwright with Edge or Chromium |

See [requirements.txt](Backend/requirements.txt) for the runtime pins. Playwright and its browser tools are optional test dependencies.

## How the model works

[ml_model.py](Backend/ml_model.py) generates 1,000 synthetic examples, holds out 20% for evaluation and trains a 200-tree random forest. It uses age, systolic pressure, blood sugar, total cholesterol, fever, cough, fatigue, nausea, headache and shortness of breath. The scaler and classifier are saved together in `Backend/models/health_diagnosis_model.pkl`.

- Diastolic pressure and glucose timing provide context for the reading guide. They do not affect the trained classifier.
- The score reflects the model's preference among learned labels. It is not a patient's probability of illness. The severity label is assigned by condition.
- The training ages span 18–80. Evaluation on synthetic examples cannot establish medical accuracy.
- Profile health notes and free-text check notes are excluded from model inputs. The reading guide links directly to its reference sources.

## Architecture and storage

```text
Browser → Flask page routes → Jinja templates + static assets
Browser → /api/* → Flask blueprints → SQLAlchemy → SQLite
                     └─ diagnosis → scaler + random forest
```

| Path | Purpose |
| --- | --- |
| [Backend/app.py](Backend/app.py) | Flask app, page routing, database setup and model initialization |
| [Backend/routes](Backend/routes) | Authentication, diagnoses, hospitals, appointments and payments |
| [Backend/models.py](Backend/models.py) | Users, health profiles, checks, reading context, visits, registrations and payments |
| [Backend/hospital_directory.json](Backend/hospital_directory.json) | Outpatient directory and sample fees |
| [Frontend](Frontend) | Page templates, styles, browser logic and original illustrations |
| [docs](docs) | Video walkthrough and preview image |

The development database is `Backend/instance/health_diagnosis_dev.db`. Startup creates new tables and backs up older SQLite visit schemas before enabling standalone bookings. Keep database files, backups, secrets and generated model files out of Git. Only load model files you trust.

## API overview

| Endpoint | Purpose |
| --- | --- |
| `GET /api/health` | Server status and deployed Git revision |
| `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout` | Account session |
| `GET /api/auth/profile`, `PUT /api/auth/profile` | Read or edit the signed-in account |
| `POST /api/diagnosis/predict` | Run and store a check |
| `GET /api/diagnosis/history`, `GET /api/diagnosis/<id>` | Review previous reports |
| `GET /api/hospitals/directory` | Browse the outpatient directory |
| `GET /api/appointments/`, `POST /api/appointments/` | List or create bookings |
| `GET /api/payments/`, `POST /api/payments/` | List payments or initiate a simulation |
| `POST /api/payments/<id>/scan`, `POST /api/payments/<id>/verify` | Generate or verify a demo code |

Authenticated API clients can use a bearer token. Browser requests use the access cookie and send `X-CSRF-TOKEN` on writes.

## Automated tests

Run from `Backend` with the virtual environment activated. In PowerShell, activate it with `.\.venv\Scripts\Activate.ps1` or substitute `.\.venv\Scripts\python.exe` for `python` below.

```sh
python -m pip install playwright
python -m playwright install chromium ffmpeg
python -m unittest discover -s . -p "test_[bw]*.py" -v
```

The tests use an in-memory database and a temporary server. Windows defaults to Microsoft Edge. Set `BROWSER_CHANNEL=chromium` to use Playwright Chromium. To watch and record the browser test in PowerShell:

```powershell
$env:SHOW_BROWSER = "1"
$env:RECORD_BROWSER = "1"
python test_browser.py
```

The main browser recording and sample PDF go to `Backend/test-output/`. The edited MP4 above is a separate presentation cut. PDF generation needs access to the jsPDF CDN.

## Render deployment

Use a Python web service connected to the repository's `main` branch. Leave the root directory at the repository root so the build has access to both Frontend and Backend.

| Setting | Value |
| --- | --- |
| Build command | `pip install -r Backend/requirements.txt` |
| Start command | `gunicorn --chdir Backend --workers 1 --timeout 120 --bind 0.0.0.0:$PORT app:app` |
| Health check | `/api/health` |
| Auto-deploy | On Commit |

Use a supported 3.12.x Python patch version. Configure distinct random values for `SECRET_KEY` and `JWT_SECRET_KEY` in the Render environment. Without configured keys, the production process generates temporary keys and restarting invalidates sessions. Never commit a populated `.env`.

Render's default filesystem is ephemeral. A restart or deployment can erase SQLite data. For a persistent demo, mount a [persistent disk](https://render.com/docs/disks) and set `DATABASE_URL` to a SQLite file on that mount, for example `sqlite:////var/data/health.db` for a disk at `/var/data`.

If the live UI looks old, compare [the deployed revision](https://health-diagnosis-system-5vx7.onrender.com/api/health) with `git rev-parse HEAD`. If they differ, inspect the Render deployment log, linked branch and build filters. See [Render's deployment guide](https://render.com/docs/deploys).
