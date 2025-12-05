/**
 * Utility Functions for K6 Performance Tests
 * 
 * Provides helper functions equivalent to Locust's base_task.py
 * and performance_metrics.py functionality.
 */

import http from 'k6/http';
import { check, group, sleep } from 'k6';
import { Counter, Rate, Trend, Gauge } from 'k6/metrics';
import { config, getSlaThreshold } from '../config.js';
import { getAuthHeaders, tokenNeedsRefresh, getToken } from './auth.js';

// ============================================================================
// Custom Metrics (equivalent to PerformanceMetrics class)
// ============================================================================

// Response time trends per endpoint
export const appointmentsResponseTime = new Trend('appointments_response_time', true);
export const appointmentDetailResponseTime = new Trend('appointment_detail_response_time', true);

// Business transaction metrics
export const appointmentsFetched = new Counter('appointments_fetched');
export const appointmentDetailsFetched = new Counter('appointment_details_fetched');

// SLA tracking
export const slaViolations = new Counter('sla_violations');
export const slaCompliance = new Rate('sla_compliance');

// Error tracking
export const errorCount = new Counter('error_count');
export const errorRate = new Rate('error_rate');

// Success tracking
export const successCount = new Counter('success_count');
export const successRate = new Rate('success_rate');

// ============================================================================
// HTTP Status Codes (equivalent to http_status_codes.py)
// ============================================================================

export const HTTPStatus = {
  OK: 200,
  CREATED: 201,
  NO_CONTENT: 204,
  BAD_REQUEST: 400,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  NOT_FOUND: 404,
  INTERNAL_SERVER_ERROR: 500,
  SERVICE_UNAVAILABLE: 503
};

// ============================================================================
// Logger Functions (equivalent to logger.py)
// ============================================================================

const LOG_LEVELS = {
  DEBUG: 0,
  INFO: 1,
  WARNING: 2,
  ERROR: 3
};

const currentLogLevel = LOG_LEVELS[config.logging.level] || LOG_LEVELS.INFO;

export const logger = {
  debug: (message) => {
    if (currentLogLevel <= LOG_LEVELS.DEBUG) {
      console.log(`[DEBUG] ${new Date().toISOString()} - ${message}`);
    }
  },
  info: (message) => {
    if (currentLogLevel <= LOG_LEVELS.INFO) {
      console.log(`[INFO] ${new Date().toISOString()} - ${message}`);
    }
  },
  warning: (message) => {
    if (currentLogLevel <= LOG_LEVELS.WARNING) {
      console.warn(`[WARNING] ${new Date().toISOString()} - ${message}`);
    }
  },
  error: (message) => {
    if (currentLogLevel <= LOG_LEVELS.ERROR) {
      console.error(`[ERROR] ${new Date().toISOString()} - ${message}`);
    }
  }
};

// ============================================================================
// Request Execution Functions (equivalent to BaseTaskSet)
// ============================================================================

const LOG_TEXT_LIMIT = 100;

/**
 * Refresh token if needed before making requests
 */
function ensureValidToken() {
  if (tokenNeedsRefresh()) {
    logger.info('Token needs refresh, getting new token...');
    getToken();
  }
}

/**
 * Execute GET request with standardized error handling
 * Equivalent to BaseTaskSet.execute_get_request
 */
export function executeGetRequest(options) {
  var endpoint = options.endpoint;
  var transactionName = options.transactionName;
  var responseHandler = options.responseHandler;
  var queryParams = options.queryParams || null;
  var headers = options.headers || null;
  var tags = options.tags || {};

  ensureValidToken();

  var startTime = Date.now();
  var url = config.api.host + endpoint;
  
  var requestTags = Object.assign({}, tags, {
    name: transactionName,
    endpoint: endpoint
  });
  
  var requestOptions = {
    headers: headers || getAuthHeaders(),
    tags: requestTags,
    timeout: config.api.timeout + 'ms'
  };

  var fullUrl = url;
  if (queryParams) {
    var paramParts = [];
    for (var key in queryParams) {
      paramParts.push(encodeURIComponent(key) + '=' + encodeURIComponent(queryParams[key]));
    }
    fullUrl = url + '?' + paramParts.join('&');
  }

  var response = http.get(fullUrl, requestOptions);
  var duration = Date.now() - startTime;

  // Call response handler
  const success = responseHandler(response, duration, options);

  // Track transaction metrics
  trackTransaction(transactionName, duration, success, 'GET', endpoint, response.status);

  return { response, duration, success };
}

