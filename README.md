# DrChrono Performance Testing Framework

A comprehensive performance testing framework for the DrChrono EHR system, built with Locust to support large-scale load testing of 314+ API endpoints with realistic user behavior simulation.

## 🎯 Overview

This framework provides performance testing capabilities for healthcare applications, specifically designed for DrChrono's Electronic Health Record (EHR) system. It supports comprehensive testing of clinical, regulatory, practice and billing workflows with sophisticated user behavior modeling and detailed performance monitoring.

### Key Features

- **Realistic User Personas**: Providers, Staff etc.
- **Advanced Authentication**: OAuth2 token pooling with intelligent refresh mechanisms
- **Performance Monitoring**: Real-time SLA tracking with Grafana dashboards
- **Flexible Test Data Management**: Dynamic test data generation and environment-specific configurations
- **CLI Tools**: Comprehensive command-line utilities for framework management and validation


## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- UV package manager
- Docker (for monitoring stack)

### Installation

```bash
# Clone the repository
git clone https://github.com/drchrono/drchrono-performance-test.git
cd drchrono-performance-test

# Install dependencies
make install

# Verify setup
make test-setup
```

### Environment Configuration

1. **Set up environment variables** (create `.env` file):
```bash
ENVIRONMENT=staging  # staging, production, performance
PGHOST=localhost
PGPORT=5432
PGUSER=postgres
PGPASSWORD=password
PGDATABASE=postgres
SLA_THRESHOLD_MS=2000
```

2. **Configure user credentials** in `data/users.json`
3. **Set target host** in environment configuration

### Basic Usage

```bash
# Run performance test using locust web UI
make test-web

# Run headless test with custom parameters
make test-web-headless

# Generate detailed reports
make test-report USERS=1 RUNTIME=15m
```

## 📊 Monitoring & Reporting

### Grafana Dashboard
Access real-time performance metrics at `http://localhost:3000` after running:
```bash
docker-compose up
```

### Performance Metrics
- Response time percentiles (50th, 95th, 99th)
- Request rate and throughput
- Error rates by endpoint
- SLA violation tracking
- Business transaction monitoring

### Report Generation
Reports are automatically generated in `reports/drc_perf_<timestamp>/` containing:
- HTML performance reports
- CSV data exports
- SLA compliance analysis
- Error summaries

## 🛠️ Framework Management

### CLI Tools

#### Validate Framework
```bash
python cli/validate_framework.py
```
Validates:
- Configuration integrity
- User type definitions
- Authentication system
- Test data management
- File structure


## 📁 Project Structure

```
DRC-Perf-Test/
├── 📄 locustfile.py              # Main Locust entry point
├── 📄 Makefile                   # Build and test automation
├── 📄 docker-compose.yml         # Monitoring stack
├── 📄 pyproject.toml            # Project configuration
├── 📁 cli/                      # Command-line utilities
│   ├── import_apis.py
│   ├── test_data_cli.py
│   ├── validate_apis.py
│   └── validate_framework.py
├── 📁 data/                     # Test data and configurations
│   ├── all_apis.json
│   ├── users.json
│   └── api_test_data/
│       ├── core_apis/           # Critical business APIs
│       ├── business_apis/       # Standard operations
│       ├── support_apis/        # Administrative APIs
│       ├── config/              # Framework configuration
│       ├── profiles/            # Load test profiles
│       └── generated/           # Auto-generated data
├── 📁 src/                      # Source code
│   ├── config/                  # Environment & settings
│   ├── users/                   # User behavior definitions
│   ├── tasks/                   # Test scenarios
│   │   ├── clinical_and_regulatory/
│   │   ├── administrative/
│   │   ├── billing/
│   │   └── patient_portal/
│   └── utils/                   # Utilities & helpers
│       ├── auth/                # Authentication handling
│       ├── monitoring/          # Performance metrics
│       ├── test_data/           # Data management
│       └── helpers/             # Common utilities
└── 📁 logs/                     # Test execution logs
```

## 🔧 Configuration

### Environment Types
- **Staging**: Pre-production testing with staging data
- **Performance**: Dedicated performance testing environment
- **Production**: Production system testing (use with caution)

### User Configuration
Define test users in `data/users.json`:
```json
[
  {
    "username": "test_provider",
    "password": "secure_password",
    "client_id": "oauth_client_id",
    "client_secret": "oauth_secret"
  }
]
```

### SLA Thresholds
Configure performance thresholds:
- Default: 2000ms
- Staging: 1500ms
- Production: 500ms

## 🤝 Contributing

### Development Workflow
1. Validate framework before changes: `make lint`
2. Run validation suite: `python cli/validate_framework.py`
3. Test changes with smoke tests: `make test-smoke`
4. Format code: `make lint-fix`

### Adding New User Types
1. Create user class in `src/users/`
2. Define task sets in `src/tasks/`
3. Update `locustfile.py` imports
4. Validate with framework validation tools

### Adding New API Endpoints
1. Use `python cli/test_data_cli.py import` for bulk import
2. Or manually add to appropriate category in `data/api_test_data/`
3. Validate with `python cli/validate_apis.py`
