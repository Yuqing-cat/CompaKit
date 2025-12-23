# CompaKit Architecture Diagram

## High-Level Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACES                          │
├─────────────────┬─────────────────────┬─────────────────────────┤
│   CLI Mode      │   Notebook Mode     │   Programmatic Mode     │
│  python -m cli  │   Jupyter Notebook  │   Python Scripts        │
└────────┬────────┴──────────┬──────────┴──────────┬──────────────┘
         │                   │                     │
         └───────────────────┴─────────────────────┘
                             │
                ┌────────────▼────────────┐
                │   SCENARIO LAYER        │
                │  (Test Orchestration)   │
                ├─────────────────────────┤
                │ • BaseScenario          │
                │ • CRUDBasicScenario     │
                │ • StressTestScenario    │
                │ • APICompatScenario     │
                └────────────┬────────────┘
                             │
            ┌────────────────┼────────────────┐
            │                │                │
      ┌─────▼─────┐    ┌────▼────┐    ┌─────▼─────┐
      │ PAYLOADS  │    │ CLIENTS │    │ REPORTERS │
      │           │    │         │    │           │
      │ • Builder │    │ • ARM   │    │ • JSON    │
      │ • Templat │    │ • WS    │    │ • HTML    │
      │ • Variati │    │         │    │ • CSV     │
      └───────────┘    └────┬────┘    └───────────┘
                            │
                  ┌─────────▼─────────┐
                  │   AZURE ARM API   │
                  │ (Databricks WS)   │
                  └───────────────────┘
```

## Data Flow

```
CONFIG FILE (YAML)
    │
    ├─> Parse & Load
    │
    ├─> Get Credentials (env/keyvault)
    │
    ├─> Initialize Scenario
    │       │
    │       ├─> Generate Payload
    │       │
    │       ├─> Execute Steps
    │       │   ├─> CREATE (PUT)
    │       │   ├─> POLL (GET loop)
    │       │   ├─> READ (GET)
    │       │   ├─> UPDATE (PATCH)
    │       │   ├─> DELETE (DELETE)
    │       │   └─> POLL (GET loop)
    │       │
    │       └─> Collect Metrics
    │           ├─> Timing
    │           ├─> Status Codes
    │           └─> Success/Failure
    │
    └─> Generate Reports
        ├─> JSON (automation)
        ├─> HTML (dashboard)
        ├─> Markdown (docs)
        └─> CSV (analysis)
```

## Module Relationships

```
┌─────────────────────────────────────────────────────────────┐
│  SCENARIOS (Business Logic)                                 │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ BaseScenario (Abstract)                            │    │
│  │  • get_description()                               │    │
│  │  • get_steps()                                     │    │
│  │  • execute() → ScenarioResult                      │    │
│  │  • record_step()                                   │    │
│  │  • measure_operation()                             │    │
│  └────────────────────────────────────────────────────┘    │
│          ▲                                                   │
│          │ extends                                          │
│  ┌───────┴──────────┬────────────────┬──────────────┐     │
│  │                  │                │              │     │
│  │ CRUDBasic        │ StressTest     │ APICompat    │     │
│  └──────────────────┴────────────────┴──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                      uses ↓
┌─────────────────────────────────────────────────────────────┐
│  CORE (API Communication)                                   │
│                                                              │
│  ┌──────────────┐        ┌────────────────────────┐        │
│  │ ArmClient    │◄───────┤ WorkspaceClient        │        │
│  │              │        │                        │        │
│  │ • request()  │        │ • create()             │        │
│  │ • retry()    │        │ • get()                │        │
│  └──────────────┘        │ • patch_tags()         │        │
│                          │ • delete()             │        │
│                          └────────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
           uses ↓                                   uses ↓
┌─────────────────────────┐      ┌──────────────────────────┐
│  UTILS                  │      │  PAYLOADS                │
│                         │      │                          │
│  • configs.py           │      │  • workspace_configs.py  │
│  • pollers.py           │      │  • variations.py         │
│  • metrics.py           │      │  • templates/            │
└─────────────────────────┘      └──────────────────────────┘

                produces ↓
┌─────────────────────────────────────────────────────────────┐
│  REPORTERS (Output Generation)                              │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ BaseReporter (Abstract)                            │    │
│  │  • generate(results, path)                         │    │
│  └────────────────────────────────────────────────────┘    │
│          ▲                                                   │
│          │ extends                                          │
│  ┌───────┴──────┬──────────┬──────────┬──────────┐        │
│  │              │          │          │          │        │
│  │ JSON         │ HTML     │ Markdown │ CSV      │        │
│  └──────────────┴──────────┴──────────┴──────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## Execution Sequence

```
User Input (CLI/Notebook/Code)
    │
    ▼
Load Config (YAML)
    │
    ▼
Initialize Scenario
    │
    ▼
┌───────────────────────┐
│ Execute Scenario      │
│                       │
│ For each step:        │
│  1. Start timer       │
│  2. Call API          │
│  3. Record result     │
│  4. Stop timer        │
│  5. Check success     │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│ Finalize Results      │
│  • Total duration     │
│  • Success count      │
│  • Metadata           │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│ Generate Reports      │
│  • JSON               │
│  • HTML               │
│  • Markdown           │
│  • CSV                │
└───────────────────────┘
```

## Extension Points

```
Want to add...                 Extend...

New test scenario    ──────►   BaseScenario
New report format    ──────►   BaseReporter  
New payload type     ──────►   PayloadVariation
New API client       ──────►   ArmClient
New metric           ──────►   StepResult/ScenarioResult
```

## Benefits of This Architecture

```
┌──────────────────┐
│  SEPARATION      │──► Scenarios │ Payloads │ Reporters
│  OF CONCERNS     │    are independent modules
└──────────────────┘

┌──────────────────┐
│  EXTENSIBILITY   │──► Easy to add new scenarios
│                  │    without modifying existing code
└──────────────────┘

┌──────────────────┐
│  TESTABILITY     │──► Each module can be
│                  │    unit tested independently
└──────────────────┘

┌──────────────────┐
│  REUSABILITY     │──► Components shared across
│                  │    multiple scenarios
└──────────────────┘

┌──────────────────┐
│  MAINTAINABILITY │──► Clear structure makes
│                  │    code easy to understand
└──────────────────┘
```
