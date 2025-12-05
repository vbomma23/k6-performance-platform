"""
Utility Classes for Test Data Framework

This module contains utility classes following single responsibility principle
for validation, optimization, and other cross-cutting concerns.
"""

import json
from pathlib import Path
from typing import Any

from src.utils.logger import LoggerFactory

from .models import APITestData, HTTPMethod, LoadTestProfile

logger = LoggerFactory.get_logger(__name__)

# Constants for magic numbers
PERCENTAGE_TOTAL = 100
HIGH_API_COUNT_THRESHOLD = 500
MEDIUM_API_COUNT_THRESHOLD = 200


class DataValidator:
    """Validates test data configurations and integrity"""

    def __init__(self, data_directory: Path | None = None):
        self.data_directory = data_directory or Path("data/api_test_data")

    def validate_api_data(self, api_data: APITestData) -> dict[str, Any]:
        """Validate individual API test data"""
        issues = []

        # Required field validation
        if not api_data.endpoint:
            issues.append("Missing endpoint")
        if not api_data.method:
            issues.append("Missing HTTP method")

        # Endpoint format validation
        if api_data.endpoint and not api_data.endpoint.startswith("/"):
            issues.append("Endpoint should start with '/'")

        # Method validation
        if api_data.method and api_data.method not in HTTPMethod:
            issues.append(f"Invalid HTTP method: {api_data.method}")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "api": f"{api_data.method.value if api_data.method else 'UNKNOWN'} {api_data.endpoint}",
        }

    def validate_load_profile(self, profile: LoadTestProfile) -> dict[str, Any]:
        """Validate load test profile"""
        issues = []

        # Check method distribution adds up to 100
        if profile.method_distribution:
            total = sum(profile.method_distribution.values())
            if total != PERCENTAGE_TOTAL:
                issues.append(f"Method distribution adds up to {total}%, should be 100%")

        # Validate performance targets
        if profile.target_rps <= 0:
            issues.append("Target RPS must be positive")
        if profile.concurrent_users <= 0:
            issues.append("Concurrent users must be positive")

        return {"valid": len(issues) == 0, "issues": issues, "profile": profile.name}

    def validate_all_data(self) -> dict[str, Any]:
        """Validate all test data in the system"""
        total_apis = 0
        total_issues = []
        valid_apis = 0

        # Check category files in subdirectories
        for subdir in ["core_apis", "business_apis", "support_apis"]:
            subdir_path = self.data_directory / subdir
            if subdir_path.exists():
                category_files = list(subdir_path.glob("*.json"))

                for category_file in category_files:
                    try:
                        with category_file.open() as f:
                            category_data = json.load(f)

                        apis = category_data.get("apis", [])
                        for api_data in apis:
                            total_apis += 1

                            # Convert to APITestData for validation
                            try:
                                api = APITestData(**api_data)
                                validation = self.validate_api_data(api)

                                if validation["valid"]:
                                    valid_apis += 1
                                else:
                                    issues_list = [
                                        f"{category_file.stem}: {issue}"
                                        for issue in validation["issues"]
                                    ]
                                    total_issues.extend(issues_list)

                            except (json.JSONDecodeError, ValueError) as e:
                                total_issues.append(f"{category_file.stem}: Invalid API data - {e}")

                    except json.JSONDecodeError as e:
                        total_issues.append(
                            f"Failed to load {category_file.name}: JSON error - {e}"
                        )
                    except OSError as e:
                        total_issues.append(
                            f"Failed to load {category_file.name}: File error - {e}"
                        )

        return {
            "total_apis": total_apis,
            "valid_apis": valid_apis,
            "invalid_apis": total_apis - valid_apis,
            "total_issues": len(total_issues),
            "issues": total_issues[:10],  # Show first 10 issues
            "status": "valid" if len(total_issues) == 0 else "has_issues",
        }


