async function loadReceipts() {
  const list = document.getElementById('receiptHistoryList');
  const {payments} = await api('payments/?visits=1&status=completed');
  const selected = Number(new URLSearchParams(location.search).get('payment'));
  for (const payment of payments) {
    const item = visitData(payment.appointment, payment);
    const card = document.createElement('article');
    card.className = 'receipt-history-card';
    for (const [label, value] of Object.entries({
      Appointment: item.appointmentNumber, Patient: item.name,
      Hospital: item.hospitalName, Paid: item.paymentDate
    })) {
      const title = document.createElement('span');
      const text = document.createElement('strong');
      title.textContent = label;
      text.textContent = value;
      card.append(title, text);
    }
    const link = document.createElement('a');
    link.className = 'btn-primary';
    link.href = 'receipt.html?payment=' + payment.id;
    link.textContent = 'View Receipt';
    const download = document.createElement('button');
    download.className = 'btn-secondary';
    download.textContent = 'Download PDF';
    bindPdf(download, item);
    card.append(link, download);
    list.append(card);
  }
  if (!payments.length && !selected) {
    list.textContent = 'No receipts yet. Receipts appear after a simulated payment.';
    document.getElementById('opSheet').remove();
    return;
  }
  const payment = selected ? await api('payments/' + selected) : payments[0];
  if (payment?.payment_status !== 'completed' || !payment.appointment?.registration?.paid_at) {
    throw new Error('No completed payment for this receipt.');
  }
  const opData = visitData(payment.appointment, payment);
  const downloadBtn = document.getElementById('downloadOpBtn');
  document.getElementById('opSheet').style.display = '';
  const diagnosisDetails = getDiagnosisDetails(opData);
  const transactionId = opData.transactionId || "N/A";
  const paymentStatus = opData.paymentStatus || "Awaiting Payment";
  const opFeePaid = opData.opFee ? formatCurrency(opData.opFee) : "N/A";

  const setReceiptText = (id, value) => {
    const element = document.getElementById(id);
    if (element) element.innerText = value || "N/A";
  };

  setReceiptText("opAppointmentNumber", opData.appointmentNumber);
  setReceiptText("opPatientId", opData.patientId || "");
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
  bindPdf(downloadBtn, opData);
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

function bindPdf(downloadBtn, opData) {
  const diagnosisDetails = getDiagnosisDetails(opData);
  const {transactionId, paymentStatus} = opData;
  const opFeePaid = formatCurrency(opData.opFee);
  downloadBtn.addEventListener("click", () => {
    if (!window.jspdf) {
      visitError(new Error('PDF library unavailable. Reload the page and try again.'));
      return;
    }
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
    doc.text("Health Diagnosis", pageWidth / 2, y + 10, { align: "center" });
    doc.setFont("helvetica", "normal");
    doc.setFontSize(11);
    doc.text("Simulated visit - no funds transferred", pageWidth / 2, y + 17, { align: "center" });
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
      [["Appointment Number", opData.appointmentNumber], ["Patient ID", opData.patientId || "N/A"]],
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
      [["Model label", diagnosisDetails.severity], ["Model prediction", diagnosisDetails.issue]]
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
    doc.text("Simulated payment only. No funds transferred.", pageWidth / 2, pageHeight - 18, { align: "center" });
    doc.text(`Generated: ${generatedAt}`, pageWidth / 2, pageHeight - 12, { align: "center" });

    doc.save(opData.pdfFilename || `${opData.appointmentNumber || "OP"}_Receipt.pdf`);
    downloadBtn.disabled = false;
    downloadBtn.textContent = originalText;
    }, 450);
  });
}

loadReceipts().catch(visitError);
