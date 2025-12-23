"""
CLI interface for CompaKit
"""
import argparse
import sys
import yaml
from pathlib import Path
from datetime import datetime
import os


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_token(token_source: str) -> str:
    """Get authentication token from various sources"""
    if token_source.startswith("env:"):
        env_var = token_source.split(":", 1)[1]
        token = os.getenv(env_var)
        if not token:
            raise ValueError(f"Environment variable {env_var} not set")
        return token
    elif token_source.startswith("keyvault:"):
        # TODO: Implement Azure Key Vault integration
        raise NotImplementedError("Key Vault integration not yet implemented")
    else:
        return token_source


def run_scenario(args):
    """Run a specific scenario"""
    from src.scenarios.crud_basic import CRUDBasicScenario
    from src.reporters.base_reporter import get_reporter
    from src.utils.configs import default_ws_name
    
    # Load configuration
    config = load_config(args.config)
    
    # Get token
    token = get_token(config['auth']['tokenSource'])
    
    # Prepare scenario config
    scenario_config = {
        'subscriptionId': config['azure']['subscriptionId'],
        'resourceGroupName': config['azure']['resourceGroupName'],
        'location': config['azure']['location'],
        'workspaceName': default_ws_name(config['workspace']['type']),
        'workspaceType': config['workspace']['type'],
        'apiCreate': config['api']['createVersion'],
        'apiValidate': config['api']['validateVersion'],
        'armEndpoint': config['azure']['armEndpoint'],
        'token': token
    }
    
    # Run scenario
    print(f"[START] Running scenario: {args.scenario}")
    
    if args.scenario == "crud_basic":
        scenario = CRUDBasicScenario(scenario_config)
    else:
        print(f"[ERROR] Unknown scenario: {args.scenario}")
        return 1
    
    results = scenario.execute()
    
    # Generate reports
    output_dir = Path(config['reporting']['outputDir'])
    output_dir.mkdir(parents=True, exist_ok=True)
    
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    for format_name in config['reporting']['formats']:
        reporter = get_reporter(format_name)
        ext = reporter.get_format_name()
        output_path = output_dir / f"report_{run_id}.{ext}"
        reporter.generate(results, str(output_path))
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"SCENARIO: {results.scenario_name}")
    print(f"STATUS: {'✅ SUCCESS' if results.success else '❌ FAILED'}")
    print(f"DURATION: {results.total_duration_sec:.2f}s")
    print(f"STEPS: {results.successful_steps}/{results.total_steps} passed")
    print(f"{'='*60}\n")
    
    return 0 if results.success else 1


def benchmark(args):
    """Run benchmark suite"""
    config = load_config(args.config)
    
    # TODO: Implement benchmark runner
    print("[TODO] Benchmark mode not yet implemented")
    print("Will run all enabled scenarios and generate comparison reports")
    
    return 0


def report(args):
    """Generate report from previous run"""
    # TODO: Implement report regeneration
    print(f"[TODO] Report generation from run {args.run_id} not yet implemented")
    
    return 0


def list_scenarios(args):
    """List available scenarios"""
    print("Available scenarios:")
    print("  - crud_basic: Basic CRUD operations (CREATE→GET→PATCH→GET→DELETE)")
    print("  - stress_create: Stress test workspace creation")
    print("  - api_compatibility: Test across multiple API versions")
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="CompaKit - Azure Databricks Workspace Benchmark Tool"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run a specific scenario')
    run_parser.add_argument('--scenario', required=True, help='Scenario name')
    run_parser.add_argument('--config', default='configs/default.yaml', 
                           help='Configuration file')
    run_parser.set_defaults(func=run_scenario)
    
    # Benchmark command
    bench_parser = subparsers.add_parser('benchmark', 
                                        help='Run benchmark suite')
    bench_parser.add_argument('--config', default='configs/default.yaml',
                             help='Configuration file')
    bench_parser.set_defaults(func=benchmark)
    
    # Report command
    report_parser = subparsers.add_parser('report', 
                                         help='Generate report from previous run')
    report_parser.add_argument('--run-id', required=True, help='Run ID')
    report_parser.add_argument('--format', default='html', 
                              help='Report format (json/markdown/html/csv)')
    report_parser.set_defaults(func=report)
    
    # List command
    list_parser = subparsers.add_parser('list', help='List available scenarios')
    list_parser.set_defaults(func=list_scenarios)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
