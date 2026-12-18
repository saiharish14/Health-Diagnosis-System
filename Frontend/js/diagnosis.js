'use strict';
const diagnosisForm = document.getElementById('diagnosisForm');
function setFieldError(field, message) {
  const group = field.closest('.form-group') || field.parentElement;
  let error = group.querySelector('.validation-message');
  if (!error) {
    error = document.createElement('p');
    error.className = 'validation-message';
    group.appendChild(error);
  }
  field.classList.toggle('invalid-field', Boolean(message));
  error.textContent = message || '';
}

function validateDiagnosisForm(form) {
  let isValid = true;
  form.querySelectorAll('input:not([type="radio"]), select, textarea').forEach(field => {
    const label = field.dataset.label || field.name || 'This field';
    const message = field.required && !String(field.value || '').trim()
      ? `Please enter ${label.toLowerCase()}.`
      : '';
    setFieldError(field, message);
    if (message) isValid = false;
  });

  form.querySelectorAll('.radio-options').forEach(group => {
    const name = group.dataset.radioGroup;
    const checked = form.querySelector(`input[name="${name}"]:checked`);
    const message = checked ? '' : `Please choose Yes or No for ${group.dataset.label}.`;
    group.classList.toggle('invalid-field', Boolean(message));
    let error = group.parentElement.querySelector('.validation-message');
    if (!error) {
      error = document.createElement('p');
      error.className = 'validation-message';
      group.parentElement.appendChild(error);
    }
    error.textContent = message;
    if (message) isValid = false;
  });

  document.getElementById('diagnosisError').textContent = isValid ? '' : 'Please complete all required diagnosis details.';
  return isValid;
}

