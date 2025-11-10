# CLAUDE.md Template

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**Instructions for Template Usage:**
1. Replace `[PROJECT_NAME]` with your actual project name
2. Update technology stack sections based on your project needs
3. Fill in specific commands and configurations
4. Remove unused sections or add project-specific ones

## Project Overview
**Project Name:** [PROJECT_NAME]
**Type:** [Data Pipeline/Web App/Analytics/Power BI/etc.]
**Tech Stack:** [Python/SQL/PySpark/Power BI/Streamlit/etc.]

## Development Setup

### Prerequisites
```bash
# Example - customize based on your project
python --version  # Required: 3.8+
node --version    # If using Node.js
```

### Environment Setup
```bash
# Virtual environment setup (Python projects)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Or conda environment
conda create -n [PROJECT_NAME] python=3.9
conda activate [PROJECT_NAME]
```

### Database/Service Connections
```bash
# Microsoft Fabric workspace connection (if applicable)
# Power BI service connection (if applicable)
# Other service configurations
```

## Common Commands

### Development Commands
```bash
# Start development server (customize based on project type)
python app.py                    # Python apps
streamlit run app.py            # Streamlit apps
jupyter notebook                # Jupyter notebooks
npm run dev                     # Node.js apps
```

### Testing Commands
```bash
# Unit tests
python -m pytest tests/                    # Python
npm test                                   # Node.js
python -m unittest discover tests/        # Python unittest

# Integration tests
python -m pytest tests/integration/

# Data validation tests (for data engineering projects)
python -m pytest tests/data_validation/
```

### Code Quality Commands
```bash
# Linting
flake8 src/                     # Python
pylint src/                     # Python
npm run lint                    # Node.js

# Formatting
black src/                      # Python
isort src/                      # Python imports
prettier --write .              # JavaScript/TypeScript

# Type checking
mypy src/                       # Python
npm run type-check              # TypeScript
```

### Build Commands
```bash
# Build project (customize based on project type)
python setup.py build          # Python packages
npm run build                   # Node.js apps
docker build -t [PROJECT_NAME] .  # Docker projects
```

### Database/Data Commands
```bash
# Database migrations (if applicable)
python manage.py migrate        # Django
flask db upgrade               # Flask-SQLAlchemy

# Data pipeline execution (Microsoft Fabric/Data Engineering)
python pipelines/main.py
spark-submit scripts/etl_job.py

# Data validation
python scripts/validate_data.py
```

## Architecture Overview

### Project Structure
```
[PROJECT_NAME]/
├── src/                    # Source code
├── tests/                  # Test files
├── data/                   # Data files (if applicable)
│   ├── bronze/            # Raw data (Fabric projects)
│   ├── silver/            # Cleaned data
│   └── gold/              # Business-ready data
├── notebooks/             # Jupyter notebooks
├── pipelines/             # Data pipelines (Fabric/Spark)
├── config/                # Configuration files
├── docs/                  # Documentation
└── requirements.txt       # Dependencies
```

### Data Architecture (For Data Engineering Projects)
- **Medallion Architecture:** Bronze → Silver → Gold
- **Star Schema Design:** Dimensional modeling approach
- **Microsoft Fabric Integration:** Lakehouses, Data Warehouses, Pipelines
- **Power BI Integration:** Semantic models and reports

## Code Standards

### General Principles
- **Clean, modular code** that is easy to maintain
- **Use comments sparingly,** only comment complex code
- Follow established best practices for each technology
- Prioritize performance optimization and scalability
- Consider data governance implications (for data projects)

### Python Standards
```python
# Type hints required for functions
def process_data(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """Process dataframe with specified columns.
    
    Args:
        df: Input dataframe
        columns: List of column names to process
        
    Returns:
        Processed dataframe
    """
    pass

# Preferred imports
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
import logging
```

### PySpark Standards (For Fabric Projects)
```python
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import col, when, coalesce

def transform_data(raw_df: DataFrame) -> DataFrame:
    """Transform raw data following star schema design."""
    return (raw_df
        .select(col("field1"), col("field2"))
        .filter(col("field1").isNotNull())
        .withColumn("load_timestamp", current_timestamp())
    )
```

