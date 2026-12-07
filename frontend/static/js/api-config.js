(function (global) {
	'use strict';

	// Replaced at build time on Vercel when API_BASE_URL is set,
	// or can be set manually to your Render backend URL (e.g. 'https://circuitsphere-backend.onrender.com').
	const CONFIGURED_API_BASE_URL = '';

	function resolveApiBaseUrl() {
		if (typeof global.__API_BASE_URL__ === 'string' && global.__API_BASE_URL__.trim()) {
			return global.__API_BASE_URL__.trim().replace(/\/+$/, '');
		}
		if (CONFIGURED_API_BASE_URL && CONFIGURED_API_BASE_URL.trim()) {
			return CONFIGURED_API_BASE_URL.trim().replace(/\/+$/, '');
		}
		const host = global.location && global.location.hostname;
		if (host === 'localhost' || host === '127.0.0.1') {
			return 'http://127.0.0.1:5000';
		}
		return '';
	}

	const API_BASE_URL = resolveApiBaseUrl();

	global.CIRCUITSPHERE_API_BASE_URL = API_BASE_URL;
	global.getApiUrl = function (endpoint) {
		const normalized = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
		if (API_BASE_URL) {
			return `${API_BASE_URL}${normalized}`;
		}
		if (global.location && global.location.hostname !== 'localhost' && global.location.hostname !== '127.0.0.1') {
			console.warn('[CircuitSphere] API_BASE_URL is not configured. Set API_BASE_URL in Vercel Environment Variables or static/js/api-config.js.');
		}
		return normalized;
	};
})(window);
