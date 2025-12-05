#!/usr/bin/env python3
"""
Simplified Test Data Management CLI

This script provides a clean, organized interface for managing test data
for 314+ APIs with reduced complexity and better performance.
"""

import argparse
import json
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / "src"))

from src.utils.logger import LoggerFactory
from src.utils.test_data import (
    bulk_api_manager,
    data_migrator,
    data_validator,
    file_manager,
    performance_optimizer,
    test_data_manager,
)

logger = LoggerFactory.get_logger(__name__)


def cmd_migrate(args):  # noqa: ARG001
    """Migrate from old structure to new organized structure"""
    logger.info("🔄 Migrating test data to new organized structure...")

    result = data_migrator.migrate_from_old_structure()

    if result.get("issues"):
        logger.error("❌ Migration completed with issues:")
        for issue in result["issues"]:
            logger.error("  - %s", issue)
    else:
        logger.info("✅ Migration completed successfully!")
        logger.info("  - Migrated %d APIs", result.get("total_apis", 0))
        created_count = len(result.get("created_categories", []))
        logger.info("  - Created %d categories", created_count)

    return result


def cmd_import_apis(args):
    """Import APIs from external sources"""
    import_file = Path(args.file)

    if not import_file.exists():
        logger.error("❌ File not found: %s", import_file)
        return False

    logger.info("📥 Importing APIs from %s...", import_file.name)

    try:
        imported_count = bulk_api_manager.import_from_openapi(import_file)

        # Generate optimized profiles
        profiles = bulk_api_manager.generate_load_profiles()
        logger.info("📊 Generated %d load test profiles", len(profiles))

    except Exception:
        logger.exception("❌ Import failed")
        return False

    if imported_count > 0:
        return True

    logger.error("❌ No APIs were imported")
    return False


def cmd_validate(args):  # noqa: ARG001
    """Validate all test data"""
    logger.info("🔍 Validating test data...")

    result = data_validator.validate_all_data()

    logger.info("\n📊 Validation Results:")
    logger.info("  Total APIs: %d", result["total_apis"])
    logger.info("  Valid APIs: %d", result["valid_apis"])
    logger.info("  Invalid APIs: %d", result["invalid_apis"])
    logger.info("  Status: %s", result["status"])

    if result["issues"]:
        logger.warning("\n⚠️  Issues found (%d):", result["total_issues"])
        for issue in result["issues"]:
            logger.warning("  - %s", issue)

    return result["status"] == "valid"


def cmd_optimize(args):  # noqa: ARG001
    """Optimize performance for current API count"""
    logger.info("⚡ Optimizing performance configuration...")

    # Get current API count
    validation = data_validator.validate_all_data()
    api_count = validation["total_apis"]

    config = performance_optimizer.generate_performance_config(
        Path("data/api_test_data"), api_count
    )

    logger.info("✅ Generated performance config for %d APIs:", api_count)
    logger.info("  - Cache size: %d", config["cache_size"])
    logger.info("  - Batch size: %d", config["batch_size"])
    logger.info("  - Memory limit: %dMB", config["memory_limit_mb"])

    return config


def cmd_stats(args):  # noqa: ARG001
    """Show statistics about the test data"""
    logger.info("📈 Test Data Statistics:")

    # Validation stats
    validation = data_validator.validate_all_data()

    # File stats
    file_stats = file_manager.get_file_stats()

    # Categories
    categories = test_data_manager.get_categories()

    logger.info("\n🔢 API Statistics:")
    logger.info("  Total APIs: %d", validation["total_apis"])
    logger.info("  Categories: %d", len(categories))
    logger.info("  Category files: %d", file_stats["total_files"])
    logger.info("  Total size: %s MB", file_stats["total_size_mb"])

    logger.info("\n📁 Categories:")
    for category in categories:
        apis = test_data_manager.get_apis_by_category(category)
        logger.info("  - %s: %d APIs", category, len(apis))

    return validation


