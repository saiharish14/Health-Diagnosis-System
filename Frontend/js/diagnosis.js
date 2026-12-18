const form = byId('diagnosisForm');
function liveRanges() {
  const value = name => form.elements[name].valueAsNumber;
  showRanges(value('age'), value('bp'), value('diastolic'), value('sugar'),
    form.elements.glucose_timing.value, value('cholesterol'));
}
form.addEventListener('input', liveRanges);
liveRanges();
form.onchange = () => { byId('breathing').hidden = form.elements.breath.value !== '1'; };
form.onreset = () => {
  requestAnimationFrame(liveRanges);
  byId('breathing').hidden = true;
  byId('diagnosisError').textContent = '';
};
form.onsubmit = async event => {
  event.preventDefault();
  const fields = new FormData(form);
  const payload = {additional_notes: fields.get('extra').trim()};
  for (const [key,value] of fields) {
    if (key !== 'extra' && value !== '') payload[key] = key === 'glucose_timing' ? value : Number(value);
  }
  const button = form.querySelector('button[type=submit]');
  const original = button.textContent;
  byId('diagnosisError').textContent = '';
  button.textContent = 'Checking…';
  const controls = Array.from(form.elements);
  controls.forEach(el => el.disabled = true);
  try {
    const result = await api('diagnosis/predict', payload);
    if (!result.diagnosis_id) throw new Error('The check could not be saved.');
    location.assign('/results?id=' + result.diagnosis_id);
  } catch (error) {
    if (error.status === 401) {
      byId('diagnosisError').replaceChildren('Your session expired. ',
        action('Sign in again', '/login?next=/diagnosis'));
    } else byId('diagnosisError').textContent = error.message;
    controls.forEach(el => el.disabled = false);
    button.textContent = original;
  }
};
