// The browser sends the HttpOnly session cookie. Only the CSRF value is readable.
async function api(path, body, method = body ? 'POST' : 'GET') {
  const headers = {};
  if (body) {
    headers['Content-Type'] = 'application/json';
    headers['X-CSRF-TOKEN'] = document.cookie.match(/(?:^|; *)csrf_access_token=([^;]+)/)?.[1] || '';
  }
  let response;
  try {
    response = await fetch('/api/' + path, {
      method, headers, body: JSON.stringify(body), cache: 'no-store', signal: AbortSignal.timeout(20000)
    });
  } catch {
    throw new Error('Could not reach the server. Check your connection and retry.');
  }
  const data = await response.json().catch(() => null);
  if (!data || response.status >= 500) throw new Error('Server unavailable. Please try again.');
  if (!response.ok) {
    const error = new Error(data.error || 'Request failed.');
    error.status = response.status;
    throw error;
  }
  return data;
}

function visitError(error) {
  if (error.status === 401) {
    location.replace('/login?next=' + encodeURIComponent(location.pathname + location.search));
    return;
  }
  const message = document.getElementById('visitError');
  message.textContent = error.message + ' ';
  const link = document.createElement('a');
  link.href = '/dashboard';
  link.textContent = 'Back to overview';
  message.append(link);
  message.scrollIntoView({block: 'center'});
}

function visitData(appointment, payment) {
  const visit = appointment.registration;
  const diagnosis = visit.diagnosis || {};
  const paid = visit.paid_at ? new Date(visit.paid_at) : null;
  return {
    ...visit.patient, age: diagnosis.age ?? visit.patient.age,
    patientId: 'PAT-' + appointment.user_id, appointmentNumber: 'OP-' + appointment.id,
    hospitalName: appointment.hospital_name, hospitalLocation: visit.location, opFee: visit.fee,
    department: appointment.department, doctor: appointment.doctor_name,
    date: appointment.appointment_date, time: appointment.appointment_time.slice(0, 5),
    bookingDate: new Date(appointment.created_at + 'Z').toLocaleDateString('en-IN'),
    diagnosis: {symptoms: diagnosis.symptoms, inferredIssue: diagnosis.predicted_disease === "Healthy" ? "No specific match" : diagnosis.predicted_disease,
      severity: diagnosis.severity_level},
    transactionId: payment?.transaction_id, paymentId: payment?.id,
    paymentMethod: 'Simulated UPI', paymentStatus: payment?.payment_status,
    paymentDate: paid?.toLocaleDateString('en-IN'), paymentTime: paid?.toLocaleTimeString('en-IN')
  };
}

// Revalidate the account and visit if Back restores a cached page after sign-out.
window.addEventListener('pageshow', event => {
  if (event.persisted) location.reload();
});
