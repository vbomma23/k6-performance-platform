#!/usr/bin/env python3
"""
Custom API Importer for Simple JSON Format

This script imports APIs from your all_apis.json format and organizes them
into the new structured framework.
"""

import json
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))
from src.utils.logger import LoggerFactory
from src.utils.test_data.generators import HTTPMethodGenerator
from src.utils.test_data.models import HTTPMethod

logger = LoggerFactory.get_logger(__name__)


def import_simple_api_format():
    """Import APIs from the simple all_apis.json format"""

    # Read your existing all_apis.json
    all_apis_file = Path("data/all_apis.json")
    data_dir = Path("data/api_test_data")

    with all_apis_file.open() as f:
        apis = json.load(f)

    logger.info("📥 Importing %d APIs from all_apis.json...", len(apis))

    # Group APIs by category
    category_groups = {}
    for api in apis:
        category = api.get("category", "general")

        if category not in category_groups:
            category_groups[category] = {
                "category": category,
                "description": f"APIs for {category.replace('_', ' ').title()} operations",
                "apis": [],
            }

        # Generate realistic test data for each API
        method = HTTPMethod(api["method"])
        generator = HTTPMethodGenerator(method, api["endpoint"])
        test_data = generator.generate()

        # Create comprehensive API data
        request_body_data = (
            test_data if method in [HTTPMethod.POST, HTTPMethod.PUT, HTTPMethod.PATCH] else {}
        )

        api_data = {
            "endpoint": api["endpoint"],
            "method": api["method"],
            "category": category,
            "priority": _determine_priority(category, api["method"]),
            "query_params": test_data if method == HTTPMethod.GET else {},
            "request_body": request_body_data,
            "headers": {"Content-Type": "application/json"} if method != HTTPMethod.GET else {},
            "variations": _generate_variations(api["endpoint"], method),
            "weight": _calculate_weight(category, api["method"]),
        }

        category_groups[category]["apis"].append(api_data)

    # Save category files
    for category, data in category_groups.items():
        _save_category_apis(category, data, data_dir)

    # Update category index
    _update_category_index(category_groups, data_dir)

    # Generate load profiles
    _generate_load_profiles(category_groups, data_dir)

    logger.info(
        "🎉 Successfully imported %d APIs into %d categories!", len(apis), len(category_groups)
    )
    return category_groups


def _determine_priority(category, method):  # noqa: ARG001
    """Determine API priority based on category and method"""
    core_categories = ["appointments", "patients", "doctors"]
    business_categories = ["billing", "prescriptions", "medical_records", "insurance"]

    if category in core_categories:
        return 1  # High priority
    if category in business_categories:
        return 2  # Medium priority
    return 3  # Low priority


def _calculate_weight(category, method):
    """Calculate API weight for load testing"""
    base_weight = 1

    # Core APIs get higher weight
    if category in ["appointments", "patients"]:
        base_weight = 5
    elif category in ["billing", "prescriptions"]:
        base_weight = 3

    # GET requests are more frequent
    if method == "GET":
        base_weight *= 2

    return base_weight


def _generate_variations(endpoint, method):
    """Generate test variations for different scenarios"""
    variations = []

    if method == HTTPMethod.GET:
        variations = [
            {
                "name": "minimal_params",
                "description": "Minimal query parameters",
                "query_params": {"limit": 10},
            },
            {
                "name": "full_params",
                "description": "Full set of query parameters",
                "query_params": {"limit": 100, "offset": 0, "sort": "created_at"},
            },
        ]
    elif method == HTTPMethod.POST and "patient" in endpoint:
        variations = [
            {
                "name": "minimal_patient",
                "description": "Minimal patient creation",
                "request_body": {
                    "first_name": "Test",
                    "last_name": "Patient",
                    "email": "test@example.com",
                },
            },
            {
                "name": "complete_patient",
                "description": "Complete patient with all fields",
                "request_body": {
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john.doe@example.com",
                    "phone": "555-123-4567",
                    "date_of_birth": "1990-01-01",
                    "gender": "Male",
                },
            },
        ]

    return variations


def _save_category_apis(category, data, data_dir):
    """Save APIs for a specific category in the appropriate subdirectory"""

    # Determine which subdirectory based on category
    subdirectory = _get_category_subdirectory(category)
    subdir_path = data_dir / subdirectory
    subdir_path.mkdir(exist_ok=True)

    category_file = subdir_path / f"{category}.json"
    with category_file.open("w") as f:
        json.dump(data, f, indent=2, default=str)

    logger.info("✅ Created %s/%s.json with %d APIs", subdirectory, category, len(data["apis"]))


