/**
 * CitizenFix Interactive Map Helper
 * Supports Google Maps API with automatic graceful degradation to Leaflet (OpenStreetMap)
 */

let leafletMap = null;
let leafletMarker = null;

document.addEventListener('DOMContentLoaded', function () {
    const defaultLat = 28.6139; // New Delhi default center
    const defaultLng = 77.2090;

    // 1. Complaint Submission Map Picker
    const mapPickerElem = document.getElementById('mapPicker');
    if (mapPickerElem) {
        initSubmissionMapPicker(defaultLat, defaultLng);
    }

    // 2. Complaint Detail Single Marker Map
    const detailMapElem = document.getElementById('detailMap');
    if (detailMapElem) {
        const lat = parseFloat(detailMapElem.dataset.lat) || defaultLat;
        const lng = parseFloat(detailMapElem.dataset.lng) || defaultLng;
        const title = detailMapElem.dataset.title || 'Complaint Location';
        initDetailMap(lat, lng, title);
    }

    // 3. Officer GIS Dashboard Map View
    const officerMapElem = document.getElementById('officerDashboardMap');
    if (officerMapElem) {
        initOfficerDashboardMap(defaultLat, defaultLng);
    }
});

/**
 * Initialize Submission Pin Picker (Leaflet Fallback)
 */
