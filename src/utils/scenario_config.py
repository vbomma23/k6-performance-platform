"""
Test Scenario Configuration

This module provides configuration-driven test scenarios for different
performance testing requirements (load, stress, spike, endurance).
"""

from dataclasses import dataclass
from enum import Enum
import os
from typing import ClassVar


class TestType(Enum):
    LOAD = "load"
    STRESS = "stress"
    SPIKE = "spike"
    ENDURANCE = "endurance"
    SMOKE = "smoke"


@dataclass
class ScenarioConfig:
    """Configuration for a specific test scenario"""

    name: str
    test_type: TestType
    users: int
    spawn_rate: float
    run_time: str
    host: str
    weight_distribution: dict[str, int]
    expected_rps: float | None = None
    sla_threshold_ms: float | None = 2000


class ScenarioManager:
    """Manages different test scenarios based on environment or configuration"""

    SCENARIOS: ClassVar[dict[str, ScenarioConfig]] = {
        "smoke": ScenarioConfig(
            name="Smoke Test",
            test_type=TestType.SMOKE,
            users=5,
            spawn_rate=1,
            run_time="2m",
            host=os.getenv("HOST", "https://app.staging.drchrono.com"),
            weight_distribution={"get_appointments": 1},
            expected_rps=2.0,
            sla_threshold_ms=3000,
        ),
        "load": ScenarioConfig(
            name="Load Test",
            test_type=TestType.LOAD,
            users=50,
            spawn_rate=5,
            run_time="10m",
            host=os.getenv("HOST", "https://app.staging.drchrono.com"),
            weight_distribution={"get_appointments": 1},
            expected_rps=25.0,
            sla_threshold_ms=2000,
        ),
        "stress": ScenarioConfig(
            name="Stress Test",
            test_type=TestType.STRESS,
            users=200,
            spawn_rate=10,
            run_time="15m",
            host=os.getenv("HOST", "https://app.staging.drchrono.com"),
            weight_distribution={"get_appointments": 1},
            expected_rps=80.0,
            sla_threshold_ms=5000,
        ),
        "spike": ScenarioConfig(
            name="Spike Test",
            test_type=TestType.SPIKE,
            users=500,
            spawn_rate=50,
            run_time="5m",
            host=os.getenv("HOST", "https://app.staging.drchrono.com"),
            weight_distribution={"get_appointments": 1},
            expected_rps=200.0,
            sla_threshold_ms=10000,
        ),
    }

    @classmethod
    def get_scenario(cls, scenario_name: str) -> ScenarioConfig:
        """Get scenario configuration by name"""
        if scenario_name not in cls.SCENARIOS:
            available_scenarios = list(cls.SCENARIOS.keys())
            error_msg = f"Unknown scenario: {scenario_name}. Available: {available_scenarios}"
            raise ValueError(error_msg)
        return cls.SCENARIOS[scenario_name]

    @classmethod
    def list_scenarios(cls) -> list[str]:
        """List all available scenario names"""
        return list(cls.SCENARIOS.keys())
