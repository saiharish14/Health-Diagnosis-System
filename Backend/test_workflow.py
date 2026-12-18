"""End-to-end API checks using only an in-memory database."""
from datetime import date, timedelta
import unittest

from app import create_app, db
from utils.seed_data import seed_database


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            seed_database()
        self.client = app.test_client()

    def test_patient_workflow(self):
        for page in ('/profile','/diagnosis','/appointments','/dashboard','/results','/op_registration','/payment','/receipt'):
            response = self.client.get(page)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/login?', response.location)
        for page in ('/', '/login', '/register', '/hospitals', '/about', '/api/health', '/api/hospitals/',
                     '/api/hospitals/nearby?lat=16.30&lon=80.43'):
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 200)

        credentials = dict(email='test@example.org', password='test-only-123')
        registration = self.client.post('/api/auth/register', json={
            **credentials, 'first_name': 'Sample', 'last_name': 'Patient'})
        self.assertEqual(registration.status_code, 201, registration.json)
        login = self.client.post('/api/auth/login', json=credentials)
        self.assertEqual(login.status_code, 200, login.json)
        predict = '/api/diagnosis/predict'
        vitals = dict(age=30, bp=115, sugar=90, cholesterol=180)
        self.assertEqual(self.client.post(predict, json=vitals).status_code, 401)
        self.client.environ_base['HTTP_AUTHORIZATION'] = 'Bearer ' + login.json['access_token']
        self.assertEqual(self.client.post(predict, json={}).status_code, 400)
        response = self.client.post(predict, json=vitals)
        self.assertEqual(response.status_code, 200, response.json)
        result = response.json
        probabilities = result['all_probabilities']
        self.assertAlmostEqual(sum(probabilities.values()), 1)
        self.assertEqual(result['predicted_disease'], max(probabilities, key=probabilities.get))
        history = self.client.get('/api/diagnosis/history')
        self.assertEqual(history.status_code, 200, history.json)
        self.assertEqual(history.json['diagnoses'][0]['id'], result['diagnosis_id'])

        booking = self.client.post('/api/appointments/', json={
            'hospital_id': 1, 'appointment_date': str(date.today() + timedelta(days=1)),
            'appointment_time': '11:00', 'department': 'General Medicine'})
        self.assertEqual(booking.status_code, 201, booking.json)
        payment = self.client.post('/api/payments/', json={
            'appointment_id': booking.json['appointment']['id'],
            'amount': 100, 'payment_method': 'upi'})
        self.assertEqual(payment.status_code, 201, payment.json)
        for path in ('/api/auth/profile', '/api/appointments/', '/api/payments/'):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, response.json)


    def test_registration_ownership_and_cancellation(self):
        def register(client, email):
            response = client.post('/api/auth/register', json={
                'email': email, 'password': 'only-in-tests',
                'first_name': 'Sample', 'last_name': 'Patient'})
            client.environ_base['HTTP_AUTHORIZATION'] = 'Bearer ' + response.json['access_token']

        owner = self.client
        other = owner.application.test_client()
        register(owner, 'owner@example.invalid')
        register(other, 'other@example.invalid')
        self.assertEqual(owner.put('/api/auth/profile', json={'phone': 'invalid'}).status_code, 400)
        self.assertEqual(owner.put('/api/auth/profile', json={'conditions': 'Test only'}).status_code, 200)
        self.assertEqual(owner.get('/api/auth/profile').json['health']['conditions'], 'Test only')
        self.assertEqual(other.get('/api/auth/profile').json['health'], {})
        result = owner.post('/api/diagnosis/predict', json=dict(
            age=30, bp=115, sugar=90, cholesterol=180)).json
        facility = owner.get('/api/hospitals/directory').json['Guntur'][0]
        fields = dict(facility=facility['key'], diagnosis_id=result['diagnosis_id'],
                      patient=dict(name='Demo', email='demo@example.invalid', gender='Other',
                                   contact='9000000000', address='Sample'),
                      appointment_date=str(date.today()+timedelta(days=3)),
                      appointment_time='11:20', department='General Medicine')
        self.assertEqual(other.post('/api/appointments/', json=fields).status_code, 404)
        booking = owner.post('/api/appointments/', json=fields).json['appointment']
        path = f"/api/appointments/{booking['id']}"
        self.assertEqual(other.get(path).status_code, 404)
        self.assertEqual(owner.post('/api/appointments/', json=fields).status_code, 409)
        data = dict(appointment_id=booking['id'], payment_method='upi', amount=1)
        self.assertEqual(owner.post('/api/payments/', json=data).status_code, 400)
        data['amount'] = facility['opCost']
        payment = owner.post('/api/payments/', json=data).json['payment']
        endpoint = f"/api/payments/{payment['id']}"
        self.assertEqual(other.get(endpoint).status_code, 404)
        self.assertEqual(other.post(endpoint+'/scan', json={}).status_code, 404)
        self.assertEqual(other.get('/api/payments/?visits=1').json['payments'], [])
        self.assertEqual(owner.put(endpoint+'/status', json={'status':'completed'}).status_code, 409)
        code = owner.post(endpoint+'/scan', json={}).json
        self.assertEqual(other.post(endpoint+'/verify', json=code).status_code, 404)
        self.assertEqual(owner.put(path+'/cancel', json={}).status_code, 200)
        self.assertEqual(owner.post(endpoint+'/verify', json=code).status_code, 409)
        self.assertEqual(owner.get(endpoint).json['payment_status'], 'cancelled')


if __name__ == '__main__':
    unittest.main()