### SQL Standards
```sql
-- Use clear, descriptive naming
-- Format for readability
SELECT 
    d.date_key,
    f.sales_amount
FROM dim_date d
INNER JOIN fact_sales f 
    ON d.date_key = f.date_key;
```

### Power BI/DAX Standards (If Applicable)
```dax
-- Descriptive measure names with comments for complex logic
Total Sales = 
CALCULATE(
    SUM(FactSales[SalesAmount]),
    REMOVEFILTERS(DimProduct[Discontinued])
)
```

## Testing Strategy

### Unit Tests
- Test individual functions and methods
- Mock external dependencies
- Aim for 80%+ code coverage

### Integration Tests
- Test component interactions
- Database/API integration tests
- End-to-end pipeline tests (for data projects)

### Data Quality Tests (For Data Engineering)
- Schema validation
- Data completeness checks
- Business rule validation
- Performance benchmarks

## Microsoft Fabric Specific (If Applicable)

### Workspace Configuration
- **Environment:** [Development/Production]
- **Lakehouse:** [Lakehouse Name]
- **Data Warehouse:** [Warehouse Name]
- **Compute:** [Spark Pool Configuration]

### Pipeline Development Workflow
1. **Bronze Layer:** Raw data ingestion
2. **Silver Layer:** Data cleaning and validation
3. **Gold Layer:** Business-ready aggregations
4. **Semantic Model:** Power BI integration
5. **Reports:** Dashboard and report development

### Performance Optimization
- Partition strategies for large datasets
- Delta Lake optimization techniques
- Query performance monitoring
- Resource utilization tracking

## Power BI Integration (If Applicable)

### Semantic Model Standards
- Star schema design principles
- Optimized relationships and measures
- Row-level security implementation
- Performance optimization

### Report Development
- Consistent visual formatting
- User-friendly navigation
- Mobile-responsive design
- Accessibility compliance

## Git Workflow

### Branch Strategy
```bash
# Feature development
git checkout -b feature/[feature-name]
git commit -m "Add feature description"
git push origin feature/[feature-name]

# Create pull request using GitHub CLI
gh pr create --title "Feature: [description]" --body "Details..."
```

### Commit Standards
- Use conventional commits format
- Include meaningful commit messages
- Reference issue numbers when applicable

## Deployment

### Development Deployment
```bash
# Local development
[DEVELOPMENT_COMMANDS]

# Staging environment
[STAGING_COMMANDS]
```

### Production Deployment
```bash
# Production deployment commands
[PRODUCTION_COMMANDS]

# Monitoring and health checks
[MONITORING_COMMANDS]
```

## Troubleshooting

### Common Issues
1. **Environment Setup:** [Common setup problems and solutions]
2. **Dependencies:** [Dependency conflicts and resolutions]
3. **Performance:** [Performance bottlenecks and optimizations]
4. **Data Issues:** [Data quality problems and fixes]

### Debug Commands
```bash
# Debugging commands specific to your project
[DEBUG_COMMANDS]
```

## Resources

### Documentation Links
- [Project Documentation URL]
- [API Documentation URL]
- [Microsoft Fabric Documentation](https://docs.microsoft.com/fabric/)
- [Power BI Documentation](https://docs.microsoft.com/power-bi/)

### Team Contacts
- **Project Lead:** [Name/Contact]
- **Data Engineering:** [Name/Contact]
- **DevOps:** [Name/Contact]

## Development Workflow Guidelines

### Explore-Plan-Code-Commit Workflow
1. **Explore:** Read relevant files, understand requirements
2. **Plan:** Create implementation plan, discuss approach
3. **Code:** Implement solution following standards
4. **Test:** Run tests, validate functionality
5. **Commit:** Create meaningful commits and pull requests

### Code Review Process
- All changes require peer review
- Automated tests must pass
- Code quality checks must pass
- Documentation updates required for new features

---

**Template Version:** 1.0
**Last Updated:** [DATE]
**Customization Status:** [Template/Customized for Project]