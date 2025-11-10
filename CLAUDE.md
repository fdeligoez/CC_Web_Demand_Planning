# [PROJECT_NAME]

**Type:** [Data Pipeline/Web App/Analytics/Power BI/etc.]
**Stack:** [Python/SQL/PySpark/Power BI/Streamlit/etc.]

## Documentation

**ALWAYS read `.agent/README.md` FIRST before any implementation.**
**UPDATE `.agent/` docs AFTER implementing features.**

```
.agent/
├── README.md          # Start here - index of all docs
├── Tasks/            # Feature PRDs & implementation plans
├── System/           # Architecture, integrations, DB schema, core functionality
└── SOP/              # How-to guides (migrations, routing, etc.)
```

## Setup

```bash
# Environment setup
python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# [Add project-specific setup commands]
```

## Commands

```bash
# Development
[COMMAND]              # Start dev server

# Testing
[COMMAND]              # Run tests

# Code quality
[COMMAND]              # Lint code
[COMMAND]              # Format code
[COMMAND]              # Type check

# Build & deploy
[COMMAND]              # Build project
[COMMAND]              # Deploy to [ENV]
```

## Project Structure

```
[PROJECT_NAME]/
├── .agent/               # Project documentation (see above)
├── src/                  # Source code
├── tests/                # Tests
├── [Add key folders]     # Document important directories
└── requirements.txt
```

## Code Style

- Clean, modular code
- Type hints for functions (Python)
- Comments only for complex logic
- Follow existing patterns in codebase
- [Add project-specific style rules]

## Testing

- Run tests before committing: `[TEST_COMMAND]`
- [Add specific testing requirements]

## Workflow

1. Read `.agent/README.md` for context
2. Plan implementation approach
3. Write code following style guide
4. Run tests
5. Update `.agent/` docs
6. Commit with conventional commits

## Gotchas & Warnings

[Document unexpected behaviors, common pitfalls, and important warnings here]

---

## Using This Template

**Customization checklist:**
- [ ] Replace `[PROJECT_NAME]` and all `[PLACEHOLDERS]`
- [ ] Fill in actual commands (dev, test, build)
- [ ] Create `.agent/` folder with README.md
- [ ] Document project-specific gotchas
- [ ] Remove sections that don't apply
- [ ] Keep it concise - delete generic content

**Maintenance:**
- Update after major changes
- Refine based on Claude's instruction-following
- Keep only essential, project-specific information

**v2.0** | [Anthropic Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)