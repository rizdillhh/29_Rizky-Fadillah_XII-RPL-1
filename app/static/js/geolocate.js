let searchTimeout;
const locationInput = document.getElementById('locationInput');
const suggestionsDiv = document.getElementById('locationSuggestions');

if (locationInput) {
  locationInput.addEventListener('input', function() {
    const query = this.value.trim();
    
    clearTimeout(searchTimeout);
    if (query.length < 2) {
      suggestionsDiv.style.display = 'none';
      return;
    }
    
    searchTimeout = setTimeout(() => {
      fetch(`/search-locations?q=${encodeURIComponent(query)}`)
        .then(r => r.json())
        .then(suggestions => {
          if (suggestions.length > 0) {
            suggestionsDiv.innerHTML = suggestions.map(s => 
              `<div class="p-2 border-bottom cursor-pointer" onclick="selectLocation('${s.name}')">${s.display}</div>`
            ).join('');
            suggestionsDiv.style.display = 'block';
          } else {
            suggestionsDiv.style.display = 'none';
          }
        })
        .catch(() => suggestionsDiv.style.display = 'none');
    }, 300);
  });
  
  document.addEventListener('click', function(e) {
    if (!locationInput.contains(e.target) && !suggestionsDiv.contains(e.target)) {
      suggestionsDiv.style.display = 'none';
    }
  });
}

function selectLocation(locationName) {
  locationInput.value = locationName;
  suggestionsDiv.style.display = 'none';
  locationInput.closest('form').submit();
}

function getLocationAndFetchWeather() {
  if (!navigator.geolocation) {
    alert('Geolocation tidak didukung');
    return;
  }
  
  const button = event.target;
  const originalText = button.textContent;
  button.textContent = 'Mendeteksi...';
  button.disabled = true;
  
  navigator.geolocation.getCurrentPosition(function(pos) {
    fetch('/geolocate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ lat: pos.coords.latitude, lon: pos.coords.longitude })
    }).then(r => r.json()).then(data => {
      if (data.ok && data.nearest_location) {
        window.location.href = `/cuaca?lokasi=${encodeURIComponent(data.nearest_location.toLowerCase())}`;
      } else {
        alert('Gagal mendeteksi lokasi: ' + (data.error || 'Unknown error'));
      }
    }).catch(() => {
      alert('Gagal mengirim data lokasi');
    }).finally(() => {
      button.textContent = originalText;
      button.disabled = false;
    });
  }, function(error) {
    let message = 'Gagal mendeteksi lokasi';
    switch(error.code) {
      case error.PERMISSION_DENIED:
        message = 'Akses lokasi ditolak. Silakan izinkan akses lokasi.';
        break;
      case error.POSITION_UNAVAILABLE:
        message = 'Informasi lokasi tidak tersedia.';
        break;
      case error.TIMEOUT:
        message = 'Timeout mendeteksi lokasi.';
        break;
    }
    alert(message);
    button.textContent = originalText;
    button.disabled = false;
  });
}