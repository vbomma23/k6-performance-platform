# K6 Performance Tests for DrChrono EHR

This directory contains K6 performance test scripts that mirror the functionality of the existing Locust-based tests.

## 📁 Directory Structure

```
k6/
├── config.js              # Environment configuration (equivalent to environments.py)
├── script.js              # Main entry point (equivalent to locustfile.py)
├── README.md              # This file
├── lib/
│   ├── auth.js            # OAuth2 authentication (equivalent to oauth2.py)
│   └── utils.js           # Utilities & metrics (equivalent to base_task.py)
└── tasks/
    └── appointments.js    # Appointment tasks (equivalent to appointments.py)
```

## 🚀 Quick Start

### Prerequisites

1. Install K6: https://k6.io/docs/getting-started/installation/

   ```bash
   # macOS
   brew install k6
   
   # Linux
   sudo gpg -k
   sudo gpg --no-default-keyring --keyring /usr/share/keyrings/k6-archive-keyring.gpg --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
   echo "deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
   sudo apt-get update
   sudo apt-get install k6
   
   # Windows
   choco install k6
   ```

2. Set up environment variables (create `.env` file or export):

   ```bash
   export HOST=https://app.staging.drchrono.com
   export USERNAME=your_username
   export PASSWORD=your_password
   export CLIENT_ID=your_client_id
   export CLIENT_SECRET=your_client_secret
   ```

### Running Tests

**Basic Run:**
```bash
k6 run k6/script.js
```

**With Environment Variables:**
```bash
k6 run \
  -e HOST=https://app.staging.drchrono.com \
  -e USERNAME=user@example.com \
  -e PASSWORD=secret \
  -e CLIENT_ID=abc123 \
  -e CLIENT_SECRET=xyz789 \
  k6/script.js
```

**With Custom VUs and Duration:**
```bash
k6 run --vus 15 --duration 5m k6/script.js
```

**With Ramp-up Stages:**
```bash
k6 run \
  --stage 30s:10 \
  --stage 5m:10 \
  --stage 30s:0 \
  k6/script.js
```

## 📊 Test Configurations

### Smoke Test
Quick validation with minimal load:
```bash
k6 run --vus 1 --duration 1m k6/script.js
```

### Load Test
Standard load testing:
```bash
k6 run \
  --stage 2m:10 \
  --stage 5m:10 \
  --stage 2m:0 \
  k6/script.js
```

### Stress Test
Find breaking points:
```bash
k6 run \
  --stage 2m:10 \
  --stage 5m:25 \
  --stage 5m:50 \
  --stage 5m:75 \
  --stage 5m:100 \
  --stage 5m:0 \
  k6/script.js
```

### Spike Test
Test sudden traffic spikes:
```bash
k6 run \
  --stage 10s:5 \
  --stage 1m:5 \
  --stage 10s:50 \
  --stage 3m:50 \
  --stage 10s:5 \
  --stage 3m:5 \
  --stage 10s:0 \
  k6/script.js
```

## ⚙️ Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Environment type (staging/production/performance) | `staging` |
| `HOST` | API host URL | `https://app.staging.drchrono.com` |
| `AUTH_URL` | OAuth2 authorization URL | `https://app.staging.drchrono.com/o/authorize/` |
| `TOKEN_URL` | OAuth2 token URL | `https://app.staging.drchrono.com/o/token/` |
| `REDIRECT_URI` | OAuth2 redirect URI | `https://staging.drchrono.com/` |
| `USERNAME` | User username | - |
| `PASSWORD` | User password | - |
| `CLIENT_ID` | OAuth2 client ID | - |
| `CLIENT_SECRET` | OAuth2 client secret | - |
| `SLA_THRESHOLD_MS` | SLA threshold in milliseconds | `2000` |
| `DEFAULT_USERS` | Default number of VUs | `15` |
| `DEFAULT_RAMPUP` | Ramp-up time in seconds | `6` |
| `DEFAULT_RUNTIME` | Default test duration | `5m` |
| `API_TIMEOUT` | API request timeout (ms) | `30000` |
| `LOG_LEVEL` | Logging level (DEBUG/INFO/WARNING/ERROR) | `INFO` |

### Performance Thresholds

The following thresholds are configured by default:

| Metric | Threshold | Description |
|--------|-----------|-------------|
| `http_req_duration` | `p(95)<2000ms` | 95th percentile response time |
| `http_req_failed` | `rate<0.05` | Less than 5% error rate |
| `sla_violations` | `count<10` | Maximum SLA violations |

