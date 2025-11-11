# Web Demand Planning

**Type:** Data Analytics / AI-Powered Forecasting System
**Stack:** Python, Streamlit, Azure (SQL, Functions), Xentral API, MS Fabric

## Documentation

**ALWAYS read `.agent/README.md` FIRST before any implementation.**
**UPDATE `.agent/` docs AFTER implementing features.**

```
.agent/
├── README.md          # Start here - project overview & status
├── Tasks/            # Xentral_Demand_Planning_Proposal.md (complete spec)
├── System/           # Architecture, API integration, DB schema (future)
└── SOP/              # Operations guides, troubleshooting (future)
```

## Setup

```bash
# Environment setup
python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Azure CLI (for deployments)
az login

# Environment variables
cp .env.example .env
# Edit .env with Xentral API credentials, Azure connection strings
```

## Commands

```bash
# Development
streamlit run src/app.py              # Start Streamlit dashboard
python src/etl/run_pipeline.py       # Run data extraction manually

# Testing
pytest tests/                         # Run all tests
pytest tests/test_forecasting.py     # Test forecasting models

# Code quality
ruff check src/                       # Lint code
ruff format src/                      # Format code
mypy src/                             # Type check

# Azure Functions (ETL)
cd src/etl/azure_functions
func start                            # Test functions locally
```

## Project Structure

```
CC_Web_Demand_Planning/
├── .agent/                   # Project documentation
│   ├── README.md
│   └── Tasks/
│       └── Xentral_Demand_Planning_Proposal.md
├── src/
│   ├── app.py               # Streamlit main application
│   ├── etl/                 # Data extraction & transformation
│   │   ├── xentral_client.py
│   │   ├── fabric_client.py
│   │   └── azure_functions/ # Scheduled ETL jobs
│   ├── forecasting/         # ML models
│   │   ├── sarima_model.py
│   │   ├── prophet_model.py
│   │   └── xgboost_model.py
│   ├── optimization/        # Inventory & order optimization
│   ├── database/            # Database models & migrations
│   └── utils/               # Shared utilities
├── tests/                   # Unit & integration tests
├── config/                  # Configuration files
├── requirements.txt
└── README.md
```

## Code Style

- Clean, modular code with single responsibility principle
- Type hints for all functions (Python 3.11+)
- Docstrings for public functions (Google style)
- Comments only for complex business logic
- Use Pydantic for data validation
- Follow PEP 8 via Ruff formatter

## Testing

- Run tests before committing: `pytest`
- Minimum 80% code coverage for core modules
- Mock external APIs (Xentral, Fabric) in tests
- Integration tests for end-to-end data flow

## Workflow

1. Read `.agent/README.md` for context
2. Review proposal in `.agent/Tasks/` for feature specs
3. Plan implementation approach
4. Write code with type hints and docstrings
5. Write tests (TDD preferred)
6. Run tests and quality checks
7. Update `.agent/` docs if needed
8. Commit with conventional commits (feat:, fix:, docs:, etc.)

## Gotchas & Warnings

### Xentral API
- **Rate Limiting**: Implement exponential backoff for retries
- **Missing Endpoints**: BOM and Transfer Orders not directly available in v1 API
  - Workaround: Manual CSV upload or request custom endpoints
- **REST API Deprecated**: Only use `/api/v1/*` endpoints (new Xentral API)
- **Authentication**: Use Personal Access Tokens (PAT), not legacy keys

### Forecasting
- **Perishable Goods**: Tea has limited shelf-life (~12-24 months)
  - Always factor in expiration dates when recommending order quantities
- **Seasonality**: Multiple patterns (weekly, monthly, yearly)
  - Use SARIMA or Prophet for multi-seasonal decomposition
- **Cold Start**: New products/stores lack historical data
  - Use analog forecasting based on similar products/locations

### Data Pipeline
- **Incremental Loads**: Always use timestamp filters to avoid full reloads
- **Data Quality**: Validate incoming data (nulls, outliers, duplicates)
- **Error Handling**: Log all API errors; alert on critical failures

### Azure
- **Cost Management**: Monitor Azure SQL DTU usage; optimize queries
- **Function Timeout**: Azure Functions have 10-min max execution (consumption plan)
  - Break large ETL jobs into smaller batches

---

**v2.0** | [Anthropic Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)