/**
 * Execute POST request with standardized error handling
 * Equivalent to BaseTaskSet.execute_post_request
 */
export function executePostRequest(options) {
  const {
    endpoint,
    transactionName,
    responseHandler,
    requestBody = null,
    headers = null,
    tags = {}
  } = options;

  ensureValidToken();

  const startTime = Date.now();
  const url = config.api.host + endpoint;
  
  const requestTags = Object.assign({}, tags, {
    name: transactionName,
    endpoint: endpoint
  });
  
  const requestOptions = {
    headers: headers || getAuthHeaders(),
    tags: requestTags,
    timeout: config.api.timeout + 'ms'
  };

  const response = http.post(url, JSON.stringify(requestBody), requestOptions);
  const duration = Date.now() - startTime;

  // Call response handler
  const success = responseHandler(response, duration, options);

  // Track transaction metrics
  trackTransaction(transactionName, duration, success, 'POST', endpoint, response.status);

  return { response, duration, success };
}

/**
 * Execute PUT request with standardized error handling
 * Equivalent to BaseTaskSet.execute_put_request
 */
export function executePutRequest(options) {
  const {
    endpoint,
    transactionName,
    responseHandler,
    requestBody = null,
    headers = null,
    tags = {}
  } = options;

  ensureValidToken();

  const startTime = Date.now();
  const url = config.api.host + endpoint;
  
  const requestTags = Object.assign({}, tags, {
    name: transactionName,
    endpoint: endpoint
  });
  
  const requestOptions = {
    headers: headers || getAuthHeaders(),
    tags: requestTags,
    timeout: config.api.timeout + 'ms'
  };

  const response = http.put(url, JSON.stringify(requestBody), requestOptions);
  const duration = Date.now() - startTime;

  // Call response handler
  const success = responseHandler(response, duration, options);

  // Track transaction metrics
  trackTransaction(transactionName, duration, success, 'PUT', endpoint, response.status);

  return { response, duration, success };
}

/**
 * Execute DELETE request with standardized error handling
 * Equivalent to BaseTaskSet.execute_delete_request
 */
export function executeDeleteRequest(options) {
  const {
    endpoint,
    transactionName,
    responseHandler,
    headers = null,
    tags = {}
  } = options;

  ensureValidToken();

  const startTime = Date.now();
  const url = config.api.host + endpoint;
  
  const requestTags = Object.assign({}, tags, {
    name: transactionName,
    endpoint: endpoint
  });
  
  const requestOptions = {
    headers: headers || getAuthHeaders(),
    tags: requestTags,
    timeout: config.api.timeout + 'ms'
  };

  const response = http.del(url, null, requestOptions);
  const duration = Date.now() - startTime;

  // Call response handler
  const success = responseHandler(response, duration, options);

  // Track transaction metrics
  trackTransaction(transactionName, duration, success, 'DELETE', endpoint, response.status);

  return { response, duration, success };
}

// ============================================================================
// Response Handlers (equivalent to BaseTaskSet handlers)
// ============================================================================

/**
 * Handle validated response
 * Equivalent to BaseTaskSet.handle_validated_response
 */
export function handleValidatedResponse(response, duration, expectedStatus = HTTPStatus.OK) {
  if (response.status === expectedStatus) {
    successCount.add(1);
    successRate.add(true);
    return true;
  }
  
  errorCount.add(1);
  errorRate.add(true);
  logger.warning(`Expected ${expectedStatus}, got ${response.status}`);
  return false;
}

/**
 * Handle standard response with basic validation
 * Equivalent to BaseTaskSet.handle_standard_response
 */
export function handleStandardResponse(response, duration, successStatus = HTTPStatus.OK, operation = 'API call') {
  if (response.status === successStatus) {
    successCount.add(1);
    successRate.add(true);
    return true;
  }
  
  return handleErrorResponse(response, operation);
}

/**
 * Handle error responses with appropriate logging
 * Equivalent to BaseTaskSet._handle_error_response
 */
export function handleErrorResponse(response, operation) {
  let errorMsg = `${operation} failed: ${response.status}`;
  
  if (response.body) {
    const bodyPreview = response.body.substring(0, LOG_TEXT_LIMIT);
    errorMsg += ` - ${bodyPreview}`;
  }
  
  errorCount.add(1);
  errorRate.add(true);
  logger.warning(`Error in ${operation}: ${errorMsg}`);
  
  return false;
}

/**
 * Validate required fields in response data
 * Equivalent to BaseTaskSet.validate_required_fields
 */
