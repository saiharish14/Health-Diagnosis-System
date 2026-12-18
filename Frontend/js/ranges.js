// Reading categories are educational references. They do not predict a condition.
const references = [
  ['Blood pressure · mmHg',
    'Normal under 120 and under 80. Elevated 120–129 with bottom under 80. Stage 1 range 130–139 or 80–89. Stage 2 range 140 or above or 90 or above. Use the higher category. Above 180 or above 120 is very high.',
    'https://www.heart.org/en/health-topics/high-blood-pressure/understanding-blood-pressure-readings'],
  ['Low pressure',
    'A top value below 90 or a bottom value below 60 may be low. Discuss symptoms such as dizziness with a clinician.',
    'https://www.heart.org/en/health-topics/high-blood-pressure/the-facts-about-high-blood-pressure/low-blood-pressure-when-blood-pressure-is-too-low'],
  ['Fasting glucose · mg/dL',
    'After at least 8 hours without food or caloric drinks, 70–99 is normal, 100–125 is elevated and 126 or more is high. A nonfasting result needs separate interpretation.',
    'https://www.cdc.gov/diabetes/diabetes-testing/index.html'],
  ['Low blood sugar · mg/dL','Below 70 is low. Act promptly and follow your low blood sugar plan.',
    'https://www.cdc.gov/diabetes/treatment/treatment-low-blood-sugar-hypoglycemia.html'],
  ['Total cholesterol · mg/dL · ages 20+',
    'Below 200 is desirable, 200–239 is borderline high and 240 or above is high. Review LDL and HDL as well.',
    'https://www.nhlbi.nih.gov/files/docs/public/heart/cholesterol-chol.pdf']
];

function pressure(top, bottom) {
  const single = !Number.isFinite(bottom);
  if (!single && (bottom >= top || bottom <= 0)) return ['Check numbers','warn','Bottom must be positive and lower than top.'];
  const note = single ? 'Top number only. Add the bottom number for a full category.' :
    bottom < 60 && top >= 120 ? 'The bottom number may also be low.' : '';
  if (top > 180 || bottom > 120) return ['Very high','high','Seek immediate medical advice. With chest pain or trouble breathing, call emergency services now.'];
  if (top >= 140 || bottom >= 90) return ['High · stage 2 range','high',note];
  if (top >= 130 || bottom >= 80) return ['High · stage 1 range','high',note];
  if (top < 90 || bottom < 60) return ['Possibly low','warn',note];
  if (top >= 120) return [single ? 'Elevated systolic' : 'Elevated','warn',note];
  return [single ? 'Normal systolic' : 'Normal',single ? '' : 'good',note];
}

function glucose(value, timing) {
  if (value < 70) return ['Low','high','Act promptly. Follow your low blood sugar plan.'];
  if (value >= 300) return ['Very high','high','Seek urgent medical advice. If it stays at 300 or above, get emergency help.'];
  if (value >= 200) return ['High','high','Arrange prompt medical review.'];
  if (timing !== 'fasting') return ['Timing matters','','Fasting ranges do not apply without a confirmed fast.'];
  if (value >= 126) return ['High','high'];
  if (value >= 100) return ['Elevated','warn'];
  return ['Normal','good'];
}

function cholesterolLevel(value) {
  if (value >= 240) return ['High','high'];
  if (value >= 200) return ['Borderline high','warn'];
  return ['Desirable','good'];
}

function showRanges(age, top, bottom, sugar, timing, cholesterol) {
  const levels = byId('levels');
  levels.replaceChildren();
  function reading(key, title, value, display, minAge, classify) {
    const box = part('div','','reading');
    const row = part('div','','row');
    row.append(part('strong',title), part('span',display));
    box.append(row);
    if (Number.isFinite(value)) {
      let status;
      if (!Number.isInteger(value) || value <= 0 || (key === 'bp' && Number.isFinite(bottom) && !Number.isInteger(bottom))) {
        status = ['Check reading','warn','Use positive whole numbers.'];
      } else if (!Number.isInteger(age) || age < 1 || age > 120) {
        status = ['Enter age',''];
      } else if (age < minAge) {
        status = ['Age-specific review','','Ask a clinician for the appropriate range for this age.'];
      } else status = classify();
      const [label,tone,note] = status;
      const badge = part('span',label,'badge ' + tone);
      badge.id = key + 'Level';
      box.append(badge);
      if (note) box.append(part('small',note));
    }
    levels.append(box);
  }
  const number = value => Number.isFinite(value) ? String(value) : '—';
  reading('bp','Blood pressure',top,number(top) + '/' + number(bottom) + ' mmHg',18,() => pressure(top,bottom));
  const test = {fasting:'Fasting sugar',nonfasting:'Nonfasting sugar',unknown:'Blood sugar'};
  reading('sugar',test[timing],sugar,number(sugar) + ' mg/dL',18,() => glucose(sugar,timing));
  reading('cholesterol','Total cholesterol',cholesterol,number(cholesterol) + ' mg/dL',20,() => cholesterolLevel(cholesterol));
}

if (byId('thresholds')) {
  for (const [title, text, url] of references) {
    const link = action(title + ' ↗',url);
    link.target = '_blank';
    link.rel = 'noopener';
    byId('thresholds').append(link,part('p',text,'small'));
  }
}
