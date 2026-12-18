"""Run with python test_browser.py and Playwright using an isolated database and browser."""
from datetime import date, timedelta
import logging
import os
from pathlib import Path
from threading import Thread
import unittest

from playwright.sync_api import sync_playwright, expect
from werkzeug.serving import make_server

from app import create_app, db
from models import Diagnosis, Appointment, Payment, OPRegistration
from utils.seed_data import seed_database


class BrowserWorkflow(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        with self.app.app_context():
            db.create_all()
            seed_database()
        logging.getLogger("werkzeug").setLevel(logging.ERROR)
        server = make_server("127.0.0.1", 0, self.app, threaded=True)
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_port}"
        driver = sync_playwright().start()
        self.addCleanup(driver.stop)
        channel = os.getenv("BROWSER_CHANNEL", "msedge" if os.name == "nt" else "chromium")
        self.visible = os.getenv("SHOW_BROWSER") == "1"
        browser = driver.chromium.launch(
            channel=channel, headless=not self.visible,
            slow_mo=900 if self.visible else 0,
            args=["--start-maximized"] if self.visible else [],
        )
        self.addCleanup(browser.close)
        self.recording = os.getenv('RECORD_BROWSER') == '1'
        if self.recording:
            folder = Path(__file__).parent / 'test-output'
            size = {'width': 1280, 'height': 720}
            self.page = browser.new_page(accept_downloads=True, viewport=size,
                                         record_video_dir=str(folder / 'raw'), record_video_size=size)
            def save_recording():
                self.page.close()
                self.page.video.save_as(folder / 'portal-run.webm')
            self.addCleanup(save_recording)
        else:
            self.page = browser.new_page(accept_downloads=True, no_viewport=self.visible)
        self.page.set_default_timeout(10000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("response", lambda r: print(r.status, r.url.split("/api/")[1])
                     if "/api/" in r.url else None)

    def show(self, selector, duration=1500):
        if self.visible:
            self.page.locator(selector).first.evaluate(
                "el => el.scrollIntoView({block:'center', behavior:'smooth'})")
            self.page.wait_for_timeout(duration)

    def test_demo(self):
        page = self.page
        page.goto(self.url, wait_until="domcontentloaded")
        self.show(".hero")
        page.click('.account [href="/register"]')
        page.fill("#firstName", "Test")
        page.fill("#lastName", "Patient")
        page.fill("#accountEmail", "sample@example.invalid")
        page.fill("#accountPassword", "only-for-this-test")
        page.click("#authForm [type=submit]")
        page.click("#signOut")
        self.show("#accountEmail")
        page.fill("#accountEmail", "sample@example.invalid")
        page.fill("#accountPassword", "only-for-this-test")
        page.click("#authForm [type=submit]")
        expect(page.locator("#welcome")).to_contain_text("Test")
        self.show("#welcome", 1900)
        page.click('nav a[href="/diagnosis"]')
        expect(page.locator("#authForm")).to_have_count(0)
        self.show(".range-panel", 700)
        for name, value in dict(age=34, bp=120, sugar=95, cholesterol=180).items():
            page.fill(f"[name={name}]", str(value))
        page.fill('[name=diastolic]', '75')
        page.select_option('[name=glucose_timing]', 'fasting')
        expect(page.locator('#bpLevel')).to_have_text('Elevated')
        expect(page.locator('#sugarLevel')).to_have_text('Normal')
        expect(page.locator('#cholesterolLevel')).to_have_text('Desirable')
        self.show(".range-panel", 2400)
        self.show("[name=fatigue]", 750)
        for key in ("cough", "fever", "nausea", "fatigue", "breath", "headache"):
            page.check(f'[name={key}][value="{int(key == "cough")}"]')
        page.fill("[name=extra]", "Sample only")
        submit = page.locator("#diagnosisForm [type=submit]")
        self.show("#diagnosisForm [type=submit]", 1700)
        page.fill("[name=age]", "121")
        submit.click()
        expect(page.locator("#diagnosisError")).to_contain_text("120")
        expect(page.locator("#prediction")).to_have_count(0)
        page.fill("[name=age]", "34")
        endpoint = "**/api/diagnosis/predict"
        page.route(endpoint, lambda route: route.abort(), times=1)
        submit.click()
        expect(page.locator("#diagnosisError")).to_contain_text("Could not reach")
        page.route(endpoint, lambda route: route.fulfill(
            status=401, json={"error": "Token has expired"}), times=1)
        submit.click()
        expect(page.locator("#diagnosisError")).to_contain_text("expired")
        with page.expect_response(endpoint) as response:
            submit.click()
        self.assertEqual(response.value.status, 200)
        expect(page.locator("#prediction")).to_be_visible()
        with self.app.app_context():
            record = Diagnosis.query.one()
            disease = record.predicted_disease
            diagnosis_id = record.id
            severity = record.severity_level
            self.assertEqual(record.additional_notes, "Sample only")
            expect(page.locator("#prediction")).to_have_text(disease)
            expect(page.locator("#severity")).to_have_text(severity)
            expect(page.locator("#confidence")).to_have_text(f"{record.confidence_score*100:.1f}%")
        expect(page.locator("#reported")).to_contain_text("Cough")
        expect(page.locator("#precautions li")).to_have_count(3)
        self.show("#levels", 3000)
        self.show("#prediction", 2000)
        self.show("#precautions", 2500)
        page.click('nav a[href="/results"]')
        page.click('#checks a')
        expect(page.locator("#prediction")).to_have_text(disease)
        expect(page.locator('#bpLevel')).to_have_text('Elevated')
        expect(page.locator('#sugarLevel')).to_have_text('Normal')
        expect(page.locator('#cholesterolLevel')).to_have_text('Desirable')
        self.show("#rangeTitle")
        page.click(".profile-link")
        expect(page.locator("#profileName")).to_have_text("Test Patient")
        expect(page.locator("#measurements")).to_contain_text("120/75 mmHg")
        self.show("#profileName", 2400)
        page.click("#editProfile")
        page.fill("[name=phone]", "9000000000")
        page.fill("[name=date_of_birth]", str(date(date.today().year - 34, 1, 1)))
        page.fill("[name=gender]", "Other")
        page.fill("[name=address]", "Sample address")
        page.fill("[name=conditions]", "Seasonal allergies")
        page.fill("[name=allergies]", "Pollen")
        page.fill("[name=medications]", "None")
        self.show("#profileEditor [type=submit]")
        page.click("#profileEditor [type=submit]")
        expect(page.locator("#saved")).to_have_text("Profile saved")
        page.reload(wait_until="domcontentloaded")
        expect(page.locator("#value-conditions")).to_have_text("Seasonal allergies")
        expect(page.locator("#value-phone")).to_have_text("9000000000")
        self.show("#measurements", 2500)
        self.show("#value-allergies", 2300)
        self.show("#checks", 1800)
        page.click("#checks a")
        expect(page.locator("#prediction")).to_have_text(disease)
        page.click("#findCare")
        page.select_option("#districtSelect", label="Guntur")
        self.show(".hospital-card", 1800)
        page.locator("#hospitalsList [data-index]").first.click()
        expect(page.locator("#age")).to_have_value("34")
        self.assertIn(disease, page.input_value("#diagnosisSummary"))
        self.assertTrue(page.input_value("#hospitalName"))
        self.show("#hospitalName")
        self.show("#gender", 700)
        page.fill("#name", "Test Patient")
        page.select_option("#gender", "Other")
        page.fill("#email", "sample@example.invalid")
        page.fill("#contact", "9000000000")
        self.show("#date", 700)
        page.fill("#date", str(date.today()+timedelta(days=2)))
        page.fill("#time", "11:00")
        page.fill("#address", "Sample address")
        self.show("button[type=submit]")
        page.click("button[type=submit]")
        expect(page.locator("#simulateScanBtn")).to_be_visible()
        with self.app.app_context():
            visit = OPRegistration.query.one()
            self.assertEqual(visit.patient["name"], "Test Patient")
            self.assertEqual(visit.diagnosis_id, diagnosis_id)
            self.assertEqual(visit.payment.amount, visit.fee)
            self.assertEqual(visit.payment.payment_status, "pending")
        page.reload(wait_until="domcontentloaded")
        self.show("#simulateScanBtn", 2000)
        page.click("#simulateScanBtn")
        expect(page.locator("#mobileVerificationCode")).to_be_visible()
        code = page.inner_text("#mobileVerificationCode")
        self.show("#mobileVerificationCode", 1700)
        page.click("#closePaymentModal")
        self.show("#verificationCodeInput")
        page.fill("#verificationCodeInput", "999999" if code != "999999" else "000000")
        page.click("#verifyPaymentBtn")
        expect(page.locator("#verificationCodeError")).to_contain_text("Invalid")
        with self.app.app_context():
            self.assertEqual(Payment.query.one().payment_status, "pending")
        page.fill("#verificationCodeInput", "")
        self.show("#verificationCodeInput")
        page.fill("#verificationCodeInput", code)
        page.click("#verifyPaymentBtn")
        expect(page.locator("#opDiagnosedIssue")).to_have_text(disease, timeout=18000)
        expect(page.locator("#opSeverity")).to_have_text(severity)
        with self.app.app_context():
            self.assertEqual(Appointment.query.one().status, "confirmed")
            payment = Payment.query.one()
            self.assertEqual(payment.payment_status, "completed")
            expect(page.locator("#opTransactionId")).to_have_text(payment.transaction_id)
        self.assertEqual(page.evaluate("localStorage.length + sessionStorage.length"), 0)
        print("Registration, payment simulation and receipt matched", flush=True)
        page.click(".profile-link")
        expect(page.locator("#visits")).to_contain_text("Receipt")
        self.show("#visits", 2600)
        page.click('#visits a[href*="/receipt?payment="]')
        expect(page.locator("#opTransactionId")).to_have_text(payment.transaction_id)
        if self.visible:
            self.show("#opAppointmentNumber", 2400)
            self.show("#opDiagnosedIssue", 1900)
            self.show("#downloadOpBtn", 2000)
        with page.expect_download() as download:
            page.click("#downloadOpBtn")
        self.assertTrue(download.value.path().read_bytes().startswith(b"%PDF-"))
        if self.visible:
            output = Path(__file__).parent / "test-output" / "demo-receipt.pdf"
            download.value.save_as(output)
            print("Downloaded", output, flush=True)
            page.wait_for_timeout(3500)
        page.reload(wait_until="domcontentloaded")
        expect(page.locator("#opDiagnosedIssue")).to_have_text(disease)
        expect(page.locator(".receipt-history-card")).to_have_count(1)
        # A fresh browser context has no cookies, cached page data or Web Storage.
        fresh = page.context.browser.new_page()
        try:
            fresh.goto(self.url + "/receipt", wait_until="domcontentloaded")
            expect(fresh.locator("#authForm")).to_be_visible()
            expect(fresh.locator("#opSheet")).to_have_count(0)
            fresh.fill("#accountEmail", "sample@example.invalid")
            fresh.fill("#accountPassword", "only-for-this-test")
            fresh.click("#authForm [type=submit]")
            expect(fresh.locator("#opDiagnosedIssue")).to_have_text(disease)
            expect(fresh.locator("#opName")).to_have_text("Test Patient")
            with fresh.expect_download() as history_pdf:
                fresh.locator(".receipt-history-card button").first.click()
            self.assertTrue(history_pdf.value.path().read_bytes().startswith(b"%PDF-"))
        finally:
            fresh.close()
        page.goto(self.url + "/hospitals", wait_until="domcontentloaded")
        page.select_option("#districtSelect", label="Guntur")
        expect(page.locator(".hospital-card").first).to_be_visible()
        page.locator(".hospital-card .btn").first.click()
        expect(page.locator("#age")).to_be_editable()
        expect(page.locator("#linked")).to_be_hidden()
        page.fill("#age", "42")
        page.select_option("#gender", "Other")
        page.fill("#contact", "9000000000")
        page.fill("#date", str(date.today()+timedelta(days=3)))
        page.fill("#time", "13:00")
        page.fill("#address", "Another sample")
        page.click("button[type=submit]")
        expect(page.locator("#simulateScanBtn")).to_be_visible()
        page.click('nav a[href="/appointments"]')
        page.click('#visits a[href*="payment"]')
        expect(page.locator("#patientName")).to_have_text("Test Patient")
        with self.app.app_context():
            self.assertEqual(OPRegistration.query.filter_by(diagnosis_id=None).one().patient["age"], 42)
        page.set_viewport_size({"width": 375, "height": 812})
        page.goto(self.url + "/diagnosis", wait_until="domcontentloaded")
        for name, value in dict(age=36, bp=190, sugar=310, cholesterol=225).items():
            page.fill(f"[name={name}]", str(value))
        for key in ("cough", "fever", "nausea", "fatigue", "breath", "headache"):
            page.check(f'[name={key}][value="{int(key == "breath")}"]')
        expect(page.locator("#breathing")).to_be_visible()
        page.click("#diagnosisForm [type=submit]")
        expect(page.locator('#bpLevel')).to_have_text('Very high')
        expect(page.locator('#sugarLevel')).to_have_text('Very high')
        expect(page.locator('#cholesterolLevel')).to_have_text('Borderline high')
        expect(page.locator("#readingNotes p")).to_have_count(3)
        expect(page.locator("#urgentBox")).to_contain_text("shortness of breath")
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        page.goto(self.url + "/diagnosis", wait_until="domcontentloaded")
        # Boundary checks run against the same functions used by the report and form.
        categories = page.evaluate("""() => [
            [[119,79],[120,79],[119,80],[139,89],[140,80],[130,90],[181,80],[160,121]]
              .map(pair => pressure(...pair)[0]),
            [69,70,99,100,125,126].map(n => glucose(n,'fasting')[0]),
            ['unknown','nonfasting'].map(t => glucose(105,t)[0]),
            [199,200,239,240].map(n => cholesterolLevel(n)[0])
        ]""")
        self.assertEqual(categories, [
            ['Normal','Elevated','High · stage 1 range','High · stage 1 range',
             'High · stage 2 range','High · stage 2 range','Very high','Very high'],
            ['Low','Normal','Normal','Elevated','Elevated','High'],
            ['Timing matters','Timing matters'],
            ['Desirable','Borderline high','Borderline high','High']
        ])
        page.goto(self.url + "/profile", wait_until="domcontentloaded")
        expect(page.locator("#visits")).to_contain_text("Receipt")
        expect(page.locator("#checks article")).to_have_count(2)
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        page.goto(self.url + "/about", wait_until="domcontentloaded")
        self.assertFalse(self.errors, self.errors)


if __name__ == "__main__":
    unittest.main()
