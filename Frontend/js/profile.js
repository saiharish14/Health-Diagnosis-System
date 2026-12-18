const editor = byId('profileEditor');
const dialog = byId('profileDialog');
let details;

function displayProfile({user, health}) {
  details = {...user, ...health};
  byId('profileName').textContent = [user.first_name, user.last_name].join(' ');
  byId('patientNumber').textContent = 'Patient ID · PAT-' + user.id;
  byId('initials').textContent = (user.first_name[0] + user.last_name[0]).toUpperCase();
  for (const field of document.querySelectorAll('[id^="value-"]')) {
    const key = field.id.slice(6);
    let value = details[key];
    if (value && ['created_at','date_of_birth'].includes(key)) {
      value = new Date(value.slice(0,10) + 'T00:00:00').toLocaleDateString('en-IN', {dateStyle:'medium'});
    }
    field.textContent = value || 'Not provided';
  }
  byId('editProfile').disabled = false;
}

byId('editProfile').onclick = () => {
  for (const field of editor.querySelectorAll('[name]')) field.value = details[field.name] || '';
  byId('profileError').textContent = '';
  byId('saved').textContent = '';
  dialog.showModal();
};
byId('cancelEdit').onclick = () => dialog.close();

editor.onsubmit = async event => {
  event.preventDefault();
  const save = editor.querySelector('[type=submit]');
  save.disabled = true;
  try {
    displayProfile(await api('auth/profile', Object.fromEntries(new FormData(editor)), 'PUT'));
    dialog.close();
    byId('saved').textContent = 'Profile saved';
  } catch (error) {
    if (error.status === 401) visitError(error);
    else byId('profileError').textContent = error.message;
  } finally { save.disabled = false; }
};

api('auth/profile').then(displayProfile).catch(visitError);
