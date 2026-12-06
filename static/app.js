/**
 * Weather app frontend logic.
 * Handles form submission, API calls, and result rendering.
 */
(function () {
    'use strict';

    function getForm() {
        return document.getElementById('city-form');
    }

    function getCityInput() {
        return document.getElementById('city-input');
    }

    function getResultCard() {
        return document.getElementById('result-card');
    }

    function getErrorMessage() {
        return document.getElementById('error-message');
    }

    function showResult(temperatureC, icon, suggestions) {
        var card = getResultCard();
        var errorEl = getErrorMessage();
        if (!card) return;

        errorEl.textContent = '';
        card.style.display = 'block';

        var iconSvg = buildIconSvg(icon);
        var suggestionsHtml = buildSuggestionsHtml(suggestions);

        card.innerHTML =
            '<div class="result-header">' +
                '<span class="temp-display">' + temperatureC + '°C</span>' +
                iconSvg +
            '</div>' +
            '<ul class="suggestions-list">' + suggestionsHtml + '</ul>';
    }

    function showError(message) {
        var card = getResultCard();
        var errorEl = getErrorMessage();
        if (card) {
            card.style.display = 'none';
        }
        if (errorEl) {
            errorEl.textContent = message;
        }
    }

    function buildIconSvg(icon) {
        if (icon === 'rain') {
            return '<svg class="weather-icon" viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="#3b82f6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
                '<path d="M20 16.2A4.5 4.5 0 0 0 17.5 8h-1.8A7 7 0 1 0 5 14.9"/>' +
                '<line x1="8" y1="19" x2="8" y2="21"/>' +
                '<line x1="12" y1="19" x2="12" y2="21"/>' +
                '<line x1="16" y1="19" x2="16" y2="21"/>' +
                '</svg>';
        }
        // default: sun
        return '<svg class="weather-icon" viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
            '<circle cx="12" cy="12" r="5"/>' +
            '<line x1="12" y1="1" x2="12" y2="3"/>' +
            '<line x1="12" y1="21" x2="12" y2="23"/>' +
            '<line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>' +
            '<line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>' +
            '<line x1="1" y1="12" x2="3" y2="12"/>' +
            '<line x1="21" y1="12" x2="23" y2="12"/>' +
            '<line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>' +
            '<line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>' +
            '</svg>';
    }

    function buildSuggestionsHtml(suggestions) {
        if (!suggestions || suggestions.length === 0) {
            return '<li>No specific suggestions.</li>';
        }
        return suggestions.map(function (s) {
            return '<li>' + escapeHtml(s) + '</li>';
        }).join('');
    }

    function escapeHtml(str) {
        var div = document.createElement('div');
        div.appendChild(document.createTextNode(str));
        return div.innerHTML;
    }

    async function handleFormSubmit(event) {
        event.preventDefault();
        var input = getCityInput();
        var city = input ? input.value.trim() : '';
        if (!city) return;

        showError('');

        try {
            var geocodeResp = await fetch('/api/geocode?city=' + encodeURIComponent(city));
            if (geocodeResp.status === 404) {
                showError('City not found');
                return;
            }
            if (!geocodeResp.ok) {
                var errBody = await geocodeResp.json().catch(function () { return {}; });
                showError(errBody.error || 'Geocoding service unavailable');
                return;
            }

            var geoData = await geocodeResp.json();
            var lat = geoData.latitude;
            var lon = geoData.longitude;

            var weatherResp = await fetch('/api/weather?lat=' + encodeURIComponent(lat) + '&lon=' + encodeURIComponent(lon));
            if (!weatherResp.ok) {
                var wErrBody = await weatherResp.json().catch(function () { return {}; });
                showError(wErrBody.error || 'Weather service unavailable');
                return;
            }

            var weatherData = await weatherResp.json();
            showResult(weatherData.temperature_c, weatherData.icon, weatherData.suggestions);
        } catch (e) {
            showError('Network error. Please try again.');
        }
    }

    function init() {
        var form = getForm();
        if (form) {
            form.addEventListener('submit', handleFormSubmit);
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
