"""
Base scenario class for all test scenarios.
Provides common infrastructure for test execution, metrics collection, and reporting.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import time


@dataclass
class StepResult:
    """Result of a single test step"""
    step_name: str
    method: str
    api_version: str
    status_code: int
    duration_ms: float
    success: bool
    response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ScenarioResult:
    """Complete result of a scenario execution"""
    scenario_name: str
    workspace_type: str
    location: str
    api_version: str
    start_time: datetime
    end_time: datetime
    total_duration_sec: float
    success: bool
    steps: List[StepResult] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def total_steps(self) -> int:
        return len(self.steps)
    
    @property
    def successful_steps(self) -> int:
        return sum(1 for step in self.steps if step.success)
    
    @property
    def failed_steps(self) -> int:
        return self.total_steps - self.successful_steps


class BaseScenario(ABC):
    """
    Abstract base class for test scenarios.
    
    Subclasses must implement:
    - get_description(): Return scenario description
    - get_steps(): Return list of step definitions
    - execute(): Run the scenario
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.workspace_client = None
        self.results: List[StepResult] = []
        self.metadata: Dict[str, Any] = {}
        
    @abstractmethod
    def get_description(self) -> str:
        """Return a human-readable description of the scenario"""
        pass
    
    @abstractmethod
    def get_steps(self) -> List[str]:
        """Return list of step names in execution order"""
        pass
    
    @abstractmethod
    def execute(self) -> ScenarioResult:
        """Execute the scenario and return results"""
        pass
    
    def record_step(self, step_name: str, method: str, api_version: str, 
                   response: Dict[str, Any], duration_ms: float) -> StepResult:
        """Record a test step result"""
        status = response.get("status", 0)
        success = 200 <= status < 300
        
        step = StepResult(
            step_name=step_name,
            method=method,
            api_version=api_version,
            status_code=status,
            duration_ms=duration_ms,
            success=success,
            response=response.get("json"),
            error=response.get("text") if not success else None
        )
        
        self.results.append(step)
        return step
    
    def finalize_results(self, start_time: datetime, success: bool) -> ScenarioResult:
        """Create final scenario result"""
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        return ScenarioResult(
            scenario_name=self.__class__.__name__,
            workspace_type=self.config.get("workspaceType", "Unknown"),
            location=self.config.get("location", "Unknown"),
            api_version=self.config.get("apiValidate", "Unknown"),
            start_time=start_time,
            end_time=end_time,
            total_duration_sec=duration,
            success=success,
            steps=self.results,
            metadata=self.metadata
        )
    
    def measure_operation(self, operation_fn, *args, **kwargs):
        """Helper to measure operation duration"""
        start = time.time()
        result = operation_fn(*args, **kwargs)
        duration_ms = (time.time() - start) * 1000
        return result, duration_ms