## 📈 Metrics & Monitoring

### Custom Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `appointments_response_time` | Trend | Response time for appointments list |
| `appointment_detail_response_time` | Trend | Response time for appointment details |
| `appointments_fetched` | Counter | Number of appointments fetched |
| `appointment_details_fetched` | Counter | Number of appointment details fetched |
| `sla_violations` | Counter | Number of SLA threshold violations |
| `sla_compliance` | Rate | SLA compliance rate |
| `error_count` | Counter | Total error count |
| `error_rate` | Rate | Error rate |
| `success_count` | Counter | Total successful requests |
| `success_rate` | Rate | Success rate |

### Output Formats

**JSON Output:**
```bash
k6 run --out json=results.json k6/script.js
```

**InfluxDB:**
```bash
k6 run --out influxdb=http://localhost:8086/k6 k6/script.js
```

**Cloud (K6 Cloud):**
```bash
k6 cloud k6/script.js
```

## 🔄 Comparison with Locust

| Locust Component | K6 Equivalent |
|------------------|---------------|
| `locustfile.py` | `k6/script.js` |
| `DRCUsers` class | `setup()` + VU initialization |
| `Provider` class | `providerScenario()` function |
| `AppointmentTasks` | `k6/tasks/appointments.js` |
| `@task(weight)` | Weighted random selection |
| `environments.py` | `k6/config.js` |
| `settings.py` | `k6/config.js` |
| `oauth2.py` | `k6/lib/auth.js` |
| `base_task.py` | `k6/lib/utils.js` |
| `performance_metrics.py` | K6 built-in + custom metrics |

### Task Weights

The Locust task weights are preserved:
- `getAppointments`: Weight 3 (60% probability)
- `getAppointmentById`: Weight 2 (40% probability)

## 🧪 Testing Specific Scenarios

**Test only appointments list:**
```bash
k6 run -e SCENARIO=appointments k6/script.js
```

**Test full workflow:**
```bash
k6 run -e SCENARIO=full_workflow k6/script.js
```

## 📝 Output Example

```
          /\      |‾‾| /‾‾/   /‾‾/   
     /\  /  \     |  |/  /   /  /    
    /  \/    \    |     (   /   ‾‾\  
   /          \   |  |\  \ |  (‾)  | 
  / __________ \  |__| \__\ \_____/ .io

  execution: local
     script: k6/script.js
     output: -

  scenarios: (100.00%) 1 scenario, 15 max VUs, 5m30s max duration (incl. graceful stop):
           * provider_workflow: Up to 15 VUs for 5m0s (gracefulRampDown: 30s)


running (5m00.0s), 00/15 VUs, 1500 complete and 0 interrupted iterations
provider_workflow ✓ [======================================] 15 VUs  5m0s

     ✓ appointments response is valid
     ✓ appointment detail has required fields

     checks.........................: 100.00% ✓ 3000      ✗ 0   
     data_received..................: 15 MB   50 kB/s
     data_sent......................: 1.5 MB  5.0 kB/s
     http_req_duration..............: avg=245ms min=120ms med=230ms max=890ms p(90)=380ms p(95)=450ms
     http_req_failed................: 0.00%   ✓ 0         ✗ 1500
     iterations.....................: 1500    5/s

=== PERFORMANCE TEST SUMMARY ===
Total Requests: 1500
Failed Requests: 0
Avg Response Time (ms): 245.32
P95 Response Time (ms): 450.21
P99 Response Time (ms): 620.45
SLA Threshold (ms): 2000
=== END SUMMARY ===
```

## 🔧 Troubleshooting

### Authentication Issues
1. Verify credentials are correct
2. Check if OAuth2 URLs are accessible
3. Enable DEBUG logging: `-e LOG_LEVEL=DEBUG`

### Timeout Errors
1. Increase timeout: `-e API_TIMEOUT=60000`
2. Check network connectivity
3. Verify host URL is correct

### Memory Issues with Large Tests
1. Use `--compatibility-mode=base` for reduced memory
2. Reduce VU count
3. Use cloud execution for large-scale tests

## 📚 Resources

- [K6 Documentation](https://k6.io/docs/)
- [K6 JavaScript API](https://k6.io/docs/javascript-api/)
- [K6 Metrics Reference](https://k6.io/docs/using-k6/metrics/)
- [K6 Thresholds](https://k6.io/docs/using-k6/thresholds/)

