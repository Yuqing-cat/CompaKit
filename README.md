# CompaKit

Benchmarking toolkit for Azure Databricks workspace operations.

## Features

- Scenario-based testing framework
- Multiple report formats (JSON, HTML, Markdown, CSV)
- Interactive Jupyter notebooks
- Support for serverless workspaces, private endpoints, and CMK

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run basic CRUD test
jupyter notebook notebooks/quickstart.ipynb
```

## Notebooks

- **quickstart.ipynb** - Basic workspace CRUD operations
- **advanced_private_endpoint.ipynb** - Serverless workspace with private endpoints
- **serverless_cmk_rotation.ipynb** - Customer-managed key rotation testing

## Structure

```
src/
 core/           # ARM and workspace clients
 scenarios/      # Test scenarios
 payloads/       # Payload generators
 reporters/      # Report generators
 utils/          # Utilities

notebooks/          # Jupyter notebooks for testing
```

## Configuration

Set your Azure token as an environment variable:

```bash
export ARM_TOKEN="your-token-here"
```

Or set it directly in the notebook CONFIG dictionary (not recommended for commits).

## License

MIT License