function showDiagnosisLoader() {
  const resultDiv = document.getElementById("result");
  resultDiv.innerHTML = `
    <div class="inline-loader" role="status" aria-live="polite">
      <div class="medical-spinner" aria-hidden="true"></div>
      <strong>Processing...</strong>
      <p>Please wait...</p>
      <div id="diagnosisLoaderMessage" class="loader-messages">Waiting for the prediction API...</div>
    </div>`;
  resultDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// URL helpers for website validation
function isValidUrl(url) {
  try { new URL(url); return true; } catch (_) { return false; }
}
function normalizeUrl(url) {
  if (!url || typeof url !== 'string') return '';
  const trimmed = url.trim();
  const prefixed = /^(https?:)?\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`;
  return isValidUrl(prefixed) ? prefixed : '';
}

// Show hospitals for selected district
async function showRecommendedHospitals(district = '', issue = null) {
  const hospitalsDiv = document.getElementById("recommendedHospitals");
  const hospitalsList = document.getElementById("hospitalsList");
  const hospitalsByDistrict = await directoryReady;
  if (!hospitalsByDistrict) {
    hospitalsList.textContent = 'Directory unavailable. Reload the page to try again.';
    hospitalsDiv.style.display = 'block';
    return;
  }
  const allHospitals = hospitalsByDistrict[district] || [];

  // Filter by diagnosed issue (matches specialization)
  const matches = issue
    ? allHospitals.filter(h => Array.isArray(h.specializations) && h.specializations.includes(issue))
    : allHospitals;

  const filtered = matches.length ? matches : allHospitals;
  if (filtered.length === 0) {
    hospitalsList.innerHTML = `<div class='no-results'><i class='fas fa-search'></i><h3>No Hospitals Found</h3></div>`;
    hospitalsDiv.style.display = 'block';
    return;
  }
  const cardsHtml = filtered.map((hospital, index) => {
    const fee = hospital.opCost;
    const websiteUrl = normalizeUrl(hospital.website);
    return `
    <div class='hospital-recommendation-card'>
      <div class='hospital-info'>
        <h4><i class='fas fa-hospital'></i> ${hospital.name}</h4>
        <p class='hospital-type'>${hospital.type}</p>
        <div class='op-fee' style='font-weight:600;color:#0d6efd;'>OP Fee: ₹${fee}</div>
        <div class='specializations'><strong>Specializations:</strong> ${hospital.specializations.join(', ')}</div>
        <div class='hospital-location'><strong>Location:</strong> ${hospital.location}</div>
      </div>
      <div class='hospital-actions'>
        <button class='btn-primary' data-index="${index}" data-fee="${fee}">
          <i class='fas fa-calendar-plus'></i> Book Appointment
        </button>
        ${websiteUrl ? `<a href='${websiteUrl}' target='_blank' rel='noopener' class='btn-secondary'><i class='fas fa-external-link-alt'></i> Website</a>` : `<button class='btn-secondary' disabled title='Website not available'><i class='fas fa-external-link-alt'></i> Website</button>`}
      </div>
    </div>
    `;
  }).join('');


  hospitalsList.innerHTML = cardsHtml;
  hospitalsList.querySelectorAll('[data-index]').forEach(button => {
    button.addEventListener('click', () => {
      const hospital = filtered[button.dataset.index];
      const params = new URLSearchParams({facility: hospital.key, diagnosis: diagnosisId});
      location.href = 'op_registration.html?' + params;
    });
  });
  if (filtered.length < allHospitals.length) {
    const more = document.createElement('button');
    more.className = 'btn-secondary';
    more.textContent = 'Show all hospitals';
    more.onclick = () => showRecommendedHospitals(district);
    hospitalsList.appendChild(more);
  }
  hospitalsDiv.style.display = 'block';
}

let diagnosisId;
const byId = id => document.getElementById(id);
const auth = byId('authForm');
const authSubmit = auth.querySelector('[type=submit]');
const result = byId('result');
const submit = diagnosisForm.querySelector('[type=submit]');
let signedIn = false;
if (document.cookie.includes('csrf_access_token=')) {
  api('auth/profile').then(setAccount).catch(() => setAccount(null));
}

function setAccount(account) {
  signedIn = Boolean(account?.user);
  auth.hidden = signedIn;
  byId('signedIn').hidden = !signedIn;
  byId('accountName').textContent = account?.user?.email || '';
  byId('accountPassword').value = '';
  byId('authError').textContent = '';
}

byId('toggleAuth').onclick = () => {
  const registering = byId('newAccount').hidden;
  byId('newAccount').hidden = !registering;
  for (const field of byId('newAccount').querySelectorAll('input')) field.required = registering;
  byId('accountPassword').autocomplete = registering ? 'new-password' : 'current-password';
  byId('authTitle').textContent = registering ? 'Create an account' : 'Sign in for a prediction';
  authSubmit.textContent = registering ? 'Create account' : 'Sign in';
  byId('toggleAuth').textContent = registering ? 'Use an existing account' : 'Create an account';
  byId('authError').textContent = '';
};

auth.onsubmit = async event => {
  event.preventDefault();
  const fields = Object.fromEntries(new FormData(auth));
  const action = byId('newAccount').hidden ? 'login' : 'register';
  authSubmit.disabled = byId('toggleAuth').disabled = true;
  try {
    const account = await api('auth/' + action, fields);
    if (!account.access_token) throw new Error('Sign-in failed. Please retry.');
    setAccount(account);
    if (action === 'register') byId('toggleAuth').onclick();
    byId('diagnosisError').textContent = '';
    diagnosisForm.scrollIntoView();
  } catch (error) {
    byId('authError').textContent = error.message;
  } finally {
    authSubmit.disabled = byId('toggleAuth').disabled = false;
  }
};

function clearPrediction() {
  result.replaceChildren();
  byId('recommendedHospitals').style.display = 'none';
  diagnosisId = null;
}

byId('signOut').onclick = async () => {
  try {
    await api('auth/logout', {});
  } catch (error) {
    if (error.status !== 401) {
      byId('diagnosisError').textContent = error.message;
      return;
    }
  }
  setAccount(null);
  auth.reset();
  diagnosisForm.reset();
};
diagnosisForm.addEventListener('reset', () => {
  clearPrediction();
  diagnosisForm.querySelectorAll('.invalid-field').forEach(el => el.classList.remove('invalid-field'));
  diagnosisForm.querySelectorAll('.validation-message').forEach(el => el.textContent = '');
});
diagnosisForm.addEventListener('input', clearPrediction);

function renderPrediction(data, district) {
  const { predicted_disease: disease, severity_level: severity, confidence_score: confidence } = data;
  if (!disease || !severity || !Number.isFinite(confidence) || !data.diagnosis_id) {
    throw new Error('Incomplete prediction response. Please retry.');
  }
  // Route the returned label to an available department, without reclassifying the patient.
  const department = ({ 'Heart Disease': 'Cardiology', Hypertension: 'Cardiology',
    Migraine: 'Neurology' })[disease] || 'General';
  diagnosisId = data.diagnosis_id;
  result.innerHTML = `
    <h3>Model prediction: <span id="prediction"></span></h3>
    <p>Severity: <strong id="severity"></strong> &middot; Model confidence: <strong id="confidence"></strong></p>
    <p>This model was trained on synthetic data. Its output is for demonstration only and cannot confirm or rule out a condition.</p>
    <p>Saved to your diagnosis history.</p>`;
  byId('prediction').textContent = disease;
  byId('severity').textContent = severity;
  byId('confidence').textContent = (confidence * 100).toFixed(1) + '%';
  showRecommendedHospitals(district, department === 'General' ? 'General Medicine' : department);
  result.scrollIntoView({block: 'start'});
}

diagnosisForm.onsubmit = async event => {
  event.preventDefault();
  if (submit.disabled) return;
  clearPrediction();
  if (!signedIn) {
    byId('authError').textContent = 'Sign in or create an account to save a prediction.';
    byId('accountEmail').focus();
    return;
  }
  if (!validateDiagnosisForm(diagnosisForm)) return;
  if (!diagnosisForm.reportValidity()) return;
  const fields = new FormData(diagnosisForm);
  const numbers = keys => Object.fromEntries(keys.map(key => [key, Number(fields.get(key))]));
  const vitals = numbers(['age', 'bp', 'sugar', 'cholesterol']);
  const symptoms = numbers(['fever', 'cough', 'fatigue', 'nausea', 'headache', 'breath']);
  const controls = [...diagnosisForm.elements, byId('signOut')];
  controls.forEach(control => control.disabled = true);
  showDiagnosisLoader();
  try {
    const data = await api('diagnosis/predict', {
      ...vitals, ...symptoms, additional_notes: fields.get('extra').trim()
    });
    renderPrediction(data, fields.get('district'));
  } catch (error) {
    clearPrediction();
    if ([401, 422].includes(error.status)) {
      setAccount(null);
      error.message = 'Your session expired. Sign in again and resubmit the form.';
    }
    const alert = byId(signedIn ? 'diagnosisError' : 'authError');
    alert.textContent = error.message;
    alert.scrollIntoView({block: 'center'});
  } finally {
    controls.forEach(control => control.disabled = false);
  }
};
