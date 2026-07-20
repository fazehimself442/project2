const form = document.getElementById("routeForm");
const resultsCard = document.getElementById("resultsCard");
const resultRoute = document.getElementById("resultRoute");
const resultTransport = document.getElementById("resultTransport");
const resultTime = document.getElementById("resultTime");
const resultFare = document.getElementById("resultFare");
const resultAdvice = document.getElementById("resultAdvice");

const routes = {
  "Westlands-CBD": { distance: 9, advice: "Use the expressway or Ngong Road. Matatu and bus are usually best during non-peak hours." },
  "CBD-Karen": { distance: 16, advice: "Take a matatu or taxi via Langata Road for the fastest travel time." },
  "Ngong Road-CBD": { distance: 14, advice: "Ngong Road matatus are frequent. A taxi or boda boda is faster if you need time savings." },
  "Thika Road-CBD": { distance: 18, advice: "Buses and matatus along Thika Road are reliable; leave before peak congestion if possible." },
  "Syokimau-CBD": { distance: 22, advice: "Take a commuter train to Parklands and finish with a short matatu or taxi ride." },
  "Kilimani-CBD": { distance: 7, advice: "Kilimani to CBD is quick by matatu or boda boda, especially when traffic is moderate." },
  "Rongai-CBD": { distance: 24, advice: "Rongai to the city can be slow in peak hours, so consider departing early." },
  "Mombasa Road-CBD": { distance: 11, advice: "Mombasa Road has many buses and matatus; taxis are best for faster trips." },
};

const transportModes = {
  matatu: { label: "Matatu", speed: 24, farePerKm: 18 },
  bus: { label: "Bus", speed: 22, farePerKm: 16 },
  boda: { label: "Boda Boda", speed: 30, farePerKm: 35 },
  taxi: { label: "Taxi", speed: 28, farePerKm: 45 },
};

function formatMinutes(minutes) {
  const hours = Math.floor(minutes / 60);
  const mins = Math.round(minutes % 60);
  if (hours > 0) {
    return `${hours}h ${mins}m`;
  }
  return `${mins}m`;
}

function calculateEstimate(origin, destination, transport) {
  const routeKey = `${origin}-${destination}`;
  const reverseKey = `${destination}-${origin}`;
  const route = routes[routeKey] || routes[reverseKey];

  let distance = route ? route.distance : 12;
  const advice = route ? route.advice : "Choose the fastest local matatu or bus line for your route.";

  const mode = transportModes[transport];
  const rawTime = (distance / mode.speed) * 60;
  const trafficPenalty = 1 + ((new Date().getHours() >= 7 && new Date().getHours() <= 9) || (new Date().getHours() >= 16 && new Date().getHours() <= 18) ? 0.18 : 0.08);
  const minutes = rawTime * trafficPenalty;
  const fare = Math.max(40, Math.round(distance * mode.farePerKm));

  return {
    distance,
    timeText: formatMinutes(minutes),
    fareText: `KES ${fare}`,
    advice,
  };
}

form.addEventListener("submit", (event) => {
  event.preventDefault();

  const origin = form.origin.value.trim();
  const destination = form.destination.value.trim();
  const transport = form.transport.value;
  const departure = form.departure.value;

  if (!origin || !destination || origin.toLowerCase() === destination.toLowerCase()) {
    alert("Please enter different origin and destination points.");
    return;
  }

  const estimate = calculateEstimate(origin, destination, transport);
  resultRoute.textContent = `${origin} → ${destination}`;
  resultTransport.textContent = transportModes[transport].label;
  resultTime.textContent = estimate.timeText;
  resultFare.textContent = estimate.fareText;
  resultAdvice.textContent = estimate.advice + ` Leave around ${departure} for best timing.`;

  resultsCard.hidden = false;
  resultsCard.scrollIntoView({ behavior: "smooth", block: "start" });
});
