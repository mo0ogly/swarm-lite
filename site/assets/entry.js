/* Language of the browser, French by default. */
location.replace((navigator.language || 'fr').toLowerCase().startsWith('fr') ? 'fr/' : 'en/')
