"""
Enhanced Performance Metrics Collection

This module provides advanced metrics collection for performance testing,
including custom business metrics, SLA tracking, and comprehensive monitoring.
"""

from collections import defaultdict
import time
from typing import Any

from locust import events

from src.config.settings import settings
from src.utils.logger import LoggerFactory

logger = LoggerFactory.get_logger(__name__)


class PerformanceMetrics:
    """Collect and track custom performance metrics with SLA monitoring"""

    def __init__(self):
        self.business_metrics: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.sla_violations: list[dict[str, Any]] = []
        self.api_response_times: dict[str, list[float]] = defaultdict(list)
        self.error_counts: dict[str, int] = defaultdict(int)
        self.success_counts: dict[str, int] = defaultdict(int)
        self.sla_threshold = settings.get_sla_threshold()

    def track_business_metric(self, metric_name: str, value: float, context: dict[str, Any]):
        """Track business-specific metrics"""
        timestamp = time.time()
        self.business_metrics[metric_name].append(
            {"value": value, "timestamp": timestamp, "context": context}
        )
        logger.debug(f"Business metric tracked: {metric_name} = {value}")

    def track_api_response(self, endpoint: str, response_time: float, success: bool):
        """Track API response metrics"""
        self.api_response_times[endpoint].append(response_time)

        if success:
            self.success_counts[endpoint] += 1
        else:
            self.error_counts[endpoint] += 1

        # Check SLA violation
        self.check_sla(response_time, endpoint)

    def check_sla(self, response_time: float, endpoint: str, threshold: float | None = None):
        """Check if response time violates SLA"""
        sla_threshold = threshold or self.sla_threshold

        if response_time > sla_threshold:
            violation = {
                "endpoint": endpoint,
                "response_time": response_time,
                "threshold": sla_threshold,
                "timestamp": time.time(),
            }
            self.sla_violations.append(violation)

            logger.warning(
                f"SLA violation: {endpoint} took {response_time:.2f}ms "
                f"(threshold: {sla_threshold}ms)"
            )

    def get_metrics_summary(self) -> dict[str, Any]:
        """Get comprehensive metrics summary"""
        total_requests = sum(self.success_counts.values()) + sum(self.error_counts.values())
        total_errors = sum(self.error_counts.values())
        error_rate = (total_errors / total_requests * 100) if total_requests > 0 else 0

        # Calculate percentiles for response times
        all_response_times = []
        for times in self.api_response_times.values():
            all_response_times.extend(times)

        percentiles = {}
        if all_response_times:
            sorted_times = sorted(all_response_times)
            percentiles = {
                "p50": self._calculate_percentile(sorted_times, 50),
                "p95": self._calculate_percentile(sorted_times, 95),
                "p99": self._calculate_percentile(sorted_times, 99),
            }

        return {
            "total_requests": total_requests,
            "total_errors": total_errors,
            "error_rate_percent": round(error_rate, 2),
            "sla_violations": len(self.sla_violations),
            "sla_compliance_percent": round(
                (1 - len(self.sla_violations) / total_requests) * 100
                if total_requests > 0
                else 100,
                2,
            ),
            "response_time_percentiles": percentiles,
            "business_metrics_count": len(self.business_metrics),
        }

    def _calculate_percentile(self, sorted_values: list[float], percentile: float) -> float:
        """Calculate percentile value from sorted list"""
        if not sorted_values:
            return 0.0

        index = int((percentile / 100) * len(sorted_values))
        if index >= len(sorted_values):
            index = len(sorted_values) - 1
        return sorted_values[index]

    def get_endpoint_metrics(self, endpoint: str) -> dict[str, Any]:
        """Get metrics for a specific endpoint"""
        response_times = self.api_response_times.get(endpoint, [])
        success_count = self.success_counts.get(endpoint, 0)
        error_count = self.error_counts.get(endpoint, 0)
        total_requests = success_count + error_count

        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0

        endpoint_violations = [v for v in self.sla_violations if v["endpoint"] == endpoint]

        return {
            "endpoint": endpoint,
            "total_requests": total_requests,
            "success_count": success_count,
            "error_count": error_count,
            "error_rate_percent": round(error_rate, 2),
            "avg_response_time": round(avg_response_time, 2),
            "sla_violations": len(endpoint_violations),
            "min_response_time": min(response_times) if response_times else 0,
            "max_response_time": max(response_times) if response_times else 0,
        }

    def reset_metrics(self):
        """Reset all collected metrics"""
        self.business_metrics.clear()
        self.sla_violations.clear()
        self.api_response_times.clear()
        self.error_counts.clear()
        self.success_counts.clear()
        logger.info("Performance metrics reset")


# Global metrics collector instance
metrics_collector = PerformanceMetrics()


# Locust event handlers for automatic metrics collection
@events.request.add_listener
def on_request(
    request_type, name, response_time, response_length, response, context, exception, **kwargs
):
    """Automatically collect metrics from Locust requests"""
    success = exception is None
    endpoint = f"{request_type} {name}"

    metrics_collector.track_api_response(endpoint, response_time, success)

    if exception:
        logger.error(f"Request failed: {endpoint} - {exception}")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Initialize metrics collection when test starts"""
    logger.info("Performance metrics collection started")
    metrics_collector.reset_metrics()


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Generate final metrics report when test stops"""
    summary = metrics_collector.get_metrics_summary()

    logger.info("=== PERFORMANCE TEST SUMMARY ===")
    logger.info(f"Total Requests: {summary['total_requests']}")
    logger.info(f"Error Rate: {summary['error_rate_percent']}%")
    logger.info(f"SLA Violations: {summary['sla_violations']}")
    logger.info(f"SLA Compliance: {summary['sla_compliance_percent']}%")

    if summary["response_time_percentiles"]:
        percentiles = summary["response_time_percentiles"]
        logger.info(f"Response Time P50: {percentiles['p50']:.2f}ms")
        logger.info(f"Response Time P95: {percentiles['p95']:.2f}ms")
        logger.info(f"Response Time P99: {percentiles['p99']:.2f}ms")

    logger.info("=== END SUMMARY ===")


# Helper functions for task usage
def track_business_transaction(transaction_name: str, duration: float, success: bool, **context):
    """Helper function to track business transactions from tasks"""
    metrics_collector.track_business_metric(
        f"transaction_{transaction_name}", duration, {"success": success, **context}
    )


def get_current_metrics() -> dict[str, Any]:
    """Get current metrics summary"""
    return metrics_collector.get_metrics_summary()
