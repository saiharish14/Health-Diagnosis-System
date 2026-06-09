// ----------------------------------------
// Diagnosis Form Logic
// ----------------------------------------
document.addEventListener("DOMContentLoaded", () => {
  const diagnosisForm = document.getElementById("diagnosisForm");
  if (diagnosisForm) {
    diagnosisForm.addEventListener("submit", function (e) {
      e.preventDefault();

      // Collect form data
      const formData = new FormData(diagnosisForm);
      const age = parseInt(formData.get("age"));
      const bp = parseInt(formData.get("bp"));
      const sugar = parseInt(formData.get("sugar"));
      const cholesterol = parseInt(formData.get("cholesterol"));

      let score = 0;
      const symptoms = ["fever", "cough", "fatigue", "nausea", "headache", "breath"];
      symptoms.forEach(sym => {
        score += parseInt(formData.get(sym)) || 0;
      });

      // Simple severity logic
      if (bp > 140 || sugar > 180 || cholesterol > 240) score += 1;

      let severity = "Low";
      if (score >= 3 && score <= 5) severity = "Moderate";
      else if (score > 5) severity = "High";

      // Display result
      const resultDiv = document.getElementById("result");
      resultDiv.innerHTML = `<h3>Diagnosis Severity: ${severity}</h3>
        <p>Age: ${age} | BP: ${bp} | Sugar: ${sugar} | Cholesterol: ${cholesterol}</p>`;
    });
  }

  // ----------------------------------------
  // OP Registration Form Logic
  // ----------------------------------------
  const opForm = document.getElementById("opForm");
  if (opForm) {
    opForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const form = e.target;
      const opData = {
        name: form.name.value,
        age: form.age.value,
        gender: form.gender.value,
        contact: form.contact.value,
        email: form.email.value,
        department: form.department.options[form.department.selectedIndex]?.text || form.department.value,
        doctor: form.doctor.value,
        date: form.date.value,
        time: form.time.value,
        address: form.address.value
      };
      localStorage.setItem('opData', JSON.stringify(opData));
      localStorage.setItem('paymentStatus', 'Awaiting Payment');
      localStorage.setItem('paymentDone', 'false');
      window.location.href = "payment.html";
    });
  }

  // ----------------------------------------
  // OP Receipt Display & Download Logic (receipt.html)
  // ----------------------------------------
  if (document.getElementById("opSheet")) {
    let opData = JSON.parse(localStorage.getItem('opData') || 'null');
    const opSheetDiv = document.getElementById('opSheet');
    const downloadBtn = document.getElementById('downloadOpBtn');
    const receiptHistoryList = document.getElementById('receiptHistoryList');

    const showToast = (message) => {
      let container = document.getElementById('toastContainer');
      if (!container) {
        container = document.createElement('div');
        container.id = 'toastContainer';
        container.className = 'toast-container';
        document.body.appendChild(container);
      }
      const toast = document.createElement('div');
      toast.className = 'toast';
      toast.textContent = message;
      container.appendChild(toast);
      window.setTimeout(() => toast.remove(), 2600);
    };

    const renderReceiptHistory = () => {
      if (!receiptHistoryList) return;
      let history = [];
      const historyVersion = localStorage.getItem('receiptHistoryVersion');
      if (historyVersion !== 'success-only-v2') {
        localStorage.setItem('receiptHistoryVersion', 'success-only-v2');
        localStorage.setItem('receiptHistory', '[]');
      } else {
        try { history = JSON.parse(localStorage.getItem('receiptHistory') || '[]'); } catch (_) { history = []; }
      }
      history = history.filter(item => item.createdBySuccessfulPayment === true).slice(0, 10);

      if (!history.length) {
        receiptHistoryList.innerHTML = `
          <div class="empty-state-card" style="grid-column:1/-1;">
            <h3>No Previous Receipts Found</h3>
          </div>`;
        return;
      }

      receiptHistoryList.innerHTML = history.map(item => `
        <article class="receipt-history-card">
          <span>Appointment Number</span>
          <strong>${item.appointmentNumber || 'N/A'}</strong>
          <span>Patient Name</span>
          <strong>${item.patientName || 'N/A'}</strong>
          <span>Hospital Name</span>
          <strong>${item.hospitalName || 'N/A'}</strong>
          <span>Payment Date</span>
          <strong>${item.paymentDate || 'N/A'}</strong>
          <div class="receipt-history-actions">
            <button type="button" class="btn-primary" data-view-receipt="${item.transactionId || ''}">View Receipt</button>
            <button type="button" class="btn-secondary" data-download-receipt="${item.transactionId || ''}">Download PDF</button>
          </div>
        </article>
      `).join('');
    };

    const generateHistoryPdf = (item) => {
      const { jsPDF } = window.jspdf;
      const doc = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
      doc.setFillColor(232, 247, 251);
      doc.rect(16, 16, 178, 30, "F");
      doc.setTextColor(6, 59, 99);
      doc.setFont("helvetica", "bold");
      doc.setFontSize(18);
      doc.text("Health Diagnosis Hospital", 105, 28, { align: "center" });
      doc.setFontSize(13);
      doc.text("OP Receipt History Copy", 105, 39, { align: "center" });

      const rows = [
        ["Appointment Number", item.appointmentNumber || "N/A"],
        ["Patient ID", item.patientId || "N/A"],
        ["Patient Name", item.patientName || "N/A"],
        ["Hospital Name", item.hospitalName || "N/A"],
        ["Transaction ID", item.transactionId || "N/A"],
        ["Payment Date", item.paymentDate || "N/A"]
      ];

      let y = 62;
      rows.forEach(([label, value]) => {
        doc.setTextColor(99, 115, 129);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(10);
        doc.text(label, 20, y);
        doc.setTextColor(31, 58, 77);
        doc.setFont("helvetica", "normal");
        doc.setFontSize(12);
        doc.text(String(value), 76, y);
        y += 12;
      });

      doc.setTextColor(95, 111, 122);
      doc.setFontSize(9);
      doc.text("This is a computer-generated receipt history copy.", 105, 280, { align: "center" });
      doc.save(item.pdfFilename || `${item.appointmentNumber || "OP"}_Receipt.pdf`);
    };

    if (receiptHistoryList) {
      receiptHistoryList.addEventListener('click', (event) => {
        const viewBtn = event.target.closest('[data-view-receipt]');
        const downloadHistoryBtn = event.target.closest('[data-download-receipt]');
        let history = [];
        try { history = JSON.parse(localStorage.getItem('receiptHistory') || '[]'); } catch (_) { history = []; }

        if (viewBtn) {
          const item = history.find(record => record.transactionId === viewBtn.dataset.viewReceipt);
          if (!item) return;
          opSheetDiv.innerHTML = `
            <div class="receipt-section" style="border-top:0;margin-top:0;padding-top:0;">
              <h3>Receipt History Details</h3>
              <div class="receipt-detail-grid">
                <div><span>Appointment Number</span><strong>${item.appointmentNumber || 'N/A'}</strong></div>
                <div><span>Patient ID</span><strong>${item.patientId || 'N/A'}</strong></div>
                <div><span>Patient Name</span><strong>${item.patientName || 'N/A'}</strong></div>
                <div><span>Hospital Name</span><strong>${item.hospitalName || 'N/A'}</strong></div>
                <div><span>Transaction ID</span><strong>${item.transactionId || 'N/A'}</strong></div>
                <div><span>Payment Date</span><strong>${item.paymentDate || 'N/A'}</strong></div>
              </div>
            </div>`;
          opSheetDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }

        if (downloadHistoryBtn) {
          const item = history.find(record => record.transactionId === downloadHistoryBtn.dataset.downloadReceipt);
          if (!item) return;
          downloadHistoryBtn.disabled = true;
          downloadHistoryBtn.textContent = 'Generating PDF...';
          window.setTimeout(() => {
            generateHistoryPdf(item);
            downloadHistoryBtn.disabled = false;
            downloadHistoryBtn.textContent = 'Download PDF';
          }, 500);
        }
      });
    }

    const formatDisplayDate = (value) => {
      if (!value) return "";
      if (/^\d{2}-[A-Za-z]{3}-\d{4}$/.test(value)) return value;
      const date = new Date(`${value}T00:00:00`);
      if (Number.isNaN(date.getTime())) return value;
      return date.toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
      }).replace(/ /g, '-');
    };

    const formatDisplayTime = (value) => {
      if (!value) return "";
      const date = new Date(`2000-01-01T${value}`);
      if (Number.isNaN(date.getTime())) return value;
      return date.toLocaleTimeString('en-IN', {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
      });
    };

    const formatCurrency = (value) => {
      const amount = Number(String(value || '').replace(/[^0-9.]/g, '')) || 0;
      return `Rs. ${amount.toLocaleString('en-IN')}`;
    };

    const formatNowDate = () => {
      return new Date().toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
      }).replace(/ /g, '-');
    };

    const generateAppointmentNumber = () => {
      const now = new Date();
      const datePart = [
        now.getFullYear(),
        String(now.getMonth() + 1).padStart(2, '0'),
        String(now.getDate()).padStart(2, '0')
      ].join('');
      const counterKey = `opAppointmentCounter-${datePart}`;
      const nextCounter = (Number(localStorage.getItem(counterKey)) || 0) + 1;
      localStorage.setItem(counterKey, String(nextCounter));
      return `OP-${datePart}-${String(nextCounter).padStart(3, '0')}`;
    };

    const getDiagnosisDetails = (data) => {
      const diagnosis = data.diagnosis || {};
      const symptoms = diagnosis.symptoms
        ? Object.keys(diagnosis.symptoms).filter(key => diagnosis.symptoms[key] === 1)
        : [];

      return {
        severity: diagnosis.severity || "N/A",
        issue: diagnosis.inferredIssue || data.diagnosedIssue || "N/A",
        symptoms: symptoms.length ? symptoms.join(', ') : (data.diagnosisSummaryText || "N/A")
      };
    };

    renderReceiptHistory();

    if (!opData || localStorage.getItem('paymentDone') !== 'true' || localStorage.getItem('paymentStatus') !== 'Payment Successful') {
      opSheetDiv.innerHTML = `<div class="empty-state-card">` +
        `<h2>No Receipt Available</h2>` +
        `<p>Complete your appointment and payment process to generate a receipt.</p>` +
        `<p><strong>Receipt unavailable until payment is completed.</strong></p>` +
        `</div>`;
      if (downloadBtn) downloadBtn.style.display = 'none';
    } else {
      const persistedOpData = {
        ...opData,
        appointmentNumber: opData.appointmentNumber || generateAppointmentNumber(),
        bookingDate: opData.bookingDate || formatNowDate(),
        paymentMethod: opData.paymentMethod || "UPI QR Payment",
        paymentDate: opData.paymentDate || formatNowDate(),
        paymentTime: opData.paymentTime || new Date().toLocaleTimeString('en-IN', {
          hour: '2-digit',
          minute: '2-digit',
          hour12: true
        })
      };
      opData = persistedOpData;
      localStorage.setItem('opData', JSON.stringify(opData));

      const diagnosisDetails = getDiagnosisDetails(opData);
      const transactionId = opData.transactionId || localStorage.getItem('transactionId') || "N/A";
      const paymentStatus = opData.paymentStatus || localStorage.getItem('paymentStatus') || "Awaiting Payment";
      const opFeePaid = opData.opFee ? formatCurrency(opData.opFee) : "N/A";

      const setReceiptText = (id, value) => {
        const element = document.getElementById(id);
        if (element) element.innerText = value || "N/A";
      };

      setReceiptText("opAppointmentNumber", opData.appointmentNumber);
      setReceiptText("opPatientId", opData.patientId || localStorage.getItem('patientId') || "");
      setReceiptText("opTransactionId", transactionId);
      setReceiptText("opBookingDate", opData.bookingDate);
      setReceiptText("opPaymentMethod", opData.paymentMethod);
      setReceiptText("opPaymentStatus", paymentStatus);
      setReceiptText("opPaymentDate", opData.paymentDate);
      setReceiptText("opPaymentTime", opData.paymentTime);
      setReceiptText("opHospitalName", opData.hospitalName || "");
      setReceiptText("opHospitalLocation", opData.hospitalLocation || "");
      setReceiptText("opDepartment", opData.department || "");
      setReceiptText("opDoctor", opData.doctor || "");
      setReceiptText("opWaitingTime", opData.estimatedWaitingTime || "15-30 minutes");
      setReceiptText("opName", opData.name || "");
      setReceiptText("opAge", opData.age || "");
      setReceiptText("opGender", opData.gender || "");
      setReceiptText("opContact", opData.contact || "");
      setReceiptText("opAddress", opData.address || "");
      setReceiptText("opSeverity", diagnosisDetails.severity);
      setReceiptText("opDiagnosedIssue", diagnosisDetails.issue);
      setReceiptText("opSymptoms", diagnosisDetails.symptoms);
      setReceiptText("opDate", formatDisplayDate(opData.date));
      setReceiptText("opTime", formatDisplayTime(opData.time));
      setReceiptText("opFeeAmount", opFeePaid);
      setReceiptText("opPaymentMethodDetails", opData.paymentMethod);
      setReceiptText("opTransactionReference", transactionId);

      if (downloadBtn) downloadBtn.style.display = 'block';
      const toastKey = `receiptToastShown-${transactionId}`;
      if (!sessionStorage.getItem(toastKey)) {
        showToast('Receipt Generated Successfully');
        sessionStorage.setItem(toastKey, 'true');
      }

      downloadBtn.addEventListener("click", () => {
        const originalText = downloadBtn.textContent;
        downloadBtn.disabled = true;
        downloadBtn.textContent = 'Generating PDF...';
        window.setTimeout(() => {
        const { jsPDF } = window.jspdf;
        const doc = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
        const pageWidth = doc.internal.pageSize.getWidth();
        const pageHeight = doc.internal.pageSize.getHeight();
        const margin = 16;
        const contentWidth = pageWidth - (margin * 2);
        let y = 16;

        const generatedAt = new Date().toLocaleString('en-IN', {
          day: '2-digit',
          month: 'short',
          year: 'numeric',
          hour: '2-digit',
          minute: '2-digit',
          hour12: true
        });

        const ensureSpace = (heightNeeded) => {
          if (y + heightNeeded <= pageHeight - 18) return;
          doc.addPage();
          y = 16;
        };

        const sectionHeading = (title) => {
          ensureSpace(14);
          y += 4;
          doc.setDrawColor(13, 141, 179);
          doc.setLineWidth(0.45);
          doc.line(margin, y, pageWidth - margin, y);
          y += 7;
          doc.setTextColor(13, 95, 143);
          doc.setFont("helvetica", "bold");
          doc.setFontSize(13);
          doc.text(title, margin, y);
          y += 6;
        };

        const field = (label, value, x, valueWidth) => {
          doc.setTextColor(99, 115, 129);
          doc.setFont("helvetica", "bold");
          doc.setFontSize(9);
          doc.text(label, x, y);
          doc.setTextColor(31, 58, 77);
          doc.setFont("helvetica", "normal");
          doc.setFontSize(11);
          const lines = doc.splitTextToSize(String(value || "N/A"), valueWidth);
          doc.text(lines, x, y + 5);
          return 7 + (lines.length * 4.5);
        };

        const twoColumnRows = (rows) => {
          const columnGap = 8;
          const columnWidth = (contentWidth - columnGap) / 2;
          rows.forEach(row => {
            ensureSpace(18);
            const leftHeight = field(row[0][0], row[0][1], margin, columnWidth);
            let rightHeight = 0;
            if (row[1]) rightHeight = field(row[1][0], row[1][1], margin + columnWidth + columnGap, columnWidth);
            y += Math.max(leftHeight, rightHeight, 14);
          });
        };

        const fullWidthField = (label, value) => {
          ensureSpace(18);
          const height = field(label, value, margin, contentWidth);
          y += Math.max(height, 14);
        };

        doc.setFillColor(232, 247, 251);
        doc.rect(margin, y, contentWidth, 32, "F");
        doc.setTextColor(6, 59, 99);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(20);
        doc.text("Health Diagnosis Hospital", pageWidth / 2, y + 10, { align: "center" });
        doc.setFont("helvetica", "normal");
        doc.setFontSize(11);
        doc.text("123 Wellness Avenue, Hyderabad, Telangana, India", pageWidth / 2, y + 17, { align: "center" });
        doc.setFont("helvetica", "bold");
        doc.setFontSize(14);
        doc.text("OUTPATIENT (OP) RECEIPT", pageWidth / 2, y + 26, { align: "center" });
        y += 38;

        doc.setFillColor(232, 245, 233);
        doc.rect(margin, y, contentWidth, 13, "F");
        doc.setTextColor(27, 127, 58);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(12);
        doc.text("APPOINTMENT CONFIRMED", margin + 8, y + 8.5);
        doc.text("PAYMENT VERIFIED", pageWidth - margin - 8, y + 8.5, { align: "right" });
        y += 17;

        sectionHeading("Appointment Information");
        twoColumnRows([
          [["Appointment Number", opData.appointmentNumber], ["Patient ID", opData.patientId || localStorage.getItem('patientId') || "N/A"]],
          [["Transaction ID", transactionId], ["Booking Date", opData.bookingDate]],
          [["Payment Method", opData.paymentMethod], ["Payment Status", paymentStatus]]
        ]);
        fullWidthField("Payment Completed On", `${opData.paymentDate} | ${opData.paymentTime}`);

        sectionHeading("Hospital Information");
        twoColumnRows([
          [["Hospital Name", opData.hospitalName || "N/A"], ["Hospital Location", opData.hospitalLocation || "N/A"]],
          [["Department", opData.department || "N/A"], ["Doctor Name", opData.doctor || "N/A"]],
          [["Estimated Waiting Time", opData.estimatedWaitingTime || "15-30 minutes"]]
        ]);

        sectionHeading("Patient Information");
        twoColumnRows([
          [["Patient Name", opData.name || "N/A"], ["Age", opData.age || "N/A"]],
          [["Gender", opData.gender || "N/A"], ["Contact Number", opData.contact || "N/A"]]
        ]);
        fullWidthField("Address", opData.address || "N/A");

        sectionHeading("Diagnosis Information");
        twoColumnRows([
          [["Severity", diagnosisDetails.severity], ["Diagnosed Issue", diagnosisDetails.issue]]
        ]);
        fullWidthField("Symptoms", diagnosisDetails.symptoms);

        sectionHeading("Appointment Details");
        twoColumnRows([
          [["Appointment Date", formatDisplayDate(opData.date)], ["Appointment Time", formatDisplayTime(opData.time)]]
        ]);

        sectionHeading("Payment Details");
        twoColumnRows([
          [["OP Fee Paid", opFeePaid], ["Payment Method", opData.paymentMethod]],
          [["Transaction Reference", transactionId], ["Payment Completed On", `${opData.paymentDate} | ${opData.paymentTime}`]]
        ]);

        sectionHeading("Hospital Instructions");
        const instructions = [
          "Please arrive 15 minutes before your appointment.",
          "Carry previous reports if available.",
          "Carry a valid ID proof.",
          "Contact the hospital in emergencies."
        ];
        doc.setTextColor(52, 73, 94);
        doc.setFont("helvetica", "normal");
        doc.setFontSize(10.5);
        instructions.forEach(instruction => {
          ensureSpace(7);
          doc.text(`- ${instruction}`, margin + 3, y);
          y += 6;
        });

        ensureSpace(22);
        doc.setDrawColor(220, 236, 243);
        doc.line(margin, pageHeight - 24, pageWidth - margin, pageHeight - 24);
        doc.setTextColor(95, 111, 122);
        doc.setFont("helvetica", "normal");
        doc.setFontSize(9);
        doc.text("This is a computer-generated receipt. No signature required.", pageWidth / 2, pageHeight - 18, { align: "center" });
        doc.text(`Generated: ${generatedAt}`, pageWidth / 2, pageHeight - 12, { align: "center" });

        doc.save(opData.pdfFilename || `${opData.appointmentNumber || "OP"}_Receipt.pdf`);
        downloadBtn.disabled = false;
        downloadBtn.textContent = originalText;
        }, 450);
      });
    }
  }

  // ----------------------------------------
  // Google Maps - Nearby Hospitals
  // ----------------------------------------
  if (document.getElementById("map")) {
    window.initMap = function () {
      const defaultLocation = { lat: 17.385044, lng: 78.486671 }; // Hyderabad

      const map = new google.maps.Map(document.getElementById("map"), {
        center: defaultLocation,
        zoom: 13,
      });

      const service = new google.maps.places.PlacesService(map);

      service.nearbySearch(
        {
          location: defaultLocation,
          radius: 5000,
          type: ["hospital"],
        },
        (results, status) => {
          if (status === google.maps.places.PlacesServiceStatus.OK) {
            results.forEach(place => createMarker(place, map));
          }
        }
      );

      function createMarker(place, map) {
        if (!place.geometry || !place.geometry.location) return;

        const marker = new google.maps.Marker({
          map,
          position: place.geometry.location,
          title: place.name,
        });

        const infowindow = new google.maps.InfoWindow({
          content: `<strong>${place.name}</strong><br>${place.vicinity}`,
        });

        marker.addListener("click", () => {
          infowindow.open(map, marker);
        });
      }
    };
    // Load map after window load
    window.onload = () => {
      if (typeof google !== "undefined" && google.maps) initMap();
    };
  }
});
