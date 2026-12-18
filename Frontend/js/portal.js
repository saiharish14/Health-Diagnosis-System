const byId = id => document.getElementById(id);
const query = new URLSearchParams(location.search);

function part(tag, text, className = '') {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function action(text, url, style = '') {
  const link = part('a', text, style);
  link.href = url;
  return link;
}

function dateLabel(iso) {
  return new Date(iso + 'Z').toLocaleString('en-IN', {
    day:'numeric', month:'short', year:'numeric', hour:'numeric', minute:'2-digit'
  });
}

if (byId('signOut')) {
  byId('signOut').onclick = async () => {
    try {
      await api('auth/logout', {});
      location.replace('/login');
    } catch (error) { visitError(error); }
  };
}

const auth = byId('authForm');
if (auth) {
  byId('reveal').onchange = event => {
    byId('accountPassword').type = event.target.checked ? 'text' : 'password';
  };
  auth.onsubmit = async event => {
    event.preventDefault();
    const submit = auth.querySelector('button');
    submit.disabled = true;
    try {
      const fields = Object.fromEntries(new FormData(auth));
      await api(byId('firstName') ? 'auth/register' : 'auth/login', fields);
      const next = query.get('next');
      const target = next && new URL(next, location.origin);
      location.replace(target && target.origin === location.origin && target.protocol === location.protocol && !target.pathname.startsWith('//')
        ? target.pathname + target.search : '/dashboard');
    } catch (error) {
      byId('authError').textContent = error.message;
      submit.disabled = false;
    }
  };
}

const overview = Boolean(byId('welcome'));
if (overview) {
  api('auth/profile').then(({user}) => {
    byId('welcome').textContent = 'Welcome, ' + user.first_name;
  }).catch(visitError);
}

async function records(kind, page = 1) {
  const checks = kind === 'checks';
  const container = byId(kind);
  const endpoint = checks ? 'diagnosis/history?' : 'appointments/?visits=1&';
  const data = await api(endpoint + 'per_page=' + (overview || byId('measurements') ? 3 : 10) + '&page=' + page);
  const items = checks ? data.diagnoses : data.appointments;
  if (checks && page === 1 && byId('measurements')) {
    const last = items[0];
    byId('measuredAt').textContent = last ? 'Reported on ' + dateLabel(last.created_at) :
      'Complete a health check to see your latest readings.';
    if (last) {
      const values = {
        'Blood pressure': last.blood_pressure + '/' + (last.diastolic ?? '—') + ' mmHg',
        'Blood sugar': last.blood_sugar + ' mg/dL',
        'Total cholesterol': last.cholesterol + ' mg/dL'
      };
      for (const [label,value] of Object.entries(values)) {
        const tile = part('div', '', 'metric');
        tile.append(part('small',label), part('strong',value));
        byId('measurements').append(tile);
      }
      byId('measuredAt').append(' · ', action('Read ranges', '/results?id=' + last.id));
    }
  }
  if (!items.length) {
    container.append(part('p', checks ? 'No health checks saved yet.' : 'No outpatient visits yet.'),
      action(checks ? 'Start a check →' : 'Find a hospital →', checks ? '/diagnosis' : '/hospitals'));
  }
  for (const item of items) {
    const row = part('article', '', 'record row');
    const info = part('div', '');
    const title = checks ? (item.predicted_disease === 'Healthy' ? 'No specific match' :
      'Possible match · ' + item.predicted_disease) : item.hospital_name;
    info.append(part('strong', title), part('small', checks ? dateLabel(item.created_at) :
      [item.appointment_date, item.appointment_time.slice(0,5), item.department, item.status].join(' · ')));
    row.append(info);
    if (checks) row.append(action('Open report →', '/results?id=' + item.id));
    else if (item.status === 'scheduled') row.append(action('Continue payment →','/payment?appointment=' + item.id));
    else if (item.registration.paid_at) row.append(action('Receipt →','/receipt?payment=' + item.registration.payment_id));
    container.append(row);
  }
  if (!overview && data.pagination.has_next) {
    const more = part('button','Show more','quiet');
    more.onclick = () => { more.remove(); records(kind, page + 1).catch(visitError); };
    container.append(more);
  }
}
for (const kind of ['visits','checks']) if (byId(kind)) records(kind).catch(visitError);
