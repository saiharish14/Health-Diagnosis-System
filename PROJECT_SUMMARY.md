# Health Diagnosis System

This prototype helps a visitor enter symptoms and health measurements, review a model prediction, find a hospital, register for an outpatient visit, go through a payment demonstration and download a PDF receipt.

## How the pieces fit together

**Browser workflow.** Separate login and registration pages lead to the dashboard. Results explain possible matches, reported symptoms, precautions and urgent warning signs. Patients can book from a specific report or directly through the directory without sharing a check.

**Server workflow.** Flask exposes five groups of JSON APIs. SQLite stores users, diagnoses, hospitals, appointments, OP registrations and payments. The API validates the facility fee, verifies the simulated payment code and confirms the appointment. Receipts are generated from completed visit payments.

**Limits.** The model learns from synthetic examples. The project provides no evidence of clinical validation. A receipt reflects a demo transaction and cannot establish that a hospital accepted a booking or that a bank settled a payment. The payment API simulates transactions and refunds.

## Technology stack

| Layer | Technologies and use |
| --- | --- |
| Interface | HTML5, CSS3, vanilla JavaScript, DOM events, Fetch, JSON and cookie authentication. No frontend build step is declared. |
| External resources | jsPDF via cdnjs and an optional Google Maps iframe. |
| Server | Python 3, Flask 2.3.3, Flask templates (Jinja), blueprints and HTTP/JSON endpoints. Flask-CORS 4.0.0 handles cross-origin access. |
| Persistence | SQLite by default, in-memory SQLite for tests, Flask-SQLAlchemy 3.0.5 for ORM access and Flask-Migrate 4.0.5 for migration support. A local startup upgrade supports direct bookings. |
| Authentication and configuration | Flask-JWT-Extended 4.5.3 for tokens, Flask-Bcrypt 1.0.1 for password hashing and python-dotenv 1.0.0 for environment settings. |
| Machine learning | NumPy 2.1.2, pandas 2.2.3 and scikit-learn 1.5.2 for synthetic data, train/test splitting, StandardScaler, RandomForestClassifier and evaluation. Joblib is imported for persistence and has no separate pin. |
| Development and checks | Git, Python virtual environment, Requests 2.31.0 and Python smoke-test scripts and Playwright browser automation. |
| Declared tools | Marshmallow 3.20.1 and email-validator 2.0.0 are listed without direct imports in the app. Gunicorn 23.0.0 is listed for WSGI deployment. The local launcher uses Flask. |

## File reference

The following tables cover the source files and assets. Each filename opens the source.


### Repository root

| File | Purpose |
| --- | --- |
| [.gitignore](.gitignore) | Excludes secrets, databases, environments, caches, logs and editor files from Git. |

### Backend

| File | Purpose |
| --- | --- |
| [README.md](Backend/README.md) | Documents backend setup, API usage, migrations and deployment. |
| [app.py](Backend/app.py) | Creates Flask app, registers five blueprints, serves pages and assets, handles errors and health checks, and defines model initialization. |
| [config.py](Backend/config.py) | Defines development, production and testing settings including database URLs and JWT configuration. |
| [env\_example.txt](Backend/env_example.txt) | Provides a template for local environment variables. |
| [ml\_model.py](Backend/ml_model.py) | Generates 1,000 synthetic training records, scales features, trains and evaluates a random forest, predicts outcomes and saves or loads model state. |
| [hospital_directory.json](Backend/hospital_directory.json) | Outpatient facilities and available demo fees by district. |
| [utils/upgrade_visits.py](Backend/utils/upgrade_visits.py) | Backs up and upgrades the existing SQLite visit schema. |
| [models.py](Backend/models.py) | Defines User, HealthProfile, Diagnosis, ReadingContext, Hospital, Appointment, OPRegistration and Payment tables, password helpers and JSON serialization. |
| [quick\_test.py](Backend/quick_test.py) | Checks the running server's health, home and hospital pages. |
| [requirements.txt](Backend/requirements.txt) | Pins the 14 direct Python requirements listed above. |
| [reset\_database.py](Backend/reset_database.py) | Rebuilds and reseeds the database. Running this can erase existing records. |
| [routes/\_\_init\_\_.py](Backend/routes/__init__.py) | Marks the routes directory as a Python package. |
| [routes/appointments.py](Backend/routes/appointments.py) | Implements /api/appointments for availability, booking, retrieval, updates, confirmation and cancellation. |
| [routes/auth.py](Backend/routes/auth.py) | Implements /api/auth for registration, login, logout, profiles and password changes. |
| [routes/diagnosis.py](Backend/routes/diagnosis.py) | Implements /api/diagnosis for model predictions, recommendations, history and record updates. |
| [routes/hospitals.py](Backend/routes/hospitals.py) | Implements /api/hospitals using sample data and Haversine distance for nearby searches. |
| [routes/payments.py](Backend/routes/payments.py) | Implements /api/payments for transaction records, simulated processing and refunds, status changes and webhooks. |
| [test_browser.py](Backend/test_browser.py) | Playwright browser test through PDF download. |
| [test_workflow.py](Backend/test_workflow.py) | Flask API workflow regression test. |
| [run.py](Backend/run.py) | Provides an alternate development server launcher on port 5000. |
| [test\_css.py](Backend/test_css.py) | Checks stylesheet delivery and home page HTML over HTTP. |
| [test\_frontend.py](Backend/test_frontend.py) | Probes health and hospital APIs plus home and hospital pages. |
| [test\_server.py](Backend/test_server.py) | Checks imports, app creation, database models, machine learning and routes. |
| [train\_model.py](Backend/train_model.py) | Runs a separate five-record random forest demonstration without saving a model. |
| [utils/\_\_init\_\_.py](Backend/utils/__init__.py) | Marks the utilities directory as a Python package. |
| [utils/seed\_data.py](Backend/utils/seed_data.py) | Populates the database with sample hospitals. |

