# Contributing

Thank you for your interest in contributing to the AI Business Knowledge Assistant!

## Getting Started

### Prerequisites

- Python 3.13+
- [UV](https://github.com/astral-sh/uv) package manager
- Node.js 20+ (for frontend)

### Development Setup

```bash
# Clone the repository
git clone https://github.com/mikhailesemchik-ui/ai-business-knowledge-assistant.git
cd ai-business-knowledge-assistant

# Install backend dependencies
uv sync

# Install frontend dependencies
cd frontend && npm ci && cd ..

# Copy environment template
cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

## Development Workflow

### Branch Naming

- `feature/*` - New features
- `fix/*` - Bug fixes
- `docs/*` - Documentation updates
- `refactor/*` - Code refactoring
- `test/*` - Test additions or fixes

### Making Changes

1. Create a branch from `main`
2. Make your changes
3. Run tests and linting
4. Commit with a descriptive message
5. Open a pull request

### Running Tests

```bash
# Backend tests
uv run pytest

# Backend linting
uv run ruff check .
uv run ruff format --check .

# Type checking
uv run mypy app/

# Frontend tests
cd frontend && npm run lint && npm test -- --run
```

### Commit Messages

Follow conventional commit format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

Example:
```
feat(api): add document search endpoint

- Implement semantic search with filters
- Add pagination support

Closes #42
```

## Code Style

### Python

- Follow PEP 8
- Use type hints for all function signatures
- Max line length: 100 characters
- Use double quotes for strings
- Format with `ruff format`

### TypeScript/React

- Use TypeScript for all new code
- Follow existing patterns in the codebase
- Format with Prettier

## Pull Request Process

1. Ensure all tests pass
2. Update documentation if needed
3. Add tests for new functionality
4. Request review from maintainers

## Questions?

Open an issue for questions or discussion.
