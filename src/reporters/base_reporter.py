"""
Comprehensive reporting system with multiple output formats
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from dataclasses import asdict
import json
from datetime import datetime
from pathlib import Path


class BaseReporter(ABC):
    """Abstract base class for reporters"""
    
    @abstractmethod
    def generate(self, results: Any, output_path: str) -> None:
        """Generate report from results"""
        pass
    
    @abstractmethod
    def get_format_name(self) -> str:
        """Return the format name (e.g., 'json', 'html')"""
        pass


class JSONReporter(BaseReporter):
    """JSON reporter for machine-readable output"""
    
    def get_format_name(self) -> str:
        return "json"
    
    def generate(self, results: Any, output_path: str) -> None:
        """Generate JSON report"""
        # Convert dataclass to dict
        if hasattr(results, '__dataclass_fields__'):
            data = self._serialize_dataclass(results)
        else:
            data = results
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        print(f"[REPORT] JSON report saved to: {output_path}")
    
    def _serialize_dataclass(self, obj):
        """Recursively serialize dataclass objects"""
        if hasattr(obj, '__dataclass_fields__'):
            result = {}
            for key, value in asdict(obj).items():
                if isinstance(value, list):
                    result[key] = [self._serialize_dataclass(item) for item in value]
                elif hasattr(value, '__dataclass_fields__'):
                    result[key] = self._serialize_dataclass(value)
                else:
                    result[key] = value
            return result
        return obj


class MarkdownReporter(BaseReporter):
    """Markdown reporter for human-readable summaries"""
    
    def get_format_name(self) -> str:
        return "markdown"
    
    def generate(self, results: Any, output_path: str) -> None:
        """Generate Markdown report"""
        lines = []
        
        # Header
        lines.append(f"# Test Report: {results.scenario_name}")
        lines.append(f"\n**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Summary
        lines.append("## Summary")
        lines.append(f"- **Status**: {'✅ SUCCESS' if results.success else '❌ FAILED'}")
        lines.append(f"- **Workspace Type**: {results.workspace_type}")
        lines.append(f"- **Location**: {results.location}")
        lines.append(f"- **API Version**: {results.api_version}")
        lines.append(f"- **Total Duration**: {results.total_duration_sec:.2f}s")
        lines.append(f"- **Steps**: {results.successful_steps}/{results.total_steps} successful\n")
        
        # Metadata
        if results.metadata:
            lines.append("## Metadata")
            for key, value in results.metadata.items():
                lines.append(f"- **{key}**: {value}")
            lines.append("")
        
        # Step Details
        lines.append("## Step Details")
        lines.append("| Step | Method | API | Status | Duration | Result |")
        lines.append("|------|--------|-----|--------|----------|--------|")
        
        for step in results.steps:
            status_icon = "✅" if step.success else "❌"
            lines.append(
                f"| {step.step_name} | {step.method} | {step.api_version} | "
                f"{step.status_code} | {step.duration_ms:.0f}ms | {status_icon} |"
            )
        
        lines.append("")
        
        # Performance Summary
        lines.append("## Performance")
        total_api_time = sum(step.duration_ms for step in results.steps)
        lines.append(f"- **Total API Time**: {total_api_time:.0f}ms")
        lines.append(f"- **Average Step Time**: {total_api_time/len(results.steps):.0f}ms")
        
        if "provisioning_time_sec" in results.metadata:
            lines.append(f"- **Provisioning Time**: {results.metadata['provisioning_time_sec']}s")
        if "deletion_time_sec" in results.metadata:
            lines.append(f"- **Deletion Time**: {results.metadata['deletion_time_sec']}s")
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        print(f"[REPORT] Markdown report saved to: {output_path}")


class HTMLReporter(BaseReporter):
    """HTML reporter with interactive dashboard"""
    
    def get_format_name(self) -> str:
        return "html"
    
    def generate(self, results: Any, output_path: str) -> None:
        """Generate HTML report with charts"""
        html = self._generate_html(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"[REPORT] HTML report saved to: {output_path}")
    
    def _generate_html(self, results: Any) -> str:
        """Generate HTML content"""
        status_color = "#4CAF50" if results.success else "#f44336"
        status_text = "SUCCESS" if results.success else "FAILED"
        
        # Generate step rows
        step_rows = []
        for step in results.steps:
            icon = "✅" if step.success else "❌"
            row_class = "success" if step.success else "failed"
            step_rows.append(f"""
                <tr class="{row_class}">
                    <td>{icon}</td>
                    <td>{step.step_name}</td>
                    <td><code>{step.method}</code></td>
                    <td>{step.api_version}</td>
                    <td>{step.status_code}</td>
                    <td>{step.duration_ms:.0f}ms</td>
                </tr>
            """)
        
        # Calculate metrics
        total_api_time = sum(step.duration_ms for step in results.steps)
        avg_step_time = total_api_time / len(results.steps)
        
        return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Test Report: {results.scenario_name}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        .status {{
            display: inline-block;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            color: white;
            background: {status_color};
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .metric {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .metric-label {{
            color: #666;
            font-size: 14px;
            margin-bottom: 5px;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        table {{
            width: 100%;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            border-collapse: collapse;
        }}
        th {{
            background: #2196F3;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            padding: 12px;
            border-bottom: 1px solid #eee;
        }}
        tr.success {{
            background: #f1f8f4;
        }}
        tr.failed {{
            background: #fef1f1;
        }}
        code {{
            background: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Test Report: {results.scenario_name}</h1>
        <div class="status">{status_text}</div>
        <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="metrics">
        <div class="metric">
            <div class="metric-label">Workspace Type</div>
            <div class="metric-value">{results.workspace_type}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Location</div>
            <div class="metric-value">{results.location}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Total Duration</div>
            <div class="metric-value">{results.total_duration_sec:.2f}s</div>
        </div>
        <div class="metric">
            <div class="metric-label">Steps Passed</div>
            <div class="metric-value">{results.successful_steps}/{results.total_steps}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Total API Time</div>
            <div class="metric-value">{total_api_time:.0f}ms</div>
        </div>
        <div class="metric">
            <div class="metric-label">Avg Step Time</div>
            <div class="metric-value">{avg_step_time:.0f}ms</div>
        </div>
    </div>
    
    <h2>Step Details</h2>
    <table>
        <thead>
            <tr>
                <th>Status</th>
                <th>Step Name</th>
                <th>Method</th>
                <th>API Version</th>
                <th>HTTP Status</th>
                <th>Duration</th>
            </tr>
        </thead>
        <tbody>
            {''.join(step_rows)}
        </tbody>
    </table>
</body>
</html>
        """


class CSVReporter(BaseReporter):
    """CSV reporter for data analysis"""
    
    def get_format_name(self) -> str:
        return "csv"
    
    def generate(self, results: Any, output_path: str) -> None:
        """Generate CSV report"""
        import csv
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'step_name', 'method', 'api_version', 'status_code',
                'duration_ms', 'success', 'timestamp'
            ])
            
            # Data rows
            for step in results.steps:
                writer.writerow([
                    step.step_name,
                    step.method,
                    step.api_version,
                    step.status_code,
                    f"{step.duration_ms:.2f}",
                    step.success,
                    step.timestamp.isoformat()
                ])
        
        print(f"[REPORT] CSV report saved to: {output_path}")


def get_reporter(format_name: str) -> BaseReporter:
    """Factory function to get reporter by format"""
    reporters = {
        'json': JSONReporter(),
        'markdown': MarkdownReporter(),
        'md': MarkdownReporter(),
        'html': HTMLReporter(),
        'csv': CSVReporter()
    }
    
    reporter = reporters.get(format_name.lower())
    if not reporter:
        raise ValueError(f"Unknown report format: {format_name}. "
                        f"Available: {', '.join(reporters.keys())}")
    return reporter
