/**
 * Configuration Module for K6 Performance Tests
 * 
 * Mirrors the Locust configuration from environments.py and settings.py
 * Provides centralized configuration management for different environments.
 */

// Environment Types
export const EnvironmentType = {
  STAGING: 'staging',
  PRODUCTION: 'production',
  PERFORMANCE: 'performance'
};

// Detect environment from K6 environment variables
const ENV_NAME = __ENV.ENVIRONMENT || 'staging';

/**
 * Base configuration shared across all environments
 */
const baseConfig = {
  auth: {
    authUrl: __ENV.AUTH_URL || 'https://app.staging.drchrono.com/o/authorize/',
    tokenUrl: __ENV.TOKEN_URL || 'https://app.staging.drchrono.com/o/token/',
    redirectUri: __ENV.REDIRECT_URI || 'https://staging.drchrono.com/',
    state: __ENV.STATE || null
  },
  api: {
    host: __ENV.HOST || 'https://app.staging.drchrono.com',
    timeout: parseInt(__ENV.API_TIMEOUT || '30000'), // milliseconds for K6
    retryCount: parseInt(__ENV.API_RETRY_COUNT || '3'),
    rateLimit: parseInt(__ENV.API_RATE_LIMIT || '100')
  },
  performance: {
    slaThresholdMs: parseInt(__ENV.SLA_THRESHOLD_MS || '2000'),
    defaultUsers: parseInt(__ENV.DEFAULT_USERS || '15'),
    defaultRampup: parseInt(__ENV.DEFAULT_RAMPUP || '6'),
    defaultRuntime: __ENV.DEFAULT_RUNTIME || '5m'
  },
  logging: {
    level: __ENV.LOG_LEVEL || 'INFO'
  }
};

/**
 * Environment-specific configuration overrides
 */
const environmentOverrides = {
  [EnvironmentType.PRODUCTION]: {
    api: {
      host: 'https://app.drchrono.com',
      timeout: 60000,
      retryCount: 5
    },
    auth: {
      authUrl: 'https://app.drchrono.com/o/authorize/',
      tokenUrl: 'https://app.drchrono.com/o/token/',
      redirectUri: 'https://drchrono.com/'
    },
    performance: {
      slaThresholdMs: 1000
    }
  },
  [EnvironmentType.STAGING]: {
    api: {
      timeout: 45000,
      retryCount: 3,
      rateLimit: 200
    },
    performance: {
      slaThresholdMs: 1500,
      defaultUsers: 25,
      defaultRampup: 8,
      defaultRuntime: '10m'
    }
  },
  [EnvironmentType.PERFORMANCE]: {
    api: {
      timeout: 60000,
      retryCount: 5,
      rateLimit: 500
    },
    performance: {
      slaThresholdMs: 1000,
      defaultUsers: 50,
      defaultRampup: 15,
      defaultRuntime: '15m'
    }
  }
};

/**
 * Merge configuration objects recursively
 */
function mergeConfigs(base, override) {
  const result = Object.assign({}, base);
  for (const key in override) {
    if (typeof result[key] === 'object' && typeof override[key] === 'object') {
      result[key] = mergeConfigs(result[key], override[key]);
    } else {
      result[key] = override[key];
    }
  }
  return result;
}

/**
 * Get current environment type
 */
function getCurrentEnvironment() {
  const envName = ENV_NAME.toLowerCase();
  if (Object.values(EnvironmentType).includes(envName)) {
    return envName;
  }
  return EnvironmentType.STAGING;
}

// Build final configuration
const currentEnv = getCurrentEnvironment();
const envOverride = environmentOverrides[currentEnv] || {};
export const config = mergeConfigs(baseConfig, envOverride);

/**
 * User credentials structure
 * Load from environment variables or JSON file
 */
export const userCredentials = {
  username: __ENV.USERNAME || '',
  password: __ENV.PASSWORD || '',
  clientId: __ENV.CLIENT_ID || '',
  clientSecret: __ENV.CLIENT_SECRET || ''
};

/**
 * K6 Test Options Configuration
 * Equivalent to Locust's user distribution and load patterns
 */
export function getTestOptions() {
  const vus = parseInt(__ENV.VUS || config.performance.defaultUsers);
  const duration = __ENV.DURATION || config.performance.defaultRuntime;
  const rampUpTime = `${__ENV.RAMPUP || config.performance.defaultRampup}s`;

  return {
    // Load scenarios
    scenarios: {
      // Provider scenario - equivalent to Locust's Provider user with weight 4
      provider_workflow: {
        executor: 'ramping-vus',
        startVUs: 0,
        stages: [
          { duration: rampUpTime, target: vus },           // Ramp up
          { duration: duration, target: vus },             // Sustained load
          { duration: '30s', target: 0 }                   // Ramp down
        ],
        gracefulRampDown: '30s',
        exec: 'providerScenario'
      }
    },
    
    // Thresholds - SLA enforcement
    thresholds: {
      // Overall HTTP request duration
      'http_req_duration': [`p(95)<${config.performance.slaThresholdMs}`],
      
      // Per-endpoint thresholds
      'http_req_duration{name:Get Appointments}': [`p(95)<${config.performance.slaThresholdMs}`],
      'http_req_duration{name:Get Appointment Details}': [`p(95)<${config.performance.slaThresholdMs}`],
      
      // Error rate thresholds
      'http_req_failed': ['rate<0.05'], // Less than 5% errors
      
      // Custom business metrics
      'appointments_fetched': ['count>0'],
      'sla_violations': ['count<10']
    },
    
    // Tags for result grouping
    tags: {
      environment: currentEnv,
      test_type: 'performance'
    }
  };
}

/**
 * Helper functions for configuration access
 */
export function getHost() {
  return config.api.host;
}

export function getSlaThreshold() {
  return config.performance.slaThresholdMs;
}

export function getTimeout() {
  return config.api.timeout;
}

export function isProduction() {
  return currentEnv === EnvironmentType.PRODUCTION;
}

export function isStaging() {
  return currentEnv === EnvironmentType.STAGING;
}

export default {
  config,
  userCredentials,
  getTestOptions,
  getHost,
  getSlaThreshold,
  getTimeout,
  isProduction,
  isStaging,
  EnvironmentType,
  currentEnvironment: currentEnv
};