### Frontend

| File | Purpose |
| --- | --- |
| [base.html](Frontend/base.html) | Shared page layout, navigation and account actions. |
| [shortcuts.html](Frontend/shortcuts.html) | Shortcuts shared by the homepage and dashboard. |
| [profile.html](Frontend/profile.html) | Signed-in profile, self-reported health information, reports and visits. |
| [js/profile.js](Frontend/js/profile.js) | Displays and updates personal and health details. |
| [images/favicon.svg](Frontend/images/favicon.svg) | Shared tab and header icon. |
| [login.html](Frontend/login.html) | Sign-in page. |
| [register.html](Frontend/register.html) | Account creation form. |
| [dashboard.html](Frontend/dashboard.html) | Recent checks and visits. |
| [appointments.html](Frontend/appointments.html) | Visit list with payment and receipt links. |
| [results.html](Frontend/results.html) | Saved checks and individual reports. |
| [js/portal.js](Frontend/js/portal.js) | Account actions and lists of saved records. |
| [ranges.html](Frontend/ranges.html) | Shared reading guide for the health check and report. |
| [js/ranges.js](Frontend/js/ranges.js) | Live reading labels, timing checks and reference links. |
| [js/results.js](Frontend/js/results.js) | Explanations, precautions, reading-specific prompts and source links. |
| [images/checkup.svg](Frontend/images/checkup.svg) | Original checkup illustration. |
| [about.html](Frontend/about.html) | Explains the project to visitors. |
| [css/style.css](Frontend/css/style.css) | Provides shared page layouts, typography, backgrounds and component styling. |
| [diagnosis.html](Frontend/diagnosis.html) | Patient measurements, symptoms and notes. |
| [hospitals.html](Frontend/hospitals.html) | Contains hospital listings, filters, embedded maps and selection logic for registration. |
| [images/background.webp](Frontend/images/background.webp) | Bundled WebP background with no direct reference found. |
| [images/diagnostic.jpg](Frontend/images/diagnostic.jpg) | Bundled JPEG illustration with no direct reference found. |
| [images/gpay-qr-code.jpeg](Frontend/images/gpay-qr-code.jpeg) | Unused QR asset. The payment demo does not require a real QR scan. |
| [images/health.webp](Frontend/images/health.webp) | Legacy background asset. |
| [index.html](Frontend/index.html) | Landing page and entry point to the patient workflow. |
| [js/api.js](Frontend/js/api.js) | Makes authenticated API calls and formats visit details. |
| [js/diagnosis.js](Frontend/js/diagnosis.js) | Submits the health check and opens the saved report. |
| [js/hospital-data.js](Frontend/js/hospital-data.js) | Fetches the server directory for all hospital views. |
| [js/hospitals.js](Frontend/js/hospitals.js) | Filters directory listings and passes an optional report to registration. |
| [js/script.js](Frontend/js/script.js) | Loads paid visits from the API and renders receipts, history and PDFs. |
| [op\_registration.html](Frontend/op_registration.html) | Collects outpatient and visit details, carries forward diagnosis and hospital selection, and saves registration data. |
| [payment.html](Frontend/payment.html) | Loads the visit and requests simulated scan and verification through the payment API. |
| [receipt.html](Frontend/receipt.html) | Provides the receipt and history interface and loads jsPDF and the shared script. |

## Local files outside Git

Backend/.env holds local settings. Backend/instance/health_diagnosis_dev.db is the development database. Backend/venv/ contains installed Python packages. The __pycache__, .pytest_cache, .idea and .git directories contain generated files, editor settings or repository metadata. Their individual contents are excluded from the source inventory. PROJECT_SUMMARY.md is this guide.
