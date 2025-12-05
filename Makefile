.PHONY: help install install-dev lint lint-fix test-setup test-web test-headless test-smoke test-load test-stress test-spike test-custom test-report clean

# Default test parameters - can be overridden
USERS ?= 15
RAMPUP ?= 6
RUNTIME ?= 5m
SCENARIO ?= all
HOST ?= https://app.staging.drchrono.com
SLA_THRESHOLD_MS ?= 2000

# Database environment variables
export PGHOST ?= localhost
export PGPORT ?= 5432
export PGUSER ?= postgres
export PGPASSWORD ?= password
export PGDATABASE ?= postgres

# Performance testing environment variables
export SLA_THRESHOLD_MS

# Generate timestamp for reports
TIMESTAMP := $(shell date +"%Y_%m_%d_%H_%M_%S")
REPORT_DIR := reports/drc_perf_$(TIMESTAMP)

help:  ## Show this help message
	@echo "Performance Testing Framework - DrChrono"
	@echo ""
	@echo "Basic Commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Custom Test Examples:"
	@echo "  make test-custom USERS=50 RAMPUP=10 RUNTIME=10m"
	@echo "  make test-report HOST=https://prod.example.com USERS=100"
	@echo "  make test-custom SCENARIO=appointments USERS=25"
	@echo "  make test-custom SLA_THRESHOLD_MS=1500 USERS=30"
	@echo "  make test-report SLA_THRESHOLD_MS=500 USERS=100 RUNTIME=15m"

install:  ## Install dependencies
	uv sync

lint:  ## Run ruff linter (check only)
	uv run ruff check .

lint-fix:  ## Run ruff linter and fix issues
	uv run ruff check --fix .
	uv run ruff format .

test-setup:  ## Run a quick test to check Locust setup
	uv run locust --help

test-web:  ## Run Locust with web UI (default: http://localhost:8089)
	uv run locust -f locustfile.py --host=$(HOST)

test-web-headless:  ## Run Locust in headless mode with web UI
	uv run locust --timescale -f locustfile.py --users 1 --spawn-rate 1 --run-time 1m --headless --host=$(HOST)

# Predefined test scenarios
test-smoke:  ## Run smoke test (5 users, 1/sec spawn rate, 2 minutes)
	@echo "Running smoke test..."
	uv run locust --timescale -f locustfile.py --users 5 --spawn-rate 1 --run-time 2m --headless --host=$(HOST)

test-load:  ## Run load test (50 users, 5/sec spawn rate, 10 minutes)
	@echo "Running load test..."
	uv run locust --timescale -f locustfile.py --users 50 --spawn-rate 5 --run-time 10m --headless --host=$(HOST)

test-stress:  ## Run stress test (200 users, 10/sec spawn rate, 15 minutes)
	@echo "Running stress test..."
	uv run locust --timescale -f locustfile.py --users 200 --spawn-rate 10 --run-time 15m --headless --host=$(HOST)

test-spike:  ## Run spike test (500 users, 50/sec spawn rate, 5 minutes)
	@echo "Running spike test..."
	uv run locust --timescale -f locustfile.py --users 500 --spawn-rate 50 --run-time 5m --headless --host=$(HOST)

# Custom parameterized test
test-custom:  ## Run custom test with parameters (USERS, RAMPUP, RUNTIME, SCENARIO, HOST)
	@echo "Running custom test with $(USERS) users, $(RAMPUP)/sec rampup, $(RUNTIME) duration"
	@echo "Host: $(HOST), Scenario: $(SCENARIO)"
	export LOCUST_SCENARIO="$(SCENARIO)" && \
	uv run locust -f locustfile.py --users $(USERS) --spawn-rate $(RAMPUP) --run-time $(RUNTIME) --headless --host=$(HOST)

# Test with comprehensive reporting
test-report:  ## Run test with HTML and CSV reports (supports all parameters)
	@echo "Running performance test with reporting..."
	@echo "Parameters: Users=$(USERS), Rampup=$(RAMPUP), Runtime=$(RUNTIME), Scenario=$(SCENARIO)"
	@mkdir -p $(REPORT_DIR)
	@export LOCUST_SCENARIO="$(SCENARIO)" && \
	uv run locust --timescale -f locustfile.py --headless \
		--users $(USERS) --spawn-rate $(RAMPUP) --run-time $(RUNTIME) \
		--host=$(HOST) \
		--csv="$(REPORT_DIR)/drc_perf_report" \
		--html="$(REPORT_DIR)/drc_perf_report.html"
	@echo "Performance test completed. Reports saved in $(REPORT_DIR)"
	@echo "HTML Report: $(REPORT_DIR)/drc_perf_report.html"
	@echo "CSV Reports: $(REPORT_DIR)/drc_perf_report_*.csv"

test-headless:  ## Run Locust in headless mode (example: 10 users, 2/sec spawn rate, 30s duration)
	uv run locust --timescale --users 10 --spawn-rate 2 --run-time 30s --headless --host=$(HOST)

# Utility targets
reports-clean:  ## Clean old report directories
	@echo "Cleaning old reports..."
	@find reports -name "drc_perf_*" -type d -mtime +7 -exec rm -rf {} + 2>/dev/null || true
	@echo "Reports older than 7 days have been removed"

reports-list:  ## List all available reports
	@echo "Available performance test reports:"
	@find reports -name "drc_perf_*" -type d | sort

clean:  ## Clean up cache files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	rm -rf .ruff_cache
	uv cache clean
