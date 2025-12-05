#!/usr/bin/env python3
"""
API Validation CLI Tool

Command-line utility to validate the framework's API endpoint coverage
and functionality across all supported HTTP methods for the DrChrono EHR system.

This script validates the framework's capability to handle multiple API methods
(GET, POST, PUT, PATCH, DELETE) across all endpoints for staging/performance environments.

Usage:
    python cli/validate_apis.py [--environment=staging] [--verbose]

Examples:
    python cli/validate_apis.py
    python cli/validate_apis.py --environment=production
"""

from pathlib import Path
import sys

# Add src to path for imports (updated for cli/ location)
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.config.settings import settings
from src.utils.logger import LoggerFactory
from src.utils.test_data import test_data_manager

logger = LoggerFactory.get_logger(__name__)


def validate_314_api_framework():
    """Comprehensive validation for 314 API methods support"""
    print("🚀 Validating 314 API Methods Framework...")
    print("=" * 70)

    issues = []

    # 1. Environment Configuration Validation
    print("🌍 Environment Configuration:")
    env_type = settings.environment.env_type.value
    print(f"  📍 Current Environment: {env_type}")

    if env_type in ["staging", "performance"]:
        print(f"  ✅ Running in target environment: {env_type}")
        sla_threshold = settings.get_sla_threshold()
        print(f"  🎯 SLA Threshold: {sla_threshold}ms")
        default_users = settings.get_default_users()
        print(f"  👥 Default Users: {default_users}")
    else:
        warning_msg = f"Environment is {env_type}, expected staging or performance"
        print(f"  ⚠️  {warning_msg}")
        issues.append(warning_msg)

    # 2. API Methods Coverage Validation
    print("\n📊 API Methods Coverage:")
    coverage_report = test_data_manager.validate_314_api_coverage()

    total_methods = coverage_report["total_api_methods"]
    target_methods = coverage_report["target_methods"]
    coverage_percent = coverage_report["coverage_percent"]
    method_breakdown = coverage_report["method_breakdown"]

    print(f"  🔢 Current API Methods: {total_methods}")
    print(f"  🎯 Target API Methods: {target_methods}")
    print(f"  📈 Coverage: {coverage_percent}%")
    print("  📋 Method Breakdown:")

    for method, count in method_breakdown.items():
        print(f"    - {method}: {count} endpoints")

    if total_methods < target_methods:
        gap_msg = f"Need {target_methods - total_methods} more API methods to reach 314"
        print(f"  ⚠️  {gap_msg}")
        issues.append(gap_msg)
    else:
        print("  ✅ API methods coverage meets target")

    # 3. Test Data Management Validation
    print("\n🗃️ Test Data Management:")

    # Test all HTTP methods for sample endpoints
    test_endpoints = [
        ("/api/appointments", ["GET", "POST", "PUT", "PATCH", "DELETE"]),
        ("/api/patients", ["GET", "POST", "PUT", "PATCH"]),
        ("/api/billing", ["GET", "POST", "PUT"]),
        ("/api/prescriptions", ["GET", "POST", "PUT"]),
    ]

    methods_tested = 0
    methods_working = 0

    for endpoint, methods in test_endpoints:
        for method in methods:
            methods_tested += 1
            try:
                # Test query params
                query_params = test_data_manager.get_query_params(endpoint, method)
                headers = test_data_manager.get_headers(endpoint, method)
                request_body = test_data_manager.get_request_body(endpoint, method)

                # Validate environment-specific data
                if env_type in ["staging", "performance"]:
                    if (
                        (method == "GET" and "environment" in str(query_params))
                        or (method in ["POST", "PUT", "PATCH"] and request_body)
                        or method == "DELETE"
                    ):
                        methods_working += 1
                # For other environments, just check if data is returned
                elif (
                    (method == "GET" and isinstance(query_params, dict))
                    or (method in ["POST", "PUT", "PATCH"] and isinstance(request_body, dict))
                    or (method == "DELETE")
                ):
                    methods_working += 1

            except Exception as e:
                error_msg = f"Error testing {method} {endpoint}: {e}"
                print(f"  ❌ {error_msg}")
                issues.append(error_msg)

    success_rate = (methods_working / methods_tested * 100) if methods_tested > 0 else 0
    print(f"  📊 Test Data Success Rate: {success_rate:.1f}% ({methods_working}/{methods_tested})")

    if success_rate >= 90:
        print("  ✅ Test data management working correctly")
    else:
        error_msg = f"Low test data success rate: {success_rate:.1f}%"
        print(f"  ❌ {error_msg}")
        issues.append(error_msg)

    # 4. Valid Test IDs Validation
    print("\n🆔 Test IDs Validation:")

    resource_types = ["appointment", "patient", "doctor", "billing", "prescription"]
    valid_ids_count = 0

    for resource_type in resource_types:
        try:
            test_id = test_data_manager.get_test_id(resource_type)

            # Validate ID ranges based on environment
            if env_type in ["staging", "performance"]:
                if isinstance(test_id, int) and test_id >= 10000:
                    valid_ids_count += 1
                    print(f"  ✅ {resource_type}: {test_id} (staging range)")
                else:
                    error_msg = f"Invalid {resource_type} ID for staging: {test_id}"
                    print(f"  ❌ {error_msg}")
                    issues.append(error_msg)
            elif isinstance(test_id, int) and 1 <= test_id <= 100:
                valid_ids_count += 1
                print(f"  ✅ {resource_type}: {test_id} (dev range)")
            else:
                error_msg = f"Invalid {resource_type} ID for dev: {test_id}"
                print(f"  ❌ {error_msg}")
                issues.append(error_msg)

        except Exception as e:
            error_msg = f"Error getting {resource_type} ID: {e}"
            print(f"  ❌ {error_msg}")
            issues.append(error_msg)

    id_success_rate = valid_ids_count / len(resource_types) * 100
    print(f"  📊 Valid IDs Rate: {id_success_rate:.1f}%")

    # 5. User Types Validation for 314 APIs
    print("\n👥 User Types for 314 APIs:")
    try:
        from src.tasks.business.billing_prescriptions import Billing, Prescriptions
        from src.tasks.clinical_and_regulatory.appointments import Appointments
        from src.tasks.clinical_and_regulatory.patients import Patients
        from src.users.admin import Admin
        from src.users.patient import Patient
        from src.users.provider import Provider
        from src.users.staff import Staff

        user_types = [Provider, Staff, Admin, Patient]
        task_sets = [Appointments, Patients, Billing, Prescriptions]

        print(f"  ✅ {len(user_types)} user types available")
        print(f"  ✅ {len(task_sets)} task sets for API coverage")

        # Check task distribution
        weights = {cls.__name__: getattr(cls, "weight", 1) for cls in user_types}
        print(f"  📊 User weights: {weights}")

    except ImportError as e:
        error_msg = f"Error importing user types or task sets: {e}"
        print(f"  ❌ {error_msg}")
        issues.append(error_msg)

    # 6. Performance Monitoring for 314 APIs
    print("\n📈 Performance Monitoring:")
    try:
        from src.utils.performance_metrics import get_current_metrics

        # Test metrics functionality
        test_summary = get_current_metrics()
        print("  ✅ Performance metrics system operational")
        print(f"  🎯 SLA threshold configured: {settings.get_sla_threshold()}ms")
        print("  📊 Metrics tracking ready for 314 API methods")

    except Exception as e:
        error_msg = f"Performance monitoring error: {e}"
        print(f"  ❌ {error_msg}")
        issues.append(error_msg)

    # Final Summary
    print("\n" + "=" * 70)
    print("📋 314 API METHODS VALIDATION SUMMARY:")

    if not issues:
        print("🎉 All validations passed! Framework ready for 314 API methods testing.")
        print("\n🚀 Current Status:")
        print(f"  • Environment: {env_type}")
        print(f"  • API Methods: {total_methods}/{target_methods} ({coverage_percent}%)")
        print(f"  • Test Data Success: {success_rate:.1f}%")
        print(f"  • Valid IDs: {id_success_rate:.1f}%")

        print("\n📝 Next Steps for 314 APIs:")
        if total_methods < target_methods:
            print(f"  1. Add {target_methods - total_methods} more API method configurations")
        print("  2. Run load tests with multiple user types")
        print("  3. Monitor SLA compliance across all HTTP methods")
        print("  4. Scale testing based on staging/performance results")

        return True
    print(f"⚠️  Found {len(issues)} issues for 314 API methods support:")
    for i, issue in enumerate(issues, 1):
        print(f"  {i}. {issue}")

    print("\n🔧 Recommendations:")
    print("  • Set ENVIRONMENT=staging or ENVIRONMENT=performance")
    print("  • Add more API method configurations to reach 314 target")
    print("  • Ensure test data is properly configured for staging IDs")

    return False


if __name__ == "__main__":
    success = validate_314_api_framework()
    sys.exit(0 if success else 1)
