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
        self.page = browser.new_page(accept_downloads=True, no_viewport=self.visible)
        self.page.set_default_timeout(10000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("response", lambda r: print(r.status, r.url.split("/api/")[1])
                     if "/api/" in r.url else None)

    def test_demo(self):
        page = self.page
        page.goto(self.url, wait_until="domcontentloaded")
        page.click('[href="diagnosis.html"]')
        page.click("#diagnosisForm [type=submit]")
        expect(page.locator("#authError")).to_contain_text("Sign in")
        page.click("#toggleAuth")
        page.fill("#firstName", "Test")
        page.fill("#lastName", "Patient")
        page.fill("#accountEmail", "sample@example.invalid")
        page.fill("#accountPassword", "only-for-this-test")
        page.click("#authForm [type=submit]")
        page.click("#signOut")
        page.fill("#accountEmail", "sample@example.invalid")
        page.fill("#accountPassword", "only-for-this-test")
        page.click("#authForm [type=submit]")
        expect(page.locator("#signedIn")).to_be_visible()
        page.select_option("[name=district]", label="Guntur")
        for name, value in dict(age=34, bp=120, sugar=95, cholesterol=180).items():
            page.fill(f"[name={name}]", str(value))
        for key in ("cough", "fever", "nausea", "fatigue", "breath", "headache"):
            page.check(f'[name={key}][value="{int(key == "cough")}"]')
        page.fill("[name=extra]", "Sample only")
        submit = page.locator("#diagnosisForm [type=submit]")
        page.fill("[name=age]", "121")
        submit.click()
        expect(page.locator("#diagnosisError")).to_contain_text("120")
        expect(page.locator("#prediction")).to_have_count(0)
        page.fill("[name=age]", "34")
        with page.expect_response("**/api/diagnosis/predict") as response:
            submit.click()
        self.assertEqual(response.value.status, 200)
        result = response.value.json()
        disease = result["predicted_disease"]
        expect(page.locator("#prediction")).to_have_text(disease)
        expect(page.locator("#severity")).to_have_text(result["severity_level"])
        expect(page.locator("#confidence")).to_have_text(f"{result['confidence_score']*100:.1f}%")
        with self.app.app_context():
            record = Diagnosis.query.one()
            self.assertEqual(record.id, result["diagnosis_id"])
            self.assertEqual(record.predicted_disease, disease)
            self.assertEqual(record.additional_notes, "Sample only")
        # A failed submission must invalidate the previous success and block booking.
        endpoint = "**/api/diagnosis/predict"
        page.route(endpoint, lambda route: route.abort(), times=1)
        submit.click()
        expect(page.locator("#diagnosisError")).to_contain_text("Could not reach")
        expect(page.locator("#prediction")).to_have_count(0)
        expect(page.locator("#recommendedHospitals")).to_be_hidden()
        page.route(endpoint, lambda route: route.fulfill(
            status=401, json={"error": "Token has expired"}), times=1)
        submit.click()
        expect(page.locator("#authError")).to_contain_text("expired")
        page.fill("#accountPassword", "only-for-this-test")
        page.click("#authForm [type=submit]")
        expect(page.locator("#signedIn")).to_be_visible()
        with page.expect_response(endpoint) as retry:
            submit.click()
        self.assertEqual(retry.value.status, 200)
        diagnosis_id = retry.value.json()["diagnosis_id"]
        expect(page.locator("#prediction")).to_have_text(disease)
        with self.app.app_context():
            self.assertEqual(Diagnosis.query.count(), 2)
        print("Prediction saved and matched", flush=True)
        page.locator("#hospitalsList [data-index]").first.click()
        expect(page.locator("#age")).to_have_value("34")
        self.assertIn(disease, page.input_value("#diagnosisSummary"))
        self.assertTrue(page.input_value("#hospitalName"))
        page.fill("#name", "Test Patient")
        page.select_option("#gender", "Other")
        page.fill("#email", "sample@example.invalid")
        page.fill("#contact", "9000000000")
        page.fill("#date", str(date.today()+timedelta(days=2)))
        page.fill("#time", "11:00")
        page.fill("#address", "Sample address")
        page.click("button[type=submit]")
        expect(page.locator("#simulateScanBtn")).to_be_visible()
        with self.app.app_context():
            visit = OPRegistration.query.one()
            self.assertEqual(visit.patient["name"], "Test Patient")
            self.assertEqual(visit.diagnosis_id, diagnosis_id)
            self.assertEqual(visit.payment.amount, visit.fee)
            self.assertEqual(visit.payment.payment_status, "pending")
        page.reload(wait_until="domcontentloaded")
        page.click("#simulateScanBtn")
        expect(page.locator("#mobileVerificationCode")).to_be_visible()
        code = page.inner_text("#mobileVerificationCode")
        page.click("#closePaymentModal")
        page.fill("#verificationCodeInput", "999999" if code != "999999" else "000000")
        page.click("#verifyPaymentBtn")
        expect(page.locator("#verificationCodeError")).to_contain_text("Invalid")
        with self.app.app_context():
            self.assertEqual(Payment.query.one().payment_status, "pending")
        page.fill("#verificationCodeInput", code)
        page.click("#verifyPaymentBtn")
        expect(page.locator("#opDiagnosedIssue")).to_have_text(disease, timeout=18000)
        expect(page.locator("#opSeverity")).to_have_text(result["severity_level"])
        with self.app.app_context():
            self.assertEqual(Appointment.query.one().status, "confirmed")
            payment = Payment.query.one()
            self.assertEqual(payment.payment_status, "completed")
            expect(page.locator("#opTransactionId")).to_have_text(payment.transaction_id)
        self.assertEqual(page.evaluate("localStorage.length + sessionStorage.length"), 0)
        print("Registration, payment simulation and receipt matched", flush=True)
        if self.visible:
            page.locator("#opAppointmentNumber").scroll_into_view_if_needed()
            page.wait_for_timeout(3500)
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
            expect(fresh.locator("#visitError")).to_contain_text("Sign in")
            expect(fresh.locator("#opSheet")).to_be_hidden()
            fresh.goto(self.url + "/diagnosis", wait_until="domcontentloaded")
            fresh.fill("#accountEmail", "sample@example.invalid")
            fresh.fill("#accountPassword", "only-for-this-test")
            fresh.click("#authForm [type=submit]")
            expect(fresh.locator("#signedIn")).to_be_visible()
            fresh.goto(self.url + "/receipt", wait_until="domcontentloaded")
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
        page.goto(self.url + "/about", wait_until="domcontentloaded")
        self.assertFalse(self.errors, self.errors)


if __name__ == "__main__":
    unittest.main()
