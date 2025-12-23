# CompaKit - Improved Architecture

## Overview
CompaKit is a benchmark testing framework for Azure Databricks workspace API operations, focused on measuring performance, reliability, and API compatibility across different workspace configurations.

## Proposed Structure

```
CompaKit/
├── src/
│   ├── core/                    # Core framework
│   │   ├── __init__.py
│   │   ├── armClient.py         # Enhanced with retry logic and query params
│   │   └── workspaceClient.py   # Extended API coverage
│   │
│   ├── scenarios/               # Test scenario definitions
│   │   ├── __init__.py
│   │   ├── base_scenario.py     # Base scenario class with StepResult/ScenarioResult
│   │   ├── crud_basic.py        # Basic CRUD operations
│   │   └── advanced_scenarios.py # Stress testing, API compatibility (TODO)
│   │
│   ├── payloads/                # Payload generators
│   │   ├── __init__.py
│   │   ├── workspace_configs.py # Workspace configurations
│   │   └── arm_templates.py     # ARM template builders for complex deployments
│   │
│   ├── reporters/               # Report generation
│   │   ├── __init__.py
│   │   └── base_reporter.py     # All reporters with UTF-8 encoding
│   │       ├── JSONReporter
│   │       ├── HTMLReporter
│   │       ├── MarkdownReporter
│   │       └── CSVReporter
│   │
│   ├── utils/                   # Utilities
│   │   ├── __init__.py
│   │   ├── configs.py           # Configuration management
│   │   └── pollers.py           # Polling utilities
│   │
│   └── cli.py                   # Command-line interface
│
├── notebooks/                   # Interactive notebooks
│   ├── quickstart.ipynb                   # Basic CRUD with separated workflow
│   ├── advanced_private_endpoint.ipynb    # Serverless + private endpoints
│   └── serverless_cmk_rotation.ipynb      # CMK key rotation testing
│
├── configs/                     # Configuration files
│   └── default.yaml
│
├── results/                     # Test results (gitignored)
│   ├── runs/
│   ├── reports/
│   └── metrics/
│
├── ARCHITECTURE.md              # This file
├── IMPROVEMENTS.md              # Improvement summary
├── MIGRATION.md                 # Migration guide from old structure
├── README.md
└── requirements.txt
```

## Key Improvements

### 1. **Scenario-Based Architecture**
- Abstract base class for scenarios
- Easy extension for new test patterns
- Composable scenario chains

### 2. **Payload Management**
- Template-based payload generation
- Parameterized variations
- Reusable configurations

### 3. **Comprehensive Reporting**
- Multiple output formats
- Historical comparison
- Performance metrics visualization
- Error analysis

### 4. **Metrics Collection**
- Request/response timings
- Success/failure rates
- Resource usage tracking
- API latency breakdown

### 5. **Configuration Management**
- YAML-based configuration
- Environment-specific settings
- Secure credential handling

### 6. **Notebook Support**
- **quickstart.ipynb**: Basic CRUD workflow with separated create/delete operations
- **advanced_private_endpoint.ipynb**: Serverless workspaces with private endpoints and VNet
- **serverless_cmk_rotation.ipynb**: Customer-managed key rotation testing with manual verification

## Key Design Patterns
- YAML-based configuration
- Environment-specific settings
- Credential management (Azure Key Vault integration)

## Usage Examples

### CLI Mode
```bash
# Run default CRUD scenario
python -m src.cli run --scenario crud_basic --env canary

# Run all scenarios for benchmarking
python -m src.cli benchmark --config configs/scenarios.yaml

# Generate report from previous run
python -m src.cli report --run-id <id> --format html
```

### Programmatic Mode
```python
from src.scenarios import CRUDBasicScenario
from src.reporters import HTMLReporter

scenario = CRUDBasicScenario(config)
results = scenario.run()
reporter = HTMLReporter()
reporter.generate(results, "report.html")
```

### Notebook Mode
- **quickstart.ipynb**: Basic CRUD operations with separated workflow
- **advanced_private_endpoint.ipynb**: Complex deployments with ARM templates or REST API
- **serverless_cmk_rotation.ipynb**: CMK key rotation with manual verification points

## Benefits

1. **Extensibility**: Easy to add new scenarios without modifying core code
2. **Maintainability**: Separation of concerns, modular design
3. **Reusability**: Shared components across scenarios
4. **Observability**: Comprehensive metrics and reporting
5. **Flexibility**: Multiple interfaces (CLI, notebook, programmatic)
