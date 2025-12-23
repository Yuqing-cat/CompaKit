# Contributing to CompaKit

Thank you for your interest in contributing to CompaKit! This document provides guidelines and information for contributors.

## 🎯 Ways to Contribute

- **Report bugs** via GitHub issues
- **Suggest features** or improvements
- **Submit pull requests** with bug fixes or new features
- **Improve documentation** 
- **Share test scenarios** and use cases
- **Write tutorials** or blog posts

## 🚀 Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then:
git clone https://github.com/YOUR_USERNAME/CompaKit.git
cd CompaKit
```

### 2. Set Up Development Environment

```bash
# Install dependencies
pip install -r requirements.txt

# Optional: Install development dependencies
pip install pytest pytest-cov black flake8
```

### 3. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

## 📝 Development Guidelines

### Code Style

- Follow **PEP 8** Python style guide
- Use **type hints** where appropriate
- Write **docstrings** for classes and functions
- Keep functions focused and modular
- Use meaningful variable names

Example:
```python
from typing import Dict, Any
from dataclasses import dataclass

@dataclass
class StepResult:
    """Result of a single test step.
    
    Attributes:
        step_name: Descriptive name of the step
        duration_ms: Execution time in milliseconds
        success: Whether the step succeeded
    """
    step_name: str
    duration_ms: float
    success: bool
```

### Adding a New Scenario

1. Create a new file in `src/scenarios/`:

```python
from src.scenarios.base_scenario import BaseScenario, ScenarioResult, StepResult

class MyCustomScenario(BaseScenario):
    """Description of what this scenario tests."""
    
    def get_description(self) -> str:
        return "My custom test scenario"
    
    def get_steps(self) -> list:
        return ["step1", "step2", "step3"]
    
    def execute(self) -> ScenarioResult:
        """Execute the scenario and return results."""
        # Your implementation here
        pass
```

2. Add tests in `tests/test_scenarios.py`
3. Update documentation
4. Submit a pull request

### Adding a New Reporter

1. Extend `BaseReporter` in `src/reporters/`:

```python
class MyCustomReporter(BaseReporter):
    """Custom report format."""
    
    def generate(self, results: ScenarioResult, output_path: str) -> None:
        """Generate report in custom format."""
        # Your implementation here
        pass
```

2. Add to reporter factory
3. Update documentation
4. Submit a pull request

### Adding a New Notebook

1. Create notebook in `notebooks/`
2. Include:
   - Clear title and description
   - Setup cells (path configuration)
   - Configuration section
   - Step-by-step workflow
   - Documentation cells explaining each step
   - Cleanup section
3. Test thoroughly
4. Add to README.md
5. Submit a pull request

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_scenarios.py
```

### Writing Tests

- Write tests for new features
- Maintain or improve code coverage
- Use descriptive test names
- Include both positive and negative test cases

Example:
```python
def test_crud_basic_scenario_success():
    """Test successful CRUD scenario execution."""
    config = {
        'subscriptionId': 'test-sub',
        'resourceGroupName': 'test-rg',
        # ... other config
    }
    scenario = CRUDBasicScenario(config)
    results = scenario.execute()
    assert results.success
```

## 📚 Documentation

### Updating Documentation

When making changes, update relevant documentation:

- **README.md**: User-facing documentation and examples
- **ARCHITECTURE.md**: Design decisions and patterns
- **CHANGELOG.md**: Document your changes
- **Docstrings**: In-code documentation
- **Notebooks**: Interactive tutorials

### Documentation Style

- Use **Markdown** for documentation files
- Include **code examples** where helpful
- Add **links** to related documentation
- Use **emoji** sparingly for visual organization 📝
- Keep language clear and concise

## 🔍 Code Review Process

1. **Submit pull request** with clear description
2. **Wait for review** from maintainers
3. **Address feedback** and make requested changes
4. **Tests must pass** before merging
5. **Documentation must be updated**

### Pull Request Checklist

- [ ] Code follows project style guidelines
- [ ] Tests added/updated and passing
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Commit messages are clear and descriptive
- [ ] No merge conflicts
- [ ] Tested locally

## 🐛 Reporting Bugs

### Before Submitting

1. **Search existing issues** to avoid duplicates
2. **Try latest version** to see if bug is fixed
3. **Gather information**: Python version, OS, error messages

### Bug Report Template

```markdown
**Description**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Run command '...'
2. With config '...'
3. See error

**Expected Behavior**
What you expected to happen

**Actual Behavior**
What actually happened

**Environment**
- OS: Windows/macOS/Linux
- Python version: 3.x
- CompaKit version: 2.0.0

**Error Messages**
```
Paste error messages here
```

**Additional Context**
Any other relevant information
```

## 💡 Feature Requests

### Before Submitting

1. **Check if feature exists** in latest version
2. **Search existing issues** for similar requests
3. **Consider if it fits** project scope

### Feature Request Template

```markdown
**Problem Statement**
What problem does this solve?

**Proposed Solution**
How should it work?

**Alternatives Considered**
What other solutions did you consider?

**Additional Context**
Any other relevant information
```

## 🎨 Commit Messages

Use clear, descriptive commit messages:

```bash
# Good
git commit -m "Add serverless workspace scenario"
git commit -m "Fix UTF-8 encoding in CSV reporter"
git commit -m "Update README with new notebook examples"

# Not ideal
git commit -m "Fix bug"
git commit -m "Update stuff"
git commit -m "WIP"
```

### Commit Message Format

```
<type>: <subject>

<body (optional)>

<footer (optional)>
```

Types:
- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting)
- **refactor**: Code refactoring
- **test**: Test changes
- **chore**: Maintenance tasks

## 📄 License

By contributing to CompaKit, you agree that your contributions will be licensed under the MIT License.

## 🙏 Recognition

Contributors will be recognized in:
- **CHANGELOG.md** for significant contributions
- **README.md** contributors section (if created)
- Git commit history

## 📞 Questions?

- **Create an issue** for questions
- **Check existing documentation** first
- **Be patient** - maintainers are volunteers

## 🎉 Thank You!

Your contributions help make CompaKit better for everyone. We appreciate your time and effort!

---

**Happy Contributing! 🚀**