class PerformanceOptimizer:
    """Optimizes test data framework for performance"""

    def __init__(self):
        self.optimization_config = {
            "cache_size": 5000,
            "batch_size": 50,
            "lazy_loading": True,
            "pregenerate_pools": True,
        }

    def optimize_for_scale(self, api_count: int) -> dict[str, Any]:
        """Generate optimization recommendations based on API count"""
        if api_count > HIGH_API_COUNT_THRESHOLD:
            recommendations = {
                "cache_size": 10000,
                "batch_size": 100,
                "memory_limit_mb": 512,
                "use_async_loading": True,
                "pool_sizes": {"timestamps": 2000, "uuids": 2000, "healthcare_ids": 5000},
            }
        elif api_count > MEDIUM_API_COUNT_THRESHOLD:
            recommendations = {
                "cache_size": 5000,
                "batch_size": 50,
                "memory_limit_mb": 256,
                "use_async_loading": False,
                "pool_sizes": {"timestamps": 1000, "uuids": 1000, "healthcare_ids": 2000},
            }
        else:
            recommendations = {
                "cache_size": 2000,
                "batch_size": 25,
                "memory_limit_mb": 128,
                "use_async_loading": False,
                "pool_sizes": {"timestamps": 500, "uuids": 500, "healthcare_ids": 1000},
            }

        recommendations["api_count"] = api_count
        recommendations["recommended_categories"] = max(5, api_count // 50)

        return recommendations

    def generate_performance_config(self, data_directory: Path, api_count: int = 314):
        """Generate performance configuration file"""
        config = self.optimize_for_scale(api_count)

        config_file = data_directory / "config" / "performance_config.json"
        config_file.parent.mkdir(exist_ok=True)
        with config_file.open("w") as f:
            json.dump(config, f, indent=2)

        logger.info("Generated performance config for %d APIs", api_count)
        return config


class DataMigrator:
    """Handles migration from old data structure to new organized structure"""

    def __init__(self, data_directory: Path | None = None):
        self.data_directory = data_directory or Path("data/api_test_data")
        self.backup_directory = self.data_directory / "backup"
        self.backup_directory.mkdir(exist_ok=True)

    def migrate_from_old_structure(self) -> dict[str, Any]:
        """Migrate from old flat structure to new organized structure"""
        migration_result = {
            "migrated_files": [],
            "created_categories": [],
            "total_apis": 0,
            "issues": [],
        }

        try:
            # Backup existing files
            self._backup_existing_files()

            # Migrate api_configurations.json
            old_config_file = self.data_directory / "api_configurations.json"
            if old_config_file.exists():
                migrated = self._migrate_api_configurations(old_config_file)
                migration_result.update(migrated)

            # Migrate api_catalog.json
            old_catalog_file = self.data_directory / "api_catalog.json"
            if old_catalog_file.exists():
                self._migrate_api_catalog(old_catalog_file)
                migration_result["migrated_files"].append("api_catalog.json")

            # Create category index
            self._create_category_index(migration_result["created_categories"])

        except OSError as e:
            migration_result["issues"].append(f"Migration file error: {e}")
            logger.exception("Migration failed with file error")
        except json.JSONDecodeError as e:
            migration_result["issues"].append(f"Migration JSON error: {e}")
            logger.exception("Migration failed with JSON error")

        return migration_result

    def _backup_existing_files(self):
        """Backup existing files before migration"""
        backup_files = ["api_configurations.json", "api_catalog.json", "load_test_scenarios.json"]

        for filename in backup_files:
            file_path = self.data_directory / filename
            if file_path.exists():
                backup_path = self.backup_directory / f"{filename}.backup"
                backup_path.write_text(file_path.read_text())
                logger.info("Backed up %s", filename)

    def _migrate_api_configurations(self, config_file: Path) -> dict[str, Any]:
        """Migrate old API configurations to new category structure"""
        try:
            with config_file.open() as f:
                old_configs = json.load(f)

            # Group by category
            category_groups = {}
            migrated_count = 0

            for config in old_configs:
                category = self._categorize_endpoint(config.get("endpoint", ""))

                if category not in category_groups:
                    category_groups[category] = {
                        "category": category,
                        "description": f"APIs for {category} operations",
                        "apis": [],
                    }

                # Convert to new format
                api_data = {
                    "endpoint": config.get("endpoint"),
                    "method": config.get("method", "GET"),
                    "category": category,
                    "priority": 2,  # Default medium priority
                    "query_params": config.get("query_params", {}),
                    "request_body": config.get("request_body", {}),
                    "headers": config.get("headers", {}),
                    "variations": config.get("variations", []),
                    "weight": config.get("weight", 1),
                }

                category_groups[category]["apis"].append(api_data)
                migrated_count += 1

            # Save category files
            created_categories = []
            for category, data in category_groups.items():
                category_file = self.data_directory / f"{category}.json"
                with category_file.open("w") as f:
                    json.dump(data, f, indent=2)
                created_categories.append(category)

        except (OSError, json.JSONDecodeError) as e:
            logger.exception("Failed to migrate API configurations")
            return {"issues": [f"Failed to migrate configurations: {e}"]}

        return {
            "migrated_files": ["api_configurations.json"],
            "created_categories": created_categories,
            "total_apis": migrated_count,
        }

    def _migrate_api_catalog(self, catalog_file: Path):
        """Migrate old API catalog"""
        # For now, just backup - the new system will regenerate as needed

    def _categorize_endpoint(self, endpoint: str) -> str:
        """Categorize endpoint (same logic as managers)"""
        path_lower = endpoint.lower()

        category_keywords = {
            "appointment": "appointments",
            "patient": "patients",
            "bill": "billing",
            "prescription": "prescriptions",
            "lab": "lab_results",
            "provider": "providers",
            "schedule": "schedules",
        }

        for keyword, category in category_keywords.items():
            if keyword in path_lower:
                return category

        return "general"

    def _create_category_index(self, categories: list[str]):
        """Create category index file"""
        index_data = {}

        for category in categories:
            index_data[category] = {"description": f"{category.title()} APIs", "priority": 2}

        index_file = self.data_directory / "config" / "category_index.json"
        index_file.parent.mkdir(exist_ok=True)
        with index_file.open("w") as f:
            json.dump(index_data, f, indent=2)


class FileManager:
    """Manages file operations and cleanup"""

    def __init__(self, data_directory: Path | None = None):
        self.data_directory = data_directory or Path("data/api_test_data")

    def cleanup_old_files(self) -> list[str]:
        """Remove old/unused files from the framework"""
        files_to_remove = [
            "api_configurations.json",  # Migrated to category files
            "api_catalog.json",  # Replaced by category index
            "load_test_scenarios.json",  # Replaced by load_profiles.json
        ]

        removed_files = []
        for filename in files_to_remove:
            file_path = self.data_directory / filename
            if file_path.exists():
                # Move to backup instead of deleting
                backup_path = self.data_directory / "backup" / f"{filename}.old"
                backup_path.parent.mkdir(exist_ok=True)
                file_path.rename(backup_path)
                removed_files.append(filename)

        return removed_files

    def get_file_stats(self) -> dict[str, Any]:
        """Get statistics about files in the data directory with subdirectory support"""
        category_files = []
        total_size = 0

        # Check all subdirectories for JSON files
        for subdir in ["core_apis", "business_apis", "support_apis"]:
            subdir_path = self.data_directory / subdir
            if subdir_path.exists():
                files = list(subdir_path.glob("*.json"))
                category_files.extend([f"{subdir}/{f.name}" for f in files])
                total_size += sum(f.stat().st_size for f in files)

        return {
            "total_files": len(category_files),
            "category_files": [f.split("/")[-1].replace(".json", "") for f in category_files],
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
        }
