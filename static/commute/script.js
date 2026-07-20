document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("routeForm");
  if (form) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const formData = new FormData(form);
      const response = await fetch(form.action, {
        method: "POST",
        body: formData,
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
      });
      if (!response.ok) {
        const payload = await response.json();
        alert(payload.error || "Unable to estimate route.");
        return;
      }
      const data = await response.json();
      alert(
        `Route: ${data.route}\nTransport: ${data.transport_label}\nTime: ${data.time_text}\nFare: ${data.fare_text}\nAdvice: ${data.advice}`
      );
    });
  }

  const mapContainer = document.getElementById("map");
  const statusEl = document.getElementById("mapStatus");
  const destinationSearch = document.getElementById("destinationSearch");
  const pickupSelect = document.getElementById("pickupSelect");
  const locateBtn = document.getElementById("locateBtn");

  if (!mapContainer || !window.L) {
    return;
  }

  const map = window.L.map("map", { zoomControl: true }).setView([-1.2921, 36.8219], 12);
  window.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap contributors",
  }).addTo(map);

  const userMarker = window.L.circleMarker([-1.2921, 36.8219], {
    radius: 8,
    color: "#2563eb",
    fillColor: "#60a5fa",
    fillOpacity: 0.9,
  }).addTo(map);

  const driverMarkers = [];
  const nearbyDrivers = [
    { name: "Driver A", lat: -1.286, lng: 36.82 },
    { name: "Driver B", lat: -1.298, lng: 36.805 },
    { name: "Driver C", lat: -1.28, lng: 36.835 },
  ];

  const updateDrivers = () => {
    driverMarkers.forEach((marker) => marker.remove());
    driverMarkers.length = 0;
    nearbyDrivers.forEach((driver) => {
      const marker = window.L.marker([driver.lat, driver.lng], {
        title: driver.name,
      }).addTo(map);
      marker.bindPopup(`${driver.name}<br />Nearby now`);
      driverMarkers.push(marker);
    });
  };

  const updatePickup = () => {
    const pickup = pickupSelect?.value;
    if (!pickup) {
      return;
    }
    const pickupPoints = {
      Westlands: [-1.264, 36.8],
      CBD: [-1.286, 36.8219],
      Kilimani: [-1.287, 36.784],
      Karen: [-1.316, 36.706],
      Langata: [-1.318, 36.786],
    };
    const point = pickupPoints[pickup];
    if (point) {
      map.setView(point, 14);
      window.L.circleMarker(point, {
        radius: 7,
        color: "#f59e0b",
        fillColor: "#fcd34d",
        fillOpacity: 0.95,
      }).addTo(map).bindPopup(`Pickup point: ${pickup}`).openPopup();
    }
  };

  const updateStatus = (message) => {
    if (statusEl) {
      statusEl.textContent = message;
    }
  };

  const setUserLocation = (lat, lng) => {
    userMarker.setLatLng([lat, lng]);
    map.setView([lat, lng], 13);
    updateStatus(`Your location updated • Lat ${lat.toFixed(4)}, Lng ${lng.toFixed(4)}`);
  };

  const watchLocation = () => {
    if (!navigator.geolocation) {
      updateStatus("Geolocation is not supported in this browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        setUserLocation(latitude, longitude);
        updateDrivers();
      },
      () => {
        updateStatus("Unable to access your current location. Showing default Nairobi view.");
      }
    );

    navigator.geolocation.watchPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        setUserLocation(latitude, longitude);
      },
      () => {},
      { enableHighAccuracy: true, maximumAge: 10000, timeout: 20000 }
    );
  };

  if (locateBtn) {
    locateBtn.addEventListener("click", watchLocation);
  }

  if (destinationSearch) {
    destinationSearch.addEventListener("change", (event) => {
      const query = event.target.value.trim();
      if (!query) {
        return;
      }
      updateStatus(`Destination search: ${query}`);
      map.setView([-1.2921, 36.8219], 13);
    });
  }

  if (pickupSelect) {
    pickupSelect.addEventListener("change", updatePickup);
  }

  watchLocation();
  updateDrivers();
});
