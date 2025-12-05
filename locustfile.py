"""
Locust Performance Test Entry Point

This script serves as the main entry point for running Locust performance tests.
It imports all user classes that define the behavior of simulated users with
realistic weight distribution and user personas.

To run the tests, use the `locust` command:
    locust -f locustfile.py --host <your-host>

This file ensures that Locust can discover and run all defined user behaviors.
"""

from src.users.provider import Provider

"""
Enhanced Locust performance test file with multiple user personas.
This file defines realistic user behavior patterns for comprehensive load testing.

User Distribution:
- Provider: Weight 4 (highest usage - doctors/practitioners)
- Staff: Weight 3 (frequent usage - nurses/clinical staff)
- Admin: Weight 2 (moderate usage - administrative tasks)
- Patient: Weight 1 (lowest frequency - patient portal access)
"""

# Explicit reference to ensure Locust discovers all user classes
__all__ = ["Provider"]