def _get_category_subdirectory(category):
    """Determine which subdirectory a category belongs to"""
    core_categories = ["appointments", "patients", "doctors"]
    business_categories = ["billing", "prescriptions", "medical_records", "insurance"]
    support_categories = ["reports", "authentication"]

    if category in core_categories:
        return "core_apis"
    if category in business_categories:
        return "business_apis"
    if category in support_categories:
        return "support_apis"
    return "business_apis"  # default fallback


def _update_category_index(category_groups, data_dir):
    """Update the category index with all categories in config subdirectory"""

    # Read organization schema for priority mapping
    schema_file = data_dir / "config" / "organization_schema.json"
    if schema_file.exists():
        with schema_file.open() as f:
            schema = json.load(f)
    else:
        # Create default schema if it doesn't exist
        core_cats = ["appointments", "patients", "doctors"]
        business_cats = ["billing", "prescriptions", "medical_records", "insurance"]
        support_cats = ["reports", "authentication"]

        schema = {
            "structure": {
                "core_apis": {"priority": 1, "categories": core_cats},
                "business_apis": {"priority": 2, "categories": business_cats},
                "support_apis": {"priority": 3, "categories": support_cats},
            }
        }

    index_data = {}
    for category, data in category_groups.items():
        # Determine tier based on schema
        tier = "business_apis"  # default
        for tier_name, tier_info in schema["structure"].items():
            if category in tier_info["categories"]:
                tier = tier_name
                break

        index_data[category] = {
            "description": data["description"],
            "count": len(data["apis"]),
            "priority": schema["structure"][tier]["priority"],
            "tier": tier,
            "subdirectory": _get_category_subdirectory(category),
        }

    # Save in config subdirectory
    config_dir = data_dir / "config"
    config_dir.mkdir(exist_ok=True)
    index_file = config_dir / "category_index.json"
    with index_file.open("w") as f:
        json.dump(index_data, f, indent=2)

    logger.info("📊 Updated config/category_index.json with %d categories", len(index_data))


def _generate_load_profiles(category_groups, data_dir):
    """Generate optimized load test profiles in profiles subdirectory"""

    total_apis = sum(len(data["apis"]) for data in category_groups.values())

    profiles = {
        "healthcare_realistic": {
            "name": "Healthcare Realistic Usage",
            "description": "Simulates real-world healthcare system usage patterns",
            "total_apis": total_apis,
            "method_distribution": {"GET": 65, "POST": 20, "PUT": 10, "DELETE": 5},
            "category_weights": {
                "appointments": 25,
                "patients": 20,
                "doctors": 15,
                "billing": 15,
                "prescriptions": 10,
                "medical_records": 8,
                "insurance": 5,
                "reports": 2,
                "authentication": 0,  # Handled separately
            },
            "target_rps": 100,
            "concurrent_users": 25,
            "think_time_range": {"min": 1.0, "max": 5.0},
        },
        "peak_hours": {
            "name": "Peak Hours Load",
            "description": "High-volume testing for peak healthcare hours (8AM-6PM)",
            "total_apis": total_apis,
            "method_distribution": {"GET": 70, "POST": 18, "PUT": 8, "DELETE": 4},
            "category_weights": {
                "appointments": 35,  # Higher during peak
                "patients": 25,
                "doctors": 20,
                "billing": 10,
                "prescriptions": 10,
            },
            "target_rps": 500,
            "concurrent_users": 100,
            "think_time_range": {"min": 0.5, "max": 2.0},
        },
        "administrative_load": {
            "name": "Administrative Operations",
            "description": "Heavy administrative and reporting operations",
            "total_apis": total_apis,
            "method_distribution": {"GET": 80, "POST": 15, "PUT": 4, "DELETE": 1},
            "category_weights": {
                "reports": 40,
                "billing": 25,
                "insurance": 20,
                "medical_records": 15,
            },
            "target_rps": 50,
            "concurrent_users": 10,
            "think_time_range": {"min": 2.0, "max": 8.0},
        },
    }

    # Save in profiles subdirectory
    profiles_dir = data_dir / "profiles"
    profiles_dir.mkdir(exist_ok=True)
    profiles_file = profiles_dir / "load_profiles.json"
    with profiles_file.open("w") as f:
        json.dump(profiles, f, indent=2)

    logger.info(
        "📋 Generated profiles/load_profiles.json with %d optimized profiles", len(profiles)
    )


if __name__ == "__main__":
    import_simple_api_format()