function initSubmissionMapPicker(lat, lng) {
    const latInput = document.getElementById('latitude');
    const lngInput = document.getElementById('longitude');
    const addressInput = document.getElementById('address');
    const btnDetect = document.getElementById('btnDetectLocation');
    const alertBox = document.getElementById('locationAlertBox');
    const alertContent = document.getElementById('locationAlertContent');
    const alertText = document.getElementById('locationAlertText');

    // Create Leaflet Map instance
    leafletMap = L.map('mapPicker').setView([lat, lng], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(leafletMap);

    leafletMarker = L.marker([lat, lng], { draggable: true }).addTo(leafletMap);

    function showAlert(message, type = 'info') {
        if (!alertBox || !alertText) return;
        alertText.innerHTML = message;
        if (alertContent) {
            alertContent.className = `alert alert-${type} py-2 px-3 mb-0 rounded-3 small d-flex align-items-center justify-content-between`;
        }
        alertBox.classList.remove('d-none');
    }

    function updateCoordinatesInput(newLat, newLng, fetchAddress = true) {
        if (latInput) latInput.value = newLat.toFixed(6);
        if (lngInput) lngInput.value = newLng.toFixed(6);

        if (fetchAddress) {
            fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${newLat}&lon=${newLng}`)
                .then(res => res.json())
                .then(data => {
                    if (data && data.display_name && addressInput) {
                        const parts = data.display_name.split(',');
                        const shortAddr = parts.slice(0, 3).join(',').trim();
                        addressInput.value = shortAddr;
                    }
                })
                .catch(() => {
                    if (addressInput && (!addressInput.value || addressInput.value.includes('GeoTag') || addressInput.value.includes('Location'))) {
                        addressInput.value = `GeoTag (${newLat.toFixed(4)}, ${newLng.toFixed(4)})`;
                    }
                });
        }
    }

    // Draggable event handler
    leafletMarker.on('dragend', function (e) {
        const position = leafletMarker.getLatLng();
        updateCoordinatesInput(position.lat, position.lng);
        showAlert('<i class="fa-solid fa-location-dot me-1 text-primary"></i> Pin moved. Address & coordinates updated automatically.', 'success');
    });

    // Map click event handler
    leafletMap.on('click', function (e) {
        const clickedLat = e.latlng.lat;
        const clickedLng = e.latlng.lng;
        leafletMarker.setLatLng([clickedLat, clickedLng]);
        updateCoordinatesInput(clickedLat, clickedLng);
        showAlert('<i class="fa-solid fa-location-dot me-1 text-primary"></i> Location selected on map.', 'success');
    });

    // Multi-tier Geolocation function
    function detectUserLocation(isAuto = false) {
        if (btnDetect) {
            btnDetect.disabled = true;
            btnDetect.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i> Locating GPS...';
        }

        // Tier 1: Try Native Browser Geolocation API
        if ("geolocation" in navigator) {
            navigator.geolocation.getCurrentPosition(
                position => {
                    const userLat = position.coords.latitude;
                    const userLng = position.coords.longitude;

                    leafletMap.setView([userLat, userLng], 16);
                    leafletMarker.setLatLng([userLat, userLng]);
                    updateCoordinatesInput(userLat, userLng);

                    if (btnDetect) {
                        btnDetect.disabled = false;
                        btnDetect.innerHTML = '<i class="fa-solid fa-check text-success me-1"></i> GPS Detected';
                    }
                    showAlert('<i class="fa-solid fa-circle-check me-1 text-success"></i> GPS location detected successfully!', 'success');
                },
                geoError => {
                    console.log('Native GPS failed or blocked. Trying IP geolocation fallback...', geoError);
                    fallbackToIPLocation(isAuto);
                },
                { enableHighAccuracy: true, timeout: 6000, maximumAge: 60000 }
            );
        } else {
            fallbackToIPLocation(isAuto);
        }
    }

    // Tier 2: IP-based location fallback
    function fallbackToIPLocation(isAuto) {
        fetch('https://ipapi.co/json/')
            .then(res => res.json())
            .then(data => {
                if (data && data.latitude && data.longitude) {
                    const ipLat = parseFloat(data.latitude);
                    const ipLng = parseFloat(data.longitude);

                    leafletMap.setView([ipLat, ipLng], 14);
                    leafletMarker.setLatLng([ipLat, ipLng]);
                    updateCoordinatesInput(ipLat, ipLng);

                    if (addressInput && (!addressInput.value || addressInput.value.includes('GeoTag'))) {
                        addressInput.value = `${data.city || ''}, ${data.region || ''} ${data.country_name || ''}`.trim();
                    }

                    if (btnDetect) {
                        btnDetect.disabled = false;
                        btnDetect.innerHTML = '<i class="fa-solid fa-location-crosshairs text-info me-1"></i> Location Detected';
                    }
                    showAlert('<i class="fa-solid fa-location-crosshairs me-1 text-info"></i> Estimated location detected from connection. Drag pin or click map to pinpoint exact location.', 'info');
                } else {
                    handleLocationFailure(isAuto);
                }
            })
            .catch(() => {
                handleLocationFailure(isAuto);
            });
    }

    function handleLocationFailure(isAuto) {
        if (btnDetect) {
            btnDetect.disabled = false;
            btnDetect.innerHTML = '<i class="fa-solid fa-crosshairs me-1 text-danger"></i> Detect My GPS Location';
        }
        if (!isAuto) {
            showAlert('<i class="fa-solid fa-triangle-exclamation me-1 text-warning"></i> GPS auto-detect unavailable. Please click directly on the map or drag the pin to set your location.', 'warning');
        }
    }

    // Attach click handler to button
    if (btnDetect) {
        btnDetect.addEventListener('click', function () {
            detectUserLocation(false);
        });
    }

    // Auto-detect location on initial load
    detectUserLocation(true);
}

/**
 * Initialize Single Detail Map View
 */
function initDetailMap(lat, lng, title) {
    const map = L.map('detailMap').setView([lat, lng], 15);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    L.marker([lat, lng]).addTo(map)
        .bindPopup(`<strong>${title}</strong><br>Lat: ${lat}, Lng: ${lng}`)
        .openPopup();
}

/**
 * Initialize Officer GIS Dashboard Map View
 */
function initOfficerDashboardMap(defaultLat, defaultLng) {
    const map = L.map('officerDashboardMap').setView([defaultLat, defaultLng], 12);
    window.officerMapInstance = map;

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    // Fetch complaints GeoJSON from API
    fetch('/api/complaints-geojson')
        .then(response => response.json())
        .then(data => {
            if (data.success && data.complaints.length > 0) {
                const bounds = [];

                data.complaints.forEach(c => {
                    let color = '#2563eb'; // Low Priority (Blue)
                    if (c.priority === 'High') color = '#ef4444';      // High Priority (Red)
                    else if (c.priority === 'Medium') color = '#f59e0b'; // Medium Priority (Yellow)

                    const circleMarker = L.circleMarker([c.latitude, c.longitude], {
                        radius: 9,
                        fillColor: color,
                        color: '#ffffff',
                        weight: 2,
                        opacity: 1,
                        fillOpacity: 0.85
                    }).addTo(map);

                    const popupHtml = `
                        <div style="min-width: 180px;">
                            <div class="fw-bold text-dark mb-1">#${c.id} - ${c.title}</div>
                            <div class="badge bg-secondary mb-1">${c.category}</div>
                            <div class="small text-muted mb-2">Priority: <strong>${c.priority}</strong> | Status: ${c.status}</div>
                            <a href="/officer/complaint/${c.id}" class="btn btn-xs btn-primary text-white py-1 px-2 text-decoration-none rounded small">
                                Manage Ticket #${c.id}
                            </a>
                        </div>
                    `;

                    circleMarker.bindPopup(popupHtml);
                    bounds.push([c.latitude, c.longitude]);
                });

                if (bounds.length > 0) {
                    map.fitBounds(bounds, { padding: [30, 30] });
                }
            }
        })
        .catch(err => console.error('Error fetching officer map data:', err));
}
