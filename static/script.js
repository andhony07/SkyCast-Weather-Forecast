"use strict";

(() => {
  const form = document.getElementById("search-form");
  const cityInput = document.getElementById("city-input");
  const searchButton = document.getElementById("search-button");
  const buttonLabel = searchButton.querySelector(".button-label");
  const cityChips = document.querySelectorAll(".city-chip");

  const emptyState = document.getElementById("empty-state");
  const loadingState = document.getElementById("loading-state");
  const errorState = document.getElementById("error-state");
  const errorMessage = document.getElementById("error-message");
  const weatherDashboard = document.getElementById("weather-dashboard");

  const locationName = document.getElementById("location-name");
  const locationMeta = document.getElementById("location-meta");
  const updatedTime = document.getElementById("updated-time");
  const temperatureValue = document.getElementById("temperature-value");
  const weatherIcon = document.getElementById("weather-icon");
  const conditionLabel = document.getElementById("condition-label");
  const feelsLikeValue = document.getElementById("feels-like-value");
  const humidityValue = document.getElementById("humidity-value");
  const windSpeedValue = document.getElementById("wind-speed-value");
  const coordinatesValue = document.getElementById("coordinates-value");
  const timezoneHint = document.getElementById("timezone-hint");

  function getWeatherIconSvg(iconName, isDay) {
    const cloudPath =
      '<path d="M18 46h28c6.6 0 12-5.2 12-11.6 0-5.8-4.4-10.6-10.1-11.4C46.2 16 40 11 32.5 11 23.4 11 16 18.2 16 27.1v1.1C10.9 29.4 7 34 7 39.4 7 43.1 11.9 46 18 46z" fill="#F4F9FF" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>';

    switch (iconName) {
      case "sun":
        if (!isDay) {
          return `
            <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M40 10a20 20 0 1 0 14 34A22 22 0 0 1 40 10z" fill="#DCEBFF" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>
              <circle cx="48" cy="18" r="2.2" fill="#FFFFFF"/>
              <circle cx="53" cy="27" r="1.6" fill="#DCEBFF"/>
            </svg>`;
        }
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="32" cy="32" r="13" fill="#FFD166"/>
            <g stroke="#FFE29A" stroke-width="3.5" stroke-linecap="round">
              <line x1="32" y1="7" x2="32" y2="13"/>
              <line x1="32" y1="51" x2="32" y2="57"/>
              <line x1="7" y1="32" x2="13" y2="32"/>
              <line x1="51" y1="32" x2="57" y2="32"/>
              <line x1="14.3" y1="14.3" x2="18.6" y2="18.6"/>
              <line x1="45.4" y1="45.4" x2="49.7" y2="49.7"/>
              <line x1="14.3" y1="49.7" x2="18.6" y2="45.4"/>
              <line x1="45.4" y1="18.6" x2="49.7" y2="14.3"/>
            </g>
          </svg>`;

      case "partly-cloudy":
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            ${
              isDay
                ? '<circle cx="44" cy="20" r="11" fill="#FFD166"/>'
                : '<path d="M46 9a11 11 0 1 0 8 18 12 12 0 0 1-8-18z" fill="#DCEBFF"/>'
            }
            ${cloudPath}
          </svg>`;

      case "fog":
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            ${cloudPath}
            <g stroke="#CFE5FF" stroke-width="3" stroke-linecap="round">
              <line x1="13" y1="52" x2="48" y2="52"/>
              <line x1="18" y1="58" x2="52" y2="58"/>
            </g>
          </svg>`;

      case "drizzle":
      case "rain":
      case "showers":
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            ${cloudPath}
            <g stroke="#7DD3FC" stroke-width="3.2" stroke-linecap="round">
              <line x1="22" y1="50" x2="19" y2="57"/>
              <line x1="33" y1="50" x2="30" y2="57"/>
              <line x1="44" y1="50" x2="41" y2="57"/>
            </g>
          </svg>`;

      case "snow":
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            ${cloudPath}
            <circle cx="22" cy="54" r="3" fill="#E8F3FF"/>
            <circle cx="33" cy="56" r="3" fill="#E8F3FF"/>
            <circle cx="44" cy="54" r="3" fill="#E8F3FF"/>
          </svg>`;

      case "thunderstorm":
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            ${cloudPath}
            <path d="M35 45l-8 10h6l-3 7 10-12h-6l3-5z" fill="#FFD166" stroke="#F4A261" stroke-width="1" stroke-linejoin="round"/>
          </svg>`;

      case "cloudy":
      default:
        return `
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            ${cloudPath}
          </svg>`;
    }
  }

  function setViewState(state) {
    emptyState.hidden = state !== "empty";
    loadingState.hidden = state !== "loading";
    errorState.hidden = state !== "error";
    weatherDashboard.hidden = state !== "ready";

    const isLoading = state === "loading";
    searchButton.disabled = isLoading;
    buttonLabel.textContent = isLoading ? "Loading..." : "Search";
  }

  function showError(message) {
    errorMessage.textContent = message;
    setViewState("error");
  }

  function formatCoord(value, posLabel, negLabel) {
    const abs = Math.abs(Number(value)).toFixed(2);
    return `${abs}°${Number(value) >= 0 ? posLabel : negLabel}`;
  }

  function renderWeather(data) {
    locationName.textContent = data.city;

    const metaParts = [];
    if (data.region && data.region !== data.city) {
      metaParts.push(data.region);
    }
    if (data.country) {
      metaParts.push(data.country);
    }
    locationMeta.textContent = metaParts.join(", ") || "Global location";

    updatedTime.textContent = `Updated ${data.updated_at}`;
    temperatureValue.textContent = Number(data.temperature).toFixed(1);
    conditionLabel.textContent = data.condition;
    weatherIcon.innerHTML = getWeatherIconSvg(data.icon, Boolean(data.is_day));

    feelsLikeValue.textContent = `${Number(data.feels_like).toFixed(1)}°C`;
    humidityValue.textContent = `${data.humidity}%`;
    windSpeedValue.textContent = `${Number(data.wind_speed).toFixed(1)} km/h`;

    const lat = formatCoord(data.latitude, "N", "S");
    const lon = formatCoord(data.longitude, "E", "W");
    coordinatesValue.textContent = `${lat}, ${lon}`;
    timezoneHint.textContent = data.timezone ? `Timezone: ${data.timezone}` : "Local observation";

    setViewState("ready");
  }

  async function searchCity(rawCity) {
    const city = rawCity.trim();
    if (!city) {
      showError("Please enter a city name to search.");
      cityInput.focus();
      return;
    }

    setViewState("loading");

    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 25000);

    try {
      const response = await fetch(`/api/weather?city=${encodeURIComponent(city)}`, {
        method: "GET",
        headers: { Accept: "application/json" },
        signal: controller.signal,
      });

      let payload = null;
      try {
        payload = await response.json();
      } catch {
        throw new Error("Received an invalid response from the server.");
      }

      if (!response.ok) {
        const msg =
          payload && typeof payload.error === "string"
            ? payload.error
            : "Could not retrieve weather data. Please try again.";
        showError(msg);
        return;
      }

      renderWeather(payload);
    } catch (err) {
      if (err && err.name === "AbortError") {
        showError("The request took too long to complete. Please try again.");
      } else {
        showError("Unable to connect to SkyCAst. Please ensure the server is running.");
      }
    } finally {
      window.clearTimeout(timer);
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    searchCity(cityInput.value);
  });

  cityChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const city = chip.dataset.city || "";
      cityInput.value = city;
      searchCity(city);
    });
  });

  setViewState("empty");
})();
