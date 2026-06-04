// API Configuration
const BASE_URL = 'http://127.0.0.1:5000';
const FRONTEND_ORIGIN = 'http://127.0.0.1:5500';
const TOKEN_KEY = 'ovms_admin_token';

const API_ENDPOINTS = {
  TEST: `${BASE_URL}/api/test`,
  VOTER_REGISTER: `${BASE_URL}/api/voter/register`,
  VOTER_LOGIN: `${BASE_URL}/api/voter/login`,
  VERIFY_OTP: `${BASE_URL}/api/voter/verify-otp`,
  CAST_VOTE: `${BASE_URL}/api/vote`,
  ADMIN_LOGIN: `${BASE_URL}/api/admin/login`,
  ADMIN_LOGOUT: `${BASE_URL}/api/admin/logout`,
  CHECK_ADMIN_AUTH: `${BASE_URL}/api/admin/check-auth`,
  ADMIN_REGISTER: `${BASE_URL}/api/admin/register`,
  ADMIN_VERIFY_OTP: `${BASE_URL}/api/admin/verify-otp`,
  ADMIN_STATISTICS: `${BASE_URL}/api/admin/statistics`,
  ADMIN_ELECTIONS: `${BASE_URL}/api/admin/elections`,
  ADMIN_CANDIDATES: `${BASE_URL}/api/admin/candidates`,
  ADMIN_VOTERS: `${BASE_URL}/api/admin/voters`,
  ADMIN_VOTES_CAST: `${BASE_URL}/api/admin/votes-cast`,
  PASSWORD_RESET_REQUEST: `${BASE_URL}/api/voter/request-password-reset`,
  PASSWORD_RESET: `${BASE_URL}/api/voter/reset-password`,
  // keep both plural and singular forms so front-end can try correct one
  ELECTIONS: `${BASE_URL}/api/elections`,
  ELECTION: `${BASE_URL}/api/election`,
  CREATE_ELECTION: `${BASE_URL}/api/election/create`,
  CREATE_CANDIDATE: `${BASE_URL}/api/candidate/create`
};

// Token helpers (consistent key)
function saveAdminToken(token) {
  try { localStorage.setItem(TOKEN_KEY, token); } catch (e) { console.warn('saveAdminToken error', e); }
}
function getAdminToken() {
  try { return localStorage.getItem(TOKEN_KEY) || null; } catch (e) { console.warn('getAdminToken error', e); return null; }
}
function clearAdminToken() {
  try { localStorage.removeItem(TOKEN_KEY); } catch (e) { console.warn('clearAdminToken error', e); }
}

// Unified flexible apiCall available on window
window.apiCall = async function apiCall(endpointOrPath, method = 'GET', data = null, useToken = true) {
  try {
    if (!endpointOrPath) throw new Error('apiCall: endpointOrPath is required');

    // Normalize URL
    let url = endpointOrPath;
    if (typeof url === 'string' && !url.startsWith('http://') && !url.startsWith('https://')) {
      // ensure leading slash
      if (!url.startsWith('/')) url = '/' + url;
      const base = BASE_URL.endsWith('/') ? BASE_URL.slice(0, -1) : BASE_URL;
      url = base + url;
    }

    const headers = {};
    if (data !== null && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
      headers['Content-Type'] = 'application/json';
    }

    if (useToken) {
      const token = getAdminToken();
      if (token) headers['Authorization'] = `Bearer ${token}`;
    }

    const opts = {
      method,
      headers,
      credentials: 'include'
    };

    if (data !== null && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
      opts.body = JSON.stringify(data);
    }

    const res = await fetch(url, opts);
    const text = await res.text();
    let parsed = null;
    try { parsed = text ? JSON.parse(text) : null; } catch (e) { parsed = text; }

    return { success: res.ok, status: res.status, data: parsed };
  } catch (err) {
    console.error('apiCall error', err);
    return { success: false, status: 0, data: { message: err && err.message ? err.message : String(err) } };
  }
};

// Convenience: isAdminLoggedIn
async function isAdminLoggedIn() {
  try {
    const result = await window.apiCall(API_ENDPOINTS.CHECK_ADMIN_AUTH, 'GET');
    console.log('Admin auth check result:', result);
    return result.success && result.data && result.data.authenticated === true;
  } catch (e) {
    console.error('isAdminLoggedIn error', e);
    return false;
  }
}

// expose token helpers and auth check on window for pages
window.saveAdminToken = saveAdminToken;
window.getAdminToken = getAdminToken;
window.clearAdminToken = clearAdminToken;
window.isAdminLoggedIn = isAdminLoggedIn;