export function validateRequiredFields(data, requiredFields) {
  const missingFields = requiredFields.filter(field => !(field in data));
  
  if (missingFields.length > 0) {
    return { valid: false, error: `Missing required fields: ${missingFields.join(', ')}` };
  }
  
  return { valid: true, error: '' };
}

/**
 * Generate generic success message
 */
export function genericSuccessMessage(entity, count, duration) {
  return `Successfully processed ${count} ${entity}(s) in ${duration.toFixed(2)}ms`;
}

// ============================================================================
// Metrics Tracking (equivalent to PerformanceMetrics)
// ============================================================================

/**
 * Track business transaction with comprehensive metrics
 * Equivalent to track_business_transaction
 */
export function trackTransaction(transactionName, duration, success, method, endpoint, statusCode = null, error = null) {
  const slaThreshold = getSlaThreshold();
  
  // Check SLA compliance
  if (duration > slaThreshold) {
    slaViolations.add(1);
    slaCompliance.add(false);
    logger.warning(`SLA violation: ${endpoint} took ${duration.toFixed(2)}ms (threshold: ${slaThreshold}ms)`);
  } else {
    slaCompliance.add(true);
  }
  
  // Track success/error
  if (success) {
    successCount.add(1);
    successRate.add(true);
    errorRate.add(false);
  } else {
    errorCount.add(1);
    errorRate.add(true);
    successRate.add(false);
    
    if (error) {
      logger.error(`Transaction ${transactionName} failed: ${error}`);
    }
  }
  
  logger.debug(`Transaction: ${transactionName} | Method: ${method} | Duration: ${duration.toFixed(2)}ms | Success: ${success}`);
}

/**
 * Check SLA threshold
 */
export function checkSLA(responseTime, endpoint) {
  const threshold = getSlaThreshold();
  
  if (responseTime > threshold) {
    slaViolations.add(1);
    slaCompliance.add(false);
    logger.warning(`SLA violation: ${endpoint} took ${responseTime.toFixed(2)}ms (threshold: ${threshold}ms)`);
    return false;
  }
  
  slaCompliance.add(true);
  return true;
}

// ============================================================================
// Test Data Utilities
// ============================================================================

// Test IDs storage (equivalent to test_data_manager)
const testIds = {
  appointment: [1, 2, 3, 4, 5], // Default test appointment IDs
  patient: [1, 2, 3, 4, 5],
  doctor: [1, 2, 3]
};

/**
 * Get random test ID for entity type
 * Equivalent to test_data_manager.get_test_id
 */
export function getTestId(entityType) {
  const ids = testIds[entityType] || [1];
  return ids[Math.floor(Math.random() * ids.length)];
}

/**
 * Set test IDs for entity type
 */
export function setTestIds(entityType, ids) {
  testIds[entityType] = ids;
}

/**
 * Add test ID to entity type
 */
export function addTestId(entityType, id) {
  if (!testIds[entityType]) {
    testIds[entityType] = [];
  }
  if (!testIds[entityType].includes(id)) {
    testIds[entityType].push(id);
  }
}

// ============================================================================
// Helper Functions
// ============================================================================

/**
 * Random sleep between tasks (think time)
 */
export function randomSleep(minSeconds = 1, maxSeconds = 3) {
  const sleepTime = minSeconds + Math.random() * (maxSeconds - minSeconds);
  sleep(sleepTime);
}

/**
 * Weighted random selection
 */
export function weightedRandom(options) {
  const totalWeight = options.reduce((sum, opt) => sum + opt.weight, 0);
  let random = Math.random() * totalWeight;
  
  for (const option of options) {
    random -= option.weight;
    if (random <= 0) {
      return option.value;
    }
  }
  
  return options[options.length - 1].value;
}

export default {
  // HTTP utilities
  executeGetRequest,
  executePostRequest,
  executePutRequest,
  executeDeleteRequest,
  
  // Response handlers
  handleValidatedResponse,
  handleStandardResponse,
  handleErrorResponse,
  validateRequiredFields,
  
  // Metrics
  trackTransaction,
  checkSLA,
  appointmentsResponseTime,
  appointmentDetailResponseTime,
  appointmentsFetched,
  appointmentDetailsFetched,
  slaViolations,
  slaCompliance,
  errorCount,
  errorRate,
  successCount,
  successRate,
  
  // Test data
  getTestId,
  setTestIds,
  addTestId,
  
  // Helpers
  randomSleep,
  weightedRandom,
  logger,
  HTTPStatus,
  genericSuccessMessage
};

