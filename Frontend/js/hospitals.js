const hospitalsByDistrict = {
  "Guntur": [
    {
      name: "Aster Ramesh Hospitals – Guntur",
      type: "Private",
      location: "Collector Office Rd, Beside Hindu College Grounds, Guntur, Andhra Pradesh - 522004",
      emergency: true,
      opd: "8:00 AM - 8:00 PM",
      opCost: 340,
      specializations: ["Cardiology","Neurology","Nephrology","Gastroenterology","Orthopaedics","Obstetrics & Gynaecology","Paediatrics","Urology"],
      website: "https://asterhospitals.in/aster-ramesh-Guntur"
    },
    {
      name: "Sreshta Hospitals",
      type: "Private",
      location: "JKC College Rd, Opposite D-Mart, Gujjannaguntla, Guntur, Andhra Pradesh",
      emergency: true,
      opd: "8:00 AM - 8:00 PM",
      opCost: 300,
      specializations: ["General Medicine","Urology","Radiology","Paediatrics","Orthopaedics","Obstetrics & Gynaecology"],
      website: "https://sreshtahospitals.in"
    },
    {
      name: "KIMS-SIKHARA Hospitals",
      type: "Private",
      location: "Opposite Reliance Mart, Beside Best Price, Mangaldas Nagar, Guntur, Andhra Pradesh - 522001",
      emergency: true,
      opd: "8:00 AM - 8:00 PM",
      opCost: 370,
      specializations: ["Cardiology","Neurology","Orthopaedics","Paediatrics","Obstetrics & Gynaecology","General Medicine"],
      website: "https://kimshospitals.com/Guntur"
    },
    {
      name: "CVR Hospitals",
      type: "Private",
      location: "Behind Pallavi Theatre, Sambasivapet, Guntur, Andhra Pradesh - 522001",
      emergency: true,
      opd: "8:00 AM - 8:00 PM",
      opCost: 410,
      specializations: ["Cardiology","Neurology","General Medicine","Laparoscopy","Urology"],
      website: "https://cvrhospitals.com"
    },
    {
      name: "Guntur Government General Hospital",
      type: "Government",
      location: "Kothapet, Guntur, Andhra Pradesh - 522001",
      emergency: true,
      opd: "9:00 AM - 5:00 PM",
      opCost: 360,
      specializations: ["General Medicine","Surgery","Paediatrics","Orthopaedics"],
      website: "https://gghguntur.ap.gov.in/"
    },
    {
      name: "Ramesh Hospitals",
      type: "Private",
      location: "Ring Road, Guntur, Andhra Pradesh - 522007",
      emergency: true,
      opd: "8:00 AM - 8:00 PM",
      opCost: 330,
      specializations: ["Cardiology","Neurology","Nephrology","Orthopaedics"],
      website: "https://rameshhospitals.com/"
    },
    {
      name: "Manipal Hospitals",
      type: "Private",
      location: "NH-16, Guntur, Andhra Pradesh - 522034",
      emergency: true,
      opd: "8:00 AM - 8:00 PM",
      opCost: 400,
      specializations: ["Cardiology","Neurology","Orthopaedics","Paediatrics"],
      website: "https://www.manipalhospitals.com/guntur/"
    }
  ],

  // Add other districts similarly
  "Krishna": [
    {
      name: "Dr. Pinnamaneni Siddhartha Institute of Medical Sciences & Research Centre",
      type: "Private",
      location: "Chinna Outpalli, Gannavaram Mandal, Krishna District",
      emergency: true,
      opd: "8:00 AM – 8:00 PM",
      opCost: 390,
      specializations: ["General Medicine", "Surgery", "Obstetrics & Gynaecology"],
      website: "pinnamaneni.com"
    },
    // ...rest of Krishna hospitals
  ],
  // Continue for Kurnool, Chittoor, Nellore, Prakasam, East Godavari, Srikakulam, Vizianagaram, Visakhapatnam, West Godavari, Anantapur
};

// Function to render hospitals for a district
function renderHospitals(district) {
  const hospitalsList = document.getElementById('hospitalsList');
  const hospitals = hospitalsByDistrict[district] || [];
  
  if (hospitals.length === 0) {
    hospitalsList.innerHTML = `<div class="no-results"><i class="fas fa-search"></i><h3>No Hospitals Found</h3></div>`;
    return;
  }

  hospitalsList.innerHTML = hospitals.map(hospital => `
    <div class="hospital-card">
      <div class="hospital-header">
        <h3><i class="fas fa-hospital"></i> ${hospital.name}</h3>
        <span class="hospital-type ${hospital.type.toLowerCase()}">${hospital.type}</span>
      </div>
      <div class="hospital-details">
        <div class="detail-item"><i class="fas fa-map-marker-alt"></i> ${hospital.location}</div>
        ${hospital.emergency ? `<div class="detail-item emergency"><i class="fas fa-ambulance"></i> Emergency Services Available</div>` : ''}
        <div class="detail-item"><i class="fas fa-clock"></i> OPD Timings: ${hospital.opd}</div>
        <div class="detail-item"><i class="fas fa-rupee-sign"></i> OP Cost: ₹${hospital.opCost ? hospital.opCost : 'N/A'}</div>
      </div>
      <div class="specializations">
        <h4><i class="fas fa-stethoscope"></i> Specializations:</h4>
        <div class="specialization-tags">${hospital.specializations.map(spec => `<span class="spec-tag">${spec}</span>`).join('')}</div>
      </div>
      <div class="hospital-actions">
        <a href="op_registration.html?hospital=${encodeURIComponent(hospital.name)}" class="btn-primary"><i class="fas fa-calendar-plus"></i> Book Appointment</a>
        ${hospital.website ? `<a href="${hospital.website}" target="_blank" class="btn-secondary"><i class="fas fa-external-link-alt"></i> Website</a>` : ''}
      </div>
    </div>
  `).join('');
}

// Event listener for district dropdown
document.addEventListener('DOMContentLoaded', function() {
  const districtSelect = document.getElementById('districtSelect');
  if (districtSelect) {
    districtSelect.addEventListener('change', function() {
      renderHospitals(districtSelect.value);
    });
    renderHospitals(districtSelect.value); // default
  }

  // Map search functionality
  const mapSearchInput = document.getElementById('mapSearchInput');
  const mapSearchBtn = document.getElementById('mapSearchBtn');
  const mapResetBtn = document.getElementById('mapResetBtn');
  const mapIframe = document.getElementById('mapIframe');

  function setMapQuery(query) {
    if (!query) return;
    const q = encodeURIComponent(query + ' ' + (districtSelect.value || 'Guntur'));
    mapIframe.src = `https://www.google.com/maps?q=${q}&output=embed`;
  }

  if (mapSearchBtn) {
    mapSearchBtn.addEventListener('click', function() {
      const q = mapSearchInput.value.trim();
      if (!q) {
        alert('Please enter a hospital name or locality to search.');
        return;
      }
      setMapQuery(q);
    });
  }

  if (mapResetBtn) {
    mapResetBtn.addEventListener('click', function() {
      mapIframe.src = 'https://www.google.com/maps/embed?pb=!1m16!1m12!1m3!1d25248.559474243153!2d80.41874009978015!3d16.3144899896399!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!2m1!1sguntur%20hospitals!5e1!3m2!1sen!2sin!4v1758393658215!5m2!1sen!2sin';
      mapSearchInput.value = '';
    });
  }
});
