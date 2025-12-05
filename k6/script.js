/**
 * Simple Login Test for K6
 * 
 * Run with:
 *   k6 run k6/script.js -e HOST=https://app.staging.drchrono.com -e USERNAME=user -e PASSWORD=pass -e CLIENT_ID=xxx -e CLIENT_SECRET=xxx
 */

import { check } from 'k6';
import { getToken } from './lib/auth.js';
import { config } from './config.js';

// Simple options - 1 user, 1 iteration
export const options = {
  vus: 1,
  iterations: 1
};

// Main test - just login
export default function() {
  console.log('Starting login test...');
  console.log(`Host: ${config.host}`);
  
  try {
    const token = getToken();
    
    const loginSuccess = check(token, {
      'Login successful': (t) => t && t.accessToken !== null,
      'Access token received': (t) => t && t.accessToken && t.accessToken.length > 0
    });
    
    if (loginSuccess) {
      console.log('✓ Login successful!');
      console.log(`Access token: ${token.accessToken.substring(0, 10)}...`);
    } else {
      console.log('✗ Login failed');
    }
  } catch (e) {
    console.log(`✗ Login error: ${e.message}`);
  }
}
