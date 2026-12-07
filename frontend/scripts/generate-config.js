const fs = require('fs');
const path = require('path');

const rawUrl =
	process.env.API_BASE_URL ||
	process.env.NEXT_PUBLIC_API_URL ||
	process.env.VITE_API_URL ||
	process.env.RENDER_BACKEND_URL ||
	'';

const apiBaseUrl = rawUrl.trim().replace(/\/+$/, '');

if (!apiBaseUrl) {
	console.log('[build-config] No API_BASE_URL env var set; keeping existing static/js/api-config.js.');
	process.exit(0);
}

const configPath = path.join(__dirname, '..', 'static', 'js', 'api-config.js');
const content = fs.readFileSync(configPath, 'utf8');
const updated = content.replace(
	/const CONFIGURED_API_BASE_URL = ['"][^'"]*['"];/,
	`const CONFIGURED_API_BASE_URL = ${JSON.stringify(apiBaseUrl)};`
);

if (updated === content && !content.includes(JSON.stringify(apiBaseUrl))) {
	throw new Error('Could not find CONFIGURED_API_BASE_URL placeholder in static/js/api-config.js');
}

fs.writeFileSync(configPath, updated, 'utf8');
console.log(`[build-config] Configured API_BASE_URL -> ${apiBaseUrl}`);