def cmd_cleanup(args):
    """Clean up old and unused files"""
    logger.info("🧹 Cleaning up old files...")

    if not args.confirm:
        logger.warning("⚠️  Use --confirm to actually perform cleanup")
        return False

    removed_files = file_manager.cleanup_old_files()

    if removed_files:
        logger.info("✅ Moved %d old files to backup:", len(removed_files))
        for filename in removed_files:
            logger.info("  - %s", filename)
    else:
        logger.info("✅ No old files found to clean up")

    return True


def cmd_generate_example(args):  # noqa: ARG001
    """Generate example API configurations"""
    logger.info("📝 Generating example API configurations...")

    # Create example categories with realistic healthcare APIs
    examples = {
        "appointments": [
            {"endpoint": "/api/appointments", "method": "GET"},
            {"endpoint": "/api/appointments", "method": "POST"},
            {"endpoint": "/api/appointments/{id}", "method": "GET"},
            {"endpoint": "/api/appointments/{id}", "method": "PUT"},
            {"endpoint": "/api/appointments/{id}/cancel", "method": "POST"},
        ],
        "patients": [
            {"endpoint": "/api/patients", "method": "GET"},
            {"endpoint": "/api/patients", "method": "POST"},
            {"endpoint": "/api/patients/{id}", "method": "GET"},
            {"endpoint": "/api/patients/{id}", "method": "PUT"},
            {"endpoint": "/api/patients/search", "method": "GET"},
        ],
    }

    data_dir = Path("data/api_test_data")

    for category, apis in examples.items():
        category_data = {
            "category": category,
            "description": f"Example {category} APIs",
            "apis": [
                {
                    **api,
                    "category": category,
                    "priority": 1,
                    "query_params": {},
                    "request_body": {},
                    "headers": {},
                    "variations": [],
                    "weight": 1,
                }
                for api in apis
            ],
        }

        category_file = data_dir / f"{category}.json"
        with category_file.open("w") as f:
            json.dump(category_data, f, indent=2)

    # Update category index
    index_data = {
        category: {"description": f"Example {category} APIs", "priority": 1, "count": len(apis)}
        for category, apis in examples.items()
    }

    index_file = data_dir / "category_index.json"
    with index_file.open("w") as f:
        json.dump(index_data, f, indent=2)

    total_apis = sum(len(apis) for apis in examples.values())
    logger.info("✅ Generated %d example categories with %d APIs", len(examples), total_apis)
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Simplified Test Data Management for 314+ APIs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_data_cli.py migrate              # Migrate from old structure
  python test_data_cli.py import --file api.json  # Import from OpenAPI spec
  python test_data_cli.py validate             # Validate all data
  python test_data_cli.py optimize             # Optimize performance
  python test_data_cli.py stats                # Show statistics
  python test_data_cli.py cleanup --confirm    # Clean up old files
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Migrate command
    subparsers.add_parser("migrate", help="Migrate from old structure to new organized structure")

    # Import command
    import_parser = subparsers.add_parser("import", help="Import APIs from external sources")
    import_parser.add_argument("--file", required=True, help="OpenAPI/Swagger JSON file to import")

    # Validate command
    subparsers.add_parser("validate", help="Validate all test data configurations")

    # Optimize command
    subparsers.add_parser("optimize", help="Generate performance optimizations")

    # Stats command
    subparsers.add_parser("stats", help="Show test data statistics")

    # Cleanup command
    cleanup_parser = subparsers.add_parser("cleanup", help="Clean up old and unused files")
    cleanup_parser.add_argument("--confirm", action="store_true", help="Confirm cleanup action")

    # Generate examples command
    subparsers.add_parser("examples", help="Generate example API configurations")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Command routing
    commands = {
        "migrate": cmd_migrate,
        "import": cmd_import_apis,
        "validate": cmd_validate,
        "optimize": cmd_optimize,
        "stats": cmd_stats,
        "cleanup": cmd_cleanup,
        "examples": cmd_generate_example,
    }

    command_func = commands.get(args.command)
    if command_func:
        try:
            result = command_func(args)
            sys.exit(0 if result else 1)
        except Exception:
            logger.exception("Command %s failed", args.command)
            sys.exit(1)
    else:
        logger.error("❌ Unknown command: %s", args.command)
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
