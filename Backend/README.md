# Health Diagnosis System - Backend

A comprehensive Flask-based backend API for a health diagnosis system with machine learning capabilities, user authentication, hospital management, appointment booking, and payment processing.

## Browser workflow and tests

Start Flask with `python app.py` from Backend, then visit the [patient portal](http://localhost:5000/).
Create a test account or sign in. The browser uses an HttpOnly JWT cookie and sends
the CSRF value in the X-CSRF-TOKEN header for writes. API clients can also use Bearer tokens.
Use the same hostname across pages. The model uses synthetic data. Use sample details only.

Login and registration have separate pages at /login and /register. After sign-in, /dashboard
lists recent checks and visits. Use /results to reopen a saved check and its general precautions.
The model score describes the model output and is not an estimate of personal disease risk.

A visit started from /hospitals does not attach a diagnosis. Use the hospital link in a report
to include that check. Visit /appointments to resume payment and /receipt to download receipts.
On first startup with the prior SQLite schema, the local launcher saves a .before-direct-booking.db
backup before allowing the diagnosis reference to be empty. Protect this backup like the database.

The live guide and saved reports share the same adult reference ranges. Optional diastolic
pressure and glucose test timing are saved separately from the ML inputs in the reading_context
table. Start the local server once with python app.py to create this table. Historical records
remain usable without these fields. The ranges are educational and do not diagnose disease.

The directory at `GET /api/hospitals/directory` supplies facility keys and demo fees.
Entries without a fee use Rs. 400. The OP form posts the facility key, optional diagnosis ID, patient and
slot details to `POST /api/appointments/`. The server creates an appointment and a linked
OP registration. SQLite stores the visit and the simulation state.

Opening the payment page creates or resumes a pending UPI simulation using
`POST /api/payments/`. The scan and verify actions use `POST /api/payments/<id>/scan`
and `POST /api/payments/<id>/verify`. Codes expire after five minutes. The demo displays
its own code and does not contact any payment provider. Receipts use the signed-in
account's completed payments. Previous local-only records are not imported.

Run the following commands from Backend with the application's Python environment active.
The browser test uses Edge on Windows. On other systems install Chromium with
`python -m playwright install chromium`. The PDF download requires access to the jsPDF CDN.

```sh
python -m pip install playwright
python test_workflow.py
python test_browser.py
```

Both tests use in-memory SQLite. The browser test launches its own temporary Flask server.

To watch the test in a visible Edge window from PowerShell, run the following from Backend.
This mode saves the synthetic receipt in `test-output/demo-receipt.pdf`.
For optional video capture, first run `python -m playwright install ffmpeg` and set
`$env:RECORD_BROWSER = "1"` in the same terminal. Playwright saves the main test page to
`test-output/portal-run.webm`. The separate browser context that checks receipt recovery is excluded.

```powershell
$env:SHOW_BROWSER = "1"
python test_browser.py
```

## Features

- **User Authentication**: JWT-based authentication with user registration, login, and profile management
- **Health Diagnosis**: ML-powered disease prediction based on symptoms and vitals
- **Hospital Management**: Search and filter hospitals by location, specialization, and type
- **Appointment Booking**: OP registration with available slot management
- **Payment Processing**: Integrated payment system with multiple payment methods
- **Database Management**: SQLAlchemy ORM with SQLite database
- **API Documentation**: RESTful API with comprehensive endpoints

## Technology Stack

- **Framework**: Flask 2.3.3
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: JWT (Flask-JWT-Extended)
- **Machine Learning**: scikit-learn with RandomForestClassifier
- **Data Processing**: pandas, numpy
- **Security**: Flask-Bcrypt for password hashing
- **CORS**: Flask-CORS for cross-origin requests

## Project Structure

```
Backend/
├── app.py                 # Main application file
├── config.py             # Configuration settings
├── models.py             # Database models
├── ml_model.py           # Machine learning model
├── requirements.txt      # Python dependencies
├── routes/               # API route blueprints
│   ├── __init__.py
│   ├── auth.py          # Authentication routes
│   ├── diagnosis.py     # Diagnosis routes
│   ├── hospitals.py     # Hospital management routes
│   ├── appointments.py  # Appointment booking routes
│   └── payments.py      # Payment processing routes
├── utils/               # Utility functions
│   ├── __init__.py
│   └── seed_data.py     # Database seeding
└── models/              # ML model storage
    └── health_diagnosis_model.pkl
```

## Installation & Setup

### 1. Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### 2. Clone and Setup

```bash
# Navigate to the backend directory
cd "Health Diagnosis System/Backend"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy environment template
copy env_example.txt .env

# Edit .env file with your configuration
# Update SECRET_KEY, JWT_SECRET_KEY, and other settings
```

### 4. Database Setup

```bash
# Initialize database
python app.py

# The database will be created automatically with sample data
```

### 5. Run the Application

```bash
# Start the Flask development server
python app.py

# The API will be available at http://localhost:5000
```

## API Endpoints

### Authentication (`/api/auth`)

- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/profile` - Get user profile
- `PUT /api/auth/profile` - Update user profile
- `PUT /api/auth/change-password` - Change password
- `POST /api/auth/logout` - User logout

### Diagnosis (`/api/diagnosis`)

- `POST /api/diagnosis/predict` - Predict disease from symptoms
- `GET /api/diagnosis/history` - Get diagnosis history
- `GET /api/diagnosis/{id}` - Get specific diagnosis
- `PUT /api/diagnosis/{id}/update` - Update diagnosis

### Hospitals (`/api/hospitals`)

- `GET /api/hospitals/` - Get hospitals with filtering
- `GET /api/hospitals/{id}` - Get specific hospital
- `GET /api/hospitals/nearby` - Get nearby hospitals
- `GET /api/hospitals/search` - Search hospitals
- `GET /api/hospitals/specializations` - Get specializations
- `GET /api/hospitals/cities` - Get cities with hospitals

### Appointments (`/api/appointments`)

- `POST /api/appointments/` - Create appointment
- `GET /api/appointments/` - Get user appointments
- `GET /api/appointments/{id}` - Get specific appointment
- `PUT /api/appointments/{id}` - Update appointment
- `PUT /api/appointments/{id}/cancel` - Cancel appointment
- `PUT /api/appointments/{id}/confirm` - Confirm appointment
- `GET /api/appointments/available-slots` - Get available slots

### Payments (`/api/payments`)

- `POST /api/payments/` - Create payment
- `GET /api/payments/` - Get payment history
- `GET /api/payments/{id}` - Get specific payment
- `PUT /api/payments/{id}/status` - Update payment status
- `POST /api/payments/{id}/refund` - Process refund
- `POST /api/payments/webhook` - Payment webhook

## Machine Learning Model

The system uses a RandomForestClassifier trained on synthetic medical data to predict diseases based on:

### Input Features:
- Age
- Blood Pressure
- Blood Sugar
- Cholesterol
- Symptoms (Fever, Cough, Fatigue, Nausea, Headache, Shortness of Breath)

### Predicted Diseases:
- Common Cold
- Flu
- Heart Disease
- Diabetes
- Hypertension
- Respiratory Infection
- Gastroenteritis
- Migraine
- Anxiety
- Healthy

### Model Performance:
- Accuracy: ~85-90% on synthetic data
- Confidence scores provided for predictions
- Severity levels assigned to each prediction

## Database Schema

### Users Table
- User authentication and profile information
- Password hashing with bcrypt
- Timestamps for creation and updates

### Diagnoses Table
- Stores diagnosis results and patient data
- JSON storage for symptoms
- Confidence scores and severity levels

### Hospitals Table
- Hospital information with location data
- Specializations and services
- Contact information and timings

### Appointments Table
- Appointment booking and management
- Status tracking (scheduled, confirmed, completed, cancelled)
- Hospital and user relationships

### Payments Table
- Payment transaction records
- Multiple payment methods support
- Gateway integration ready

## Security Features

- JWT token-based authentication
- Password hashing with bcrypt
- Input validation and sanitization
- CORS configuration
- Error handling with proper HTTP status codes
- SQL injection prevention with SQLAlchemy ORM

## Development

### Adding New Features

1. Create new route blueprint in `routes/` directory
2. Add corresponding database models in `models.py`
3. Register blueprint in `app.py`
4. Update API documentation

### Database Migrations

```bash
# Initialize migrations (first time only)
flask db init

# Create migration
flask db migrate -m "Description of changes"

# Apply migration
flask db upgrade
```

### Testing

```bash
# Run tests (when implemented)
python -m pytest tests/

# Test specific endpoint
curl -X GET http://localhost:5000/api/health
```

## Deployment

### Production Configuration

1. Update `config.py` for production settings
2. Set environment variables
3. Use production database (PostgreSQL recommended)
4. Configure reverse proxy (nginx)
5. Use WSGI server (gunicorn)

### Environment Variables

```bash
export FLASK_ENV=production
export SECRET_KEY=your-production-secret-key
export DATABASE_URL=postgresql://user:pass@localhost/health_db
export JWT_SECRET_KEY=your-jwt-secret-key
```

## API Usage Examples

### User Registration

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Disease Prediction

```bash
curl -X POST http://localhost:5000/api/diagnosis/predict \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "age": 35,
    "bp": 120,
    "sugar": 100,
    "cholesterol": 200,
    "fever": 1,
    "cough": 0,
    "fatigue": 1,
    "nausea": 0,
    "headache": 1,
    "breath": 0
  }'
```

### Get Hospitals

```bash
curl -X GET "http://localhost:5000/api/hospitals/?city=Bangalore&type=Private"
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**: Check database URL in configuration
2. **JWT Token Error**: Verify JWT_SECRET_KEY is set
3. **CORS Error**: Update CORS_ORIGINS in configuration
4. **ML Model Error**: Ensure model file exists or retrain model

### Logs

Check application logs for detailed error information:

```bash
# Run with debug mode
python app.py
```

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with proper testing
4. Submit pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please contact the development team or create an issue in the repository.



