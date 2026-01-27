"""
Simple reporters for test results.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Any, Dict
from datetime import datetime
import json


@dataclass
class StepResult:
    """Result of a single test step"""
    step_name: str
    method: str
    api_version: str
    status_code: int
    success: bool
    duration_ms: float
    response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class ScenarioResult:
    """Result of a complete test scenario"""
    scenario_name: str
    workspace_type: str
    location: str
    api_version: str
    start_time: datetime
    end_time: datetime
    success: bool
    total_duration_sec: float
    steps: List[StepResult] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseReporter:
    """Base class for reporters"""
    
    def generate(self, result: ScenarioResult, output_path: str) -> str:
        raise NotImplementedError


class JsonReporter(BaseReporter):
    """Generate JSON reports"""
    
    def generate(self, result: ScenarioResult, output_path: str) -> str:
        data = {
            'scenario_name': result.scenario_name,
            'workspace_type': result.workspace_type,
            'location': result.location,
            'api_version': result.api_version,
            'start_time': result.start_time.isoformat(),
            'end_time': result.end_time.isoformat(),
            'success': result.success,
            'total_duration_sec': result.total_duration_sec,
            'steps': [asdict(s) for s in result.steps],
            'metadata': result.metadata
        }
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        return output_path


class HtmlReporter(BaseReporter):
    """Generate HTML reports"""
    
    def generate(self, result: ScenarioResult, output_path: str) -> str:
        steps_html = ""
        for step in result.steps:
            status_class = "success" if step.success else "failure"
            status_icon = "✓" if step.success else "✗"
            steps_html += f"""
            <tr class="{status_class}">
                <td>{step.step_name}</td>
                <td>{step.method}</td>
                <td>{step.api_version}</td>
                <td>{step.status_code}</td>
                <td>{status_icon}</td>
                <td>{step.duration_ms:.0f}ms</td>
            </tr>"""
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>CompaKit Test Report - {result.scenario_name}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 900px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 2px solid #0078d4; padding-bottom: 10px; }}
        .summary {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin: 20px 0; }}
        .summary-card {{ background: #f8f9fa; padding: 15px; border-radius: 6px; text-align: center; }}
        .summary-card h3 {{ margin: 0 0 5px 0; color: #666; font-size: 14px; }}
        .summary-card .value {{ font-size: 24px; font-weight: bold; color: #333; }}
        .success .value {{ color: #28a745; }}
        .failure .value {{ color: #dc3545; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f8f9fa; font-weight: 600; }}
        tr.success td:nth-child(5) {{ color: #28a745; }}
        tr.failure td:nth-child(5) {{ color: #dc3545; }}
        .metadata {{ margin-top: 30px; padding: 15px; background: #f8f9fa; border-radius: 6px; }}
        .metadata h3 {{ margin-top: 0; }}
        .metadata-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
        .metadata-item {{ font-size: 14px; }}
        .metadata-item strong {{ color: #666; }}
        .footer {{ margin-top: 30px; text-align: center; color: #999; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔬 {result.scenario_name}</h1>
        
        <div class="summary">
            <div class="summary-card {'success' if result.success else 'failure'}">
                <h3>Status</h3>
                <div class="value">{'PASSED' if result.success else 'FAILED'}</div>
            </div>
            <div class="summary-card">
                <h3>Duration</h3>
                <div class="value">{result.total_duration_sec:.1f}s</div>
            </div>
            <div class="summary-card">
                <h3>Steps</h3>
                <div class="value">{len(result.steps)}</div>
            </div>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th>Step</th>
                    <th>Method</th>
                    <th>API Version</th>
                    <th>Status</th>
                    <th>Result</th>
                    <th>Duration</th>
                </tr>
            </thead>
            <tbody>
                {steps_html}
            </tbody>
        </table>
        
        <div class="metadata">
            <h3>📋 Metadata</h3>
            <div class="metadata-grid">
                <div class="metadata-item"><strong>Workspace Type:</strong> {result.workspace_type}</div>
                <div class="metadata-item"><strong>Location:</strong> {result.location}</div>
                <div class="metadata-item"><strong>Start:</strong> {result.start_time.strftime('%Y-%m-%d %H:%M:%S')}</div>
                <div class="metadata-item"><strong>End:</strong> {result.end_time.strftime('%Y-%m-%d %H:%M:%S')}</div>
            </div>
        </div>
        
        <div class="footer">
            Generated by CompaKit 🤖
        </div>
    </div>
</body>
</html>"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        return output_path


class MarkdownReporter(BaseReporter):
    """Generate Markdown reports"""
    
    def generate(self, result: ScenarioResult, output_path: str) -> str:
        steps_md = ""
        for step in result.steps:
            status = "✓" if step.success else "✗"
            steps_md += f"| {step.step_name} | {step.method} | {step.status_code} | {status} | {step.duration_ms:.0f}ms |\n"
        
        md = f"""# {result.scenario_name}

**Status:** {'✅ PASSED' if result.success else '❌ FAILED'}  
**Duration:** {result.total_duration_sec:.1f}s  
**Location:** {result.location}  
**Workspace Type:** {result.workspace_type}  

## Steps

| Step | Method | Status | Result | Duration |
|------|--------|--------|--------|----------|
{steps_md}

---
*Generated by CompaKit*
"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md)
        return output_path


class CsvReporter(BaseReporter):
    """Generate CSV reports"""
    
    def generate(self, result: ScenarioResult, output_path: str) -> str:
        lines = ["step_name,method,api_version,status_code,success,duration_ms"]
        for step in result.steps:
            lines.append(f"{step.step_name},{step.method},{step.api_version},{step.status_code},{step.success},{step.duration_ms:.0f}")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        return output_path


def get_reporter(format: str) -> BaseReporter:
    """Get reporter by format name"""
    reporters = {
        'json': JsonReporter(),
        'html': HtmlReporter(),
        'markdown': MarkdownReporter(),
        'csv': CsvReporter()
    }
    if format not in reporters:
        raise ValueError(f"Unknown format: {format}. Supported: {list(reporters.keys())}")
    return reporters[format]
