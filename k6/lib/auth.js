/**
 * OAuth2 Authentication Module for K6
 * 
 * Handles OAuth2 authentication flow equivalent to the Locust oauth2.py
 * Supports authorization code flow with form parsing.
 */

import http from 'k6/http';
import { check, fail } from 'k6';
import { config, userCredentials } from '../config.js';

const USER_AGENT = 'DRC-Perf-Test/1.0 (K6)';
const TOKEN_MASK_LENGTH = 8;

/**
 * Token storage for managing cached tokens
 */
const tokenCache = {
  accessToken: null,
  refreshToken: null,
  expiryTime: null,
  expiryBuffer: 60 // seconds before expiry to refresh
};

/**
 * Parse CSRF token from HTML response
 */
function parseCSRFToken(html) {
  if (!html) {
    return null;
  }
  
  // Match csrfmiddlewaretoken input field
  var csrfMatch = html.match(/name=['"]csrfmiddlewaretoken['"][^>]*value=['"]([^'"]+)['"]/i);
  if (csrfMatch) {
    return csrfMatch[1];
  }
  
  // Try to match from meta tag
  var metaMatch = html.match(/name=['"]csrf-token['"][^>]*content=['"]([^'"]+)['"]/i);
  if (metaMatch) {
    return metaMatch[1];
  }
  
  return null;
}

/**
 * Parse form action URL from HTML
 */
function parseFormAction(html, baseUrl) {
  if (!html) {
    return baseUrl;
  }
  
  var actionMatch = html.match(/<form[^>]*action=['"]([^'"]*)['"]/i);
  if (actionMatch && actionMatch[1]) {
    var action = actionMatch[1];
    if (action.indexOf('http') === 0) {
      return action;
    }
    if (action.indexOf('/') === 0) {
      var urlParts = baseUrl.match(/^(https?:\/\/[^/]+)/);
      return urlParts ? urlParts[1] + action : action;
    }
    return baseUrl.replace(/\/[^/]*$/, '/') + action;
  }
  return baseUrl;
}

/**
 * Parse hidden form fields from HTML
 */
function parseHiddenFields(html) {
  var fields = {};
  if (!html) {
    return fields;
  }
  
  var regex = /<input[^>]*type=['"]hidden['"][^>]*name=['"]([^'"]+)['"][^>]*value=['"]([^'"]*)['"]/gi;
  var match;
  while ((match = regex.exec(html)) !== null) {
    fields[match[1]] = match[2];
  }
  return fields;
}

/**
 * Extract authorization code from URL
 */
function extractCodeFromUrl(url) {
  const codeMatch = url.match(/[?&]code=([^&]+)/);
  return codeMatch ? codeMatch[1] : null;
}

/**
 * Get authorization URL with parameters
 */
function getAuthorizationUrl() {
  const params = {
    response_type: 'code',
    client_id: userCredentials.clientId,
    client_secret: userCredentials.clientSecret,
    redirect_uri: config.auth.redirectUri
  };

  if (config.auth.state) {
    params.state = config.auth.state;
  }

  var queryParts = [];
  for (var key in params) {
    queryParts.push(encodeURIComponent(key) + '=' + encodeURIComponent(params[key]));
  }
  var queryString = queryParts.join('&');

  const response = http.get(`${config.auth.authUrl}?${queryString}`, {
    headers: { 'User-Agent': USER_AGENT },
    redirects: 10,
    timeout: `${config.api.timeout}ms`
  });

  check(response, {
    'Authorization URL accessible': (r) => r.status === 200
  });

  return response.url;
}

/**
 * Perform login with credentials
 */
function performLogin(loginUrl) {
  // First, get the login page to obtain CSRF token
  const loginPageResponse = http.get(loginUrl, {
    headers: { 'User-Agent': USER_AGENT },
    timeout: `${config.api.timeout}ms`
  });

  const csrfToken = parseCSRFToken(loginPageResponse.body);
  
  // Prepare login data
  const loginData = {
    username: userCredentials.username,
    password: userCredentials.password
  };

  if (csrfToken) {
    loginData.csrfmiddlewaretoken = csrfToken;
  }

  // Submit login form
  const loginResponse = http.post(loginUrl, loginData, {
    headers: {
      'User-Agent': USER_AGENT,
      'Referer': loginUrl,
      'Content-Type': 'application/x-www-form-urlencoded'
    },
    redirects: 0, // Don't follow redirects to capture intermediate responses
    timeout: `${config.api.timeout}ms`
  });

  return loginResponse;
}

/**
 * Handle intermediate login form (if present)
 */
function handleIntermediateForm(loginResponse, loginUrl) {
  const html = loginResponse.body;
  const formAction = parseFormAction(html, loginUrl);
  const csrfToken = parseCSRFToken(html);
  const hiddenFields = parseHiddenFields(html);

  const continuationData = Object.assign({}, hiddenFields, {
    csrfmiddlewaretoken: csrfToken || '',
    username: userCredentials.username,
    password: userCredentials.password,
    next: hiddenFields.next || '',
    login_button_pressed: 'Log In'
  });

  const continuationResponse = http.post(formAction, continuationData, {
    headers: {
      'User-Agent': USER_AGENT,
      'Referer': loginResponse.url,
      'Content-Type': 'application/x-www-form-urlencoded'
    },
    redirects: 10,
    timeout: `${config.api.timeout}ms`
  });

  // Check if we got the authorization code
  const code = extractCodeFromUrl(continuationResponse.url);
  if (code) {
    return { code, response: null };
  }

  return { code: null, response: continuationResponse };
}

/**
 * Handle authorization form (grant access)
 */
function handleAuthorizationForm(continuationResponse) {
  const html = continuationResponse.body;
  const formAction = parseFormAction(html, continuationResponse.url);
  const hiddenFields = parseHiddenFields(html);

  const authData = Object.assign({}, hiddenFields, {
    allow: 'Authorize'
  });

  const authResponse = http.post(formAction, authData, {
    headers: {
      'User-Agent': USER_AGENT,
      'Referer': continuationResponse.url,
      'Content-Type': 'application/x-www-form-urlencoded'
    },
    redirects: 10,
    timeout: `${config.api.timeout}ms`
  });

  const code = extractCodeFromUrl(authResponse.url);
  if (!code) {
    console.error(`Authorization code not found in response URL: ${authResponse.url}`);
    fail('Failed to obtain authorization code');
  }

  return code;
}

/**
 * Get authorization code through OAuth2 flow
 */
export function getAuthorizationCode() {
  const loginUrl = getAuthorizationUrl();
  const loginResponse = performLogin(loginUrl);
  
  const { code, response } = handleIntermediateForm(loginResponse, loginUrl);
  
  if (code) {
    return code;
  }

  return handleAuthorizationForm(response);
}

/**
 * Exchange authorization code for tokens
 */
export function exchangeCodeForToken(code) {
  const tokenData = {
    grant_type: 'authorization_code',
    code: code,
    redirect_uri: config.auth.redirectUri,
    client_id: userCredentials.clientId,
    client_secret: userCredentials.clientSecret
  };

  const response = http.post(config.auth.tokenUrl, tokenData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      'User-Agent': USER_AGENT
    },
    timeout: `${config.api.timeout}ms`
  });

  const success = check(response, {
    'Token exchange successful': (r) => r.status === 200
  });

  if (!success) {
    console.error(`Token exchange failed: ${response.status} - ${response.body}`);
    fail('Failed to exchange code for token');
  }

  const tokenResponse = response.json();
  
  // Cache the token
  tokenCache.accessToken = tokenResponse.access_token;
  tokenCache.refreshToken = tokenResponse.refresh_token;
  tokenCache.expiryTime = Date.now() + (tokenResponse.expires_in || 3600) * 1000;

  return {
    accessToken: tokenResponse.access_token,
    refreshToken: tokenResponse.refresh_token,
    expiresIn: tokenResponse.expires_in
  };
}

/**
 * Refresh access token using refresh token
 */
export function refreshAccessToken() {
  if (!tokenCache.refreshToken) {
    console.warn('No refresh token available, performing full OAuth flow');
    return getToken();
  }

  const refreshData = {
    grant_type: 'refresh_token',
    refresh_token: tokenCache.refreshToken,
    client_id: userCredentials.clientId,
    client_secret: userCredentials.clientSecret
  };

  const response = http.post(config.auth.tokenUrl, refreshData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      'User-Agent': USER_AGENT
    },
    timeout: `${config.api.timeout}ms`
  });

  if (response.status !== 200) {
    console.warn('Token refresh failed, performing full OAuth flow');
    return getToken();
  }

  const tokenResponse = response.json();
  
  // Update cache
  tokenCache.accessToken = tokenResponse.access_token;
  if (tokenResponse.refresh_token) {
    tokenCache.refreshToken = tokenResponse.refresh_token;
  }
  tokenCache.expiryTime = Date.now() + (tokenResponse.expires_in || 3600) * 1000;

  const maskedToken = tokenCache.accessToken.substring(0, TOKEN_MASK_LENGTH) + '...';
  console.log(`Token refreshed successfully: ${maskedToken}`);

  return {
    accessToken: tokenCache.accessToken,
    refreshToken: tokenCache.refreshToken,
    expiresIn: tokenResponse.expires_in
  };
}

/**
 * Get valid access token (main entry point)
 * Handles caching, expiry, and automatic refresh
 */
export function getToken() {
  const now = Date.now();
  
  // Check if we have a valid cached token
  if (tokenCache.accessToken && tokenCache.expiryTime) {
    const bufferMs = tokenCache.expiryBuffer * 1000;
    if (now < tokenCache.expiryTime - bufferMs) {
      return {
        accessToken: tokenCache.accessToken,
        refreshToken: tokenCache.refreshToken
      };
    }
  }

  // Try to refresh if we have a refresh token
  if (tokenCache.refreshToken) {
    try {
      return refreshAccessToken();
    } catch (e) {
      console.warn(`Token refresh failed: ${e.message}, performing full OAuth flow`);
    }
  }

  // Perform full OAuth2 flow
  console.log(`Getting new token for user: ${userCredentials.username}`);
  const code = getAuthorizationCode();
  return exchangeCodeForToken(code);
}

/**
 * Check if token needs refresh
 */
export function tokenNeedsRefresh() {
  if (!tokenCache.accessToken || !tokenCache.expiryTime) {
    return true;
  }
  
  const now = Date.now();
  const bufferMs = tokenCache.expiryBuffer * 1000;
  return now >= tokenCache.expiryTime - bufferMs;
}

/**
 * Get current cached token (without refresh)
 */
export function getCachedToken() {
  return tokenCache.accessToken;
}

/**
 * Clear token cache
 */
export function clearTokenCache() {
  tokenCache.accessToken = null;
  tokenCache.refreshToken = null;
  tokenCache.expiryTime = null;
}

/**
 * Get authorization headers for API requests
 */
export function getAuthHeaders() {
  const token = getToken();
  return {
    'Authorization': `Bearer ${token.accessToken}`,
    'Accept': 'application/json',
    'Content-Type': 'application/json',
    'User-Agent': 'DrChrono-PerformanceTest/K6'
  };
}

export default {
  getToken,
  getAuthorizationCode,
  exchangeCodeForToken,
  refreshAccessToken,
  tokenNeedsRefresh,
  getCachedToken,
  clearTokenCache,
  getAuthHeaders
};

