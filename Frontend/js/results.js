// Display reading-specific guidance independently from the synthetic model label.
function describeReadings(data) {
  const notes = byId('readingNotes');
  const bloodPressure = 'https://www.heart.org/en/health-topics/high-blood-pressure/understanding-blood-pressure-readings';
  function add(text, url, source) {
    if (!notes.children.length) notes.append(part('h3','Readings to review'));
    const message = part('p',text + ' ');
    if (url) message.append(action(source + ' ↗', url));
    notes.append(message);
  }
  if (data.age < 18 || data.age > 80) {
    add('This age is outside the model’s training range of 18–80. Ask a clinician to review your symptoms and readings.');
  }
  if (data.blood_pressure > 180 || data.diastolic > 120) {
    add('Your blood pressure reading is very high. With chest or back pain, shortness of breath, numbness, weakness, vision changes or trouble speaking, call emergency services now. Otherwise, repeat after one minute and contact a clinician immediately if it stays this high.', bloodPressure, 'American Heart Association');
  } else if (data.age >= 18 && (data.blood_pressure >= 130 || data.diastolic >= 80)) {
    add('Your blood pressure reading is in the high range for adults. Recheck it at rest and bring both numbers to a clinician. One reading cannot confirm hypertension.', bloodPressure, 'American Heart Association');
  }
  if (data.blood_sugar < 70) {
    add('Your blood sugar reading is low. Act promptly and follow your low blood sugar plan. If you are confused, unable to swallow or need help treating it, get emergency help now.', 'https://www.cdc.gov/diabetes/treatment/treatment-low-blood-sugar-hypoglycemia.html','CDC low blood sugar guidance');
  } else if (data.blood_sugar >= 300) {
    add('Your blood sugar reading is very high. Seek urgent medical advice now. If it stays at or above 300 mg/dL or you have trouble breathing, get emergency help immediately.', 'https://www.cdc.gov/diabetes/about/diabetic-ketoacidosis.html','CDC emergency guidance');
  } else if (data.blood_sugar >= 200 || (data.glucose_timing === 'fasting' && data.blood_sugar >= 100)) {
    add(data.blood_sugar >= 200 ? 'Your blood sugar reading needs prompt medical review. A clinician can determine which tests you need.' : 'Your fasting reading is above the usual range. Ask a clinician about follow-up testing.', 'https://www.cdc.gov/diabetes/diabetes-testing/index.html','CDC blood sugar testing');
  }
  if (data.age >= 20 && data.cholesterol >= 200) {
    add('Total cholesterol may be high. Ask a clinician to review your full cholesterol results, including LDL and HDL.', 'https://www.cdc.gov/cholesterol/about/index.html','CDC cholesterol guide');
  }
}

const respiratory = 'https://www.cdc.gov/respiratory-viruses/prevention/precautions-when-sick.html';
const explanations = {
  'Common Cold': ['A cold affects the nose and throat. A cough alone can have several causes.',
    'https://www.cdc.gov/common-cold/treatment/index.html'],
  'Flu': ['Flu is a viral illness that can cause fever, cough and tiredness. Other infections can look similar.', respiratory],
  'Respiratory Infection': ['An infection of the airways can cause coughing or fever. The model cannot tell which germ is responsible.', respiratory],
  'Migraine': ['Migraine can cause headaches and nausea. Many other conditions can also cause headaches.',
    'https://www.nhs.uk/conditions/migraine/'],
  'Gastroenteritis': ['A stomach or intestinal infection can cause sickness and diarrhoea. Watch for fluid loss.',
    'https://www.nhs.uk/conditions/diarrhoea-and-vomiting/'],
  'Heart Disease': ['The model flagged a possible heart-related concern. A clinician needs to review your symptoms and risk factors.',
    'https://www.cdc.gov/heart-disease/about/index.html'],
  'Hypertension': ['This means high blood pressure. A single systolic reading cannot establish whether it stays high.',
    'https://www.cdc.gov/high-blood-pressure/measure/index.html'],
  'Diabetes': ['This concerns how the body manages blood sugar. The timing and type of blood test matter.',
    'https://www.cdc.gov/diabetes/diabetes-testing/index.html'],
  'Healthy': ['The model did not identify a specific condition. This does not mean your readings are normal or that you are well.']
};

async function report() {
  const data = await api('diagnosis/' + Number(query.get('id')));
  const label = data.predicted_disease;
  const [meaning, source] = explanations[label] || ['Discuss the reported symptoms with a clinician.'];
  byId('prediction').textContent = label === 'Healthy' ? 'No specific match' : label;
  byId('meaning').textContent = meaning;
  byId('checkedAt').textContent = dateLabel(data.created_at);
  byId('severity').textContent = data.severity_level;
  byId('confidence').textContent = (100 * data.confidence_score).toFixed(1) + '%';
  byId('findCare').href = '/hospitals?diagnosis=' + data.id;
  const names = {fever:'Fever',cough:'Cough',fatigue:'Tiredness',nausea:'Nausea',headache:'Headache',breath:'Shortness of breath'};
  const symptoms = Object.keys(names).filter(key => data.symptoms[key]).map(key => names[key]);
  byId('reported').textContent = symptoms.join(' · ') || 'No listed symptoms selected';
  if (data.symptoms.breath) {
    byId('urgentBox').prepend(part('div','You reported shortness of breath. Seek urgent medical advice even if the model label says low.','urgent'));
  }
  byId('readings').append(part('dt','Age'), part('dd',data.age + ' years'));
  showRanges(data.age, data.blood_pressure, data.diastolic ?? NaN,
    data.blood_sugar, data.glucose_timing, data.cholesterol);
  byId('notes').textContent = data.additional_notes || '';
  data.recommendations.forEach(line => byId('precautions').append(part('li',line)));
  if (source) byId('resource').href = source;
  else byId('resource').hidden = true;
  describeReadings(data);
  byId('report').hidden = false;
}
if (byId('report')) report().catch(visitError);
