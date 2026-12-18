async function directory() {
  const groups = await directoryReady;
  if (!groups) throw new Error('The hospital directory is unavailable.');
  const district = byId('districtSelect');
  const search = byId('search');
  const list = byId('hospitalsList');
  const diagnosis = Number(query.get('diagnosis'));
  for (const key of Object.keys(groups)) district.add(new Option(key,key));
  function render() {
    const queryText = search.value.trim().toLowerCase();
    const matches = groups[district.value].filter(h =>
      [h.name, h.location, ...h.specializations].join(' ').toLowerCase().includes(queryText));
    list.replaceChildren();
    byId('count').textContent = matches.length + ' results in ' + district.value;
    byId('mapSearchBtn').href = 'https://www.google.com/maps/search/?api=1&query=' +
      encodeURIComponent(search.value + ' hospitals ' + district.value + ' Andhra Pradesh');
    if (document.querySelector('.map-box').open) {
      byId('map').src = 'https://www.google.com/maps?output=embed&q=' +
        encodeURIComponent(district.value + ' hospitals Andhra Pradesh');
    }
    if (!matches.length) list.append(part('p','Try another name or district.'));
    matches.forEach((h,i) => {
      const card = part('article','','card hospital-card');
      card.append(part('span',h.type,'eyebrow'),part('h2',h.name),part('p',h.location),
        part('p',h.specializations.join(' · '),'small'),part('p',h.opd || 'Hours unavailable'),
        part('strong','OP fee · ₹' + h.opCost));
      const params = new URLSearchParams({facility:h.key});
      if (diagnosis) params.set('diagnosis',diagnosis);
      const link = action('Book a visit →','/op_registration?' + params,'btn');
      link.dataset.index = i;
      card.append(link);
      if (h.website) {
        const site = action('Hospital website ↗', /^https?:/.test(h.website) ? h.website : 'https://' + h.website);
        site.target = '_blank';
        site.rel = 'noopener';
        card.append(site);
      }
      list.append(card);
    });
  }
  document.querySelector('.map-box').ontoggle = render;
  district.onchange = search.oninput = render;
  render();
}
directory().catch(visitError);
