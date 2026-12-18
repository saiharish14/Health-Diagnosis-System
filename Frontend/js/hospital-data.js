// Use the same facility identifiers and fees as the appointment endpoint.
const directoryReady = fetch('/api/hospitals/directory')
  .then(response => {
    if (!response.ok) throw new Error('Hospital directory unavailable.');
    return response.json();
  })
  .catch(() => null);
