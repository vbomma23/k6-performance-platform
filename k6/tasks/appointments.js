/**
 * Appointment Management Tasks for K6
 * 
 * Handles appointment CRUD operations with comprehensive error handling
 * Equivalent to Locust's appointments.py
 */

import { check, group } from 'k6';
import {
  executeGetRequest,
  handleErrorResponse,
  validateRequiredFields,
  logger,
  HTTPStatus,
  appointmentsResponseTime,
  appointmentDetailResponseTime,
  appointmentsFetched,
  appointmentDetailsFetched,
  getTestId,
  addTestId,
  randomSleep
} from '../lib/utils.js';

// ============================================================================
// Response Handlers
// ============================================================================

/**
 * Handle appointments list response
 * Equivalent to AppointmentTasks.handle_appointments_response
 */
function handleAppointmentsResponse(response, duration, options) {
  if (response.status === HTTPStatus.OK) {
    try {
      const data = response.json();
      const appointments = data.results || [];

      const isValid = check(response, {
        'appointments response is valid': () => Array.isArray(appointments),
        'appointments response has data': () => true // Even empty array is valid
      });

      if (isValid) {
        // Track metrics
        appointmentsResponseTime.add(duration);
        appointmentsFetched.add(appointments.length);

        // Store appointment IDs for later use
        appointments.forEach(apt => {
          if (apt.id) {
            addTestId('appointment', apt.id);
          }
        });

        let msg = `Fetched ${appointments.length} appointments on this page in ${duration.toFixed(2)}ms.`;
        if (data.next) {
          msg += ' More pages available (pagination in effect).';
        }
        logger.info(msg);

        return true;
      }

      logger.warning('Invalid appointments data format');
      return false;

    } catch (e) {
      logger.error(`Invalid JSON response: ${e.message}`);
      return false;
    }
  } else {
    return handleErrorResponse(response, options.operation || 'get_appointments');
  }
}

/**
 * Handle single appointment detail response
 * Equivalent to AppointmentTasks.handle_appointment_detail_response
 */
function handleAppointmentDetailResponse(response, duration, options) {
  if (response.status === HTTPStatus.OK) {
    try {
      const appointment = response.json();
      
      // Required fields for appointment detail
      const requiredFields = [
        'id',
        'patient',
        'doctor',
        'scheduled_time',
        'exam_room',
        'office'
      ];

      const { valid, error } = validateRequiredFields(appointment, requiredFields);
      
      const isValid = check(response, {
        'appointment detail has required fields': () => valid,
        'appointment detail has valid id': () => appointment.id !== undefined
      });

      if (isValid && valid) {
        // Track metrics
        appointmentDetailResponseTime.add(duration);
        appointmentDetailsFetched.add(1);

        logger.info(`Retrieved appointment ${appointment.id} in ${duration.toFixed(2)}ms`);
        return true;
      }

      logger.warning(`Appointment validation failed: ${error}`);
      return false;

    } catch (e) {
      logger.error(`Invalid JSON response: ${e.message}`);
      return false;
    }
  } else {
    return handleErrorResponse(response, options.operation || 'get_appointment_detail');
  }
}

// ============================================================================
// Task Functions
// ============================================================================

/**
 * Retrieve appointments list with pagination
 * Weight: 3 (equivalent to @task(3) in Locust)
 */
export function getAppointments() {
  const endpoint = '/api/appointments';

  return group('Get Appointments', () => {
    const result = executeGetRequest({
      endpoint: endpoint,
      transactionName: 'Get Appointments',
      responseHandler: handleAppointmentsResponse,
      operation: 'get_appointments'
    });

    return result.success;
  });
}

/**
 * Retrieve specific appointment details
 * Weight: 2 (equivalent to @task(2) in Locust)
 */
export function getAppointmentById() {
  const appointmentId = getTestId('appointment');
  const endpoint = `/api/appointments/${appointmentId}`;

  return group('Get Appointment Details', () => {
    const result = executeGetRequest({
      endpoint: endpoint,
      transactionName: 'Get Appointment Details',
      responseHandler: handleAppointmentDetailResponse,
      operation: 'get_appointment_detail',
      tags: {
        name: '/api/appointments/{id}' // Grouping for K6 metrics
      }
    });

    return result.success;
  });
}

// ============================================================================
// Weighted Task Selection
// ============================================================================

/**
 * Task configuration with weights
 * Equivalent to Locust's @task(weight) decorator
 */
const TASKS = [
  { task: getAppointments, weight: 3, name: 'getAppointments' },
  { task: getAppointmentById, weight: 2, name: 'getAppointmentById' }
];

/**
 * Execute weighted random task
 * Simulates Locust's weighted task distribution
 */
export function executeWeightedTask() {
  const totalWeight = TASKS.reduce((sum, t) => sum + t.weight, 0);
  let random = Math.random() * totalWeight;

  for (const taskConfig of TASKS) {
    random -= taskConfig.weight;
    if (random <= 0) {
      logger.debug(`Executing task: ${taskConfig.name}`);
      return taskConfig.task();
    }
  }

  // Fallback to first task
  return TASKS[0].task();
}

/**
 * Execute all appointment tasks in sequence
 */
export function executeAllTasks() {
  const results = {
    getAppointments: false,
    getAppointmentById: false
  };

  results.getAppointments = getAppointments();
  randomSleep(1, 2);
  
  results.getAppointmentById = getAppointmentById();
  
  return results;
}

// ============================================================================
// Provider Scenario (equivalent to Provider user class)
// ============================================================================

/**
 * Provider user scenario
 * Executes appointment tasks with weighted distribution
 * Equivalent to Locust's Provider class with AppointmentTasks
 */
export function providerScenario() {
  // Execute weighted task
  executeWeightedTask();
  
  // Think time between requests (simulate user behavior)
  randomSleep(1, 3);
}

export default {
  getAppointments,
  getAppointmentById,
  executeWeightedTask,
  executeAllTasks,
  providerScenario,
  TASKS
};

