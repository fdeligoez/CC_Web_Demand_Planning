# Automation Patterns Reference

Patterns and examples for automating Microsoft Fabric operations using Fabric CLI in CI/CD pipelines and scripts.

## Overview

Fabric CLI enables automation of repetitive tasks, environment synchronization, and deployment workflows. This reference provides battle-tested patterns for common automation scenarios.

## Authentication for Automation

### Service Principal Setup

**Creating Service Principal:**

1. Register app in Azure AD (Entra ID)
2. Create client secret or certificate
3. Grant Fabric workspace permissions (Admin or Contributor)
4. Store credentials securely (Azure Key Vault, GitHub Secrets, etc.)

**Login in Scripts:**

```bash
#!/bin/bash
# Recommended: use environment variables for credentials

export FABRIC_TENANT_ID="<tenant-id>"
export FABRIC_CLIENT_ID="<client-id>"
export FABRIC_CLIENT_SECRET="<client-secret>"

fab auth login --service-principal \
  --tenant "$FABRIC_TENANT_ID" \
  --client-id "$FABRIC_CLIENT_ID" \
  --client-secret "$FABRIC_CLIENT_SECRET"

# Verify authentication
fab auth status
```

**Using Certificate-Based Auth:**

```bash
fab auth login --service-principal \
  --tenant "$FABRIC_TENANT_ID" \
  --client-id "$FABRIC_CLIENT_ID" \
  --certificate-path ./cert.pem \
  --certificate-password "$CERT_PASSWORD"
```

### GitHub Actions Example

```yaml
name: Deploy Semantic Model

on:
  push:
    branches: [main]
    paths:
      - 'models/**'

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install Fabric CLI
      run: pip install ms-fabric-cli

    - name: Authenticate to Fabric
      env:
        FABRIC_TENANT_ID: ${{ secrets.FABRIC_TENANT_ID }}
        FABRIC_CLIENT_ID: ${{ secrets.FABRIC_CLIENT_ID }}
        FABRIC_CLIENT_SECRET: ${{ secrets.FABRIC_CLIENT_SECRET }}
      run: |
        fab auth login --service-principal \
          --tenant "$FABRIC_TENANT_ID" \
          --client-id "$FABRIC_CLIENT_ID" \
          --client-secret "$FABRIC_CLIENT_SECRET"

    - name: Import Semantic Model
      run: |
        fab import ./models/sales-model \
          /Production.Workspace/SalesModel.SemanticModel \
          --overwrite

    - name: Verify Deployment
      run: |
        fab desc /Production.Workspace/SalesModel.SemanticModel
```

### Azure DevOps Pipeline Example

```yaml
trigger:
  branches:
    include:
    - main
  paths:
    include:
    - models/*

pool:
  vmImage: 'ubuntu-latest'

variables:
  - group: fabric-credentials  # Variable group with service principal

steps:
- task: UsePythonVersion@0
  inputs:
    versionSpec: '3.11'
  displayName: 'Set up Python'

- script: |
    pip install ms-fabric-cli
  displayName: 'Install Fabric CLI'

- script: |
    fab auth login --service-principal \
      --tenant "$(FABRIC_TENANT_ID)" \
      --client-id "$(FABRIC_CLIENT_ID)" \
      --client-secret "$(FABRIC_CLIENT_SECRET)"
  displayName: 'Authenticate to Fabric'
  env:
    FABRIC_TENANT_ID: $(FABRIC_TENANT_ID)
    FABRIC_CLIENT_ID: $(FABRIC_CLIENT_ID)
    FABRIC_CLIENT_SECRET: $(FABRIC_CLIENT_SECRET)

- script: |
    fab import ./models/sales-model \
      /Production.Workspace/SalesModel.SemanticModel \
      --overwrite
  displayName: 'Deploy Semantic Model'
```

## Common Automation Patterns

### Pattern 1: Batch Export All Semantic Models

**Use Case:** Backup all semantic models from workspace for version control or disaster recovery.

```bash
#!/bin/bash
# export_all_models.sh

WORKSPACE="/Production.Workspace"
EXPORT_DIR="./exports/$(date +%Y%m%d)"

echo "Exporting all semantic models from $WORKSPACE..."
mkdir -p "$EXPORT_DIR"

# Get list of all semantic models
models=$(fab ls "$WORKSPACE/*.SemanticModel" --format json | \
  jq -r '.[].displayName')

# Export each model
for model in $models; do
    echo "Exporting $model..."
    fab export "$WORKSPACE/$model.SemanticModel" \
      "$EXPORT_DIR/$model" \
      --format tmdl

    if [ $? -eq 0 ]; then
        echo "✓ $model exported successfully"
    else
        echo "✗ Failed to export $model"
    fi
done

echo "Export complete. Models saved to $EXPORT_DIR"
```

### Pattern 2: Environment Synchronization

**Use Case:** Sync items from development to staging/production workspaces.

```bash
#!/bin/bash
# sync_environments.sh

SOURCE_WORKSPACE="/Development.Workspace"
TARGET_WORKSPACE="/Staging.Workspace"
ITEM_TYPE="$1"  # e.g., "Report", "Notebook"

if [ -z "$ITEM_TYPE" ]; then
    echo "Usage: $0 <ItemType>"
    echo "Example: $0 Report"
    exit 1
fi

echo "Syncing $ITEM_TYPE items from $SOURCE_WORKSPACE to $TARGET_WORKSPACE..."

# Get list of items
items=$(fab ls "$SOURCE_WORKSPACE/*.$ITEM_TYPE" --format json | \
  jq -r '.[].displayName')

for item in $items; do
    echo "Processing $item..."

    # Export from source
    temp_dir=$(mktemp -d)
    fab export "$SOURCE_WORKSPACE/$item.$ITEM_TYPE" "$temp_dir/$item"

    # Import to target
    fab import "$temp_dir/$item" \
      "$TARGET_WORKSPACE/$item.$ITEM_TYPE" \
      --overwrite

    # Cleanup
    rm -rf "$temp_dir"

    echo "✓ $item synced"
done

echo "Synchronization complete"
```

### Pattern 3: Automated Schema Validation

**Use Case:** Validate semantic model schemas as part of CI/CD pipeline.

```bash
#!/bin/bash
# validate_schemas.sh

WORKSPACE="/Development.Workspace"
MODEL="$1"
LAKEHOUSE="$2"

if [ -z "$MODEL" ] || [ -z "$LAKEHOUSE" ]; then
    echo "Usage: $0 <ModelName> <LakehouseName>"
    exit 1
fi

echo "Validating schema for $MODEL against $LAKEHOUSE..."

# Export model
TEMP_DIR=$(mktemp -d)
fab export "$WORKSPACE/$MODEL.SemanticModel" "$TEMP_DIR/model" --format tmdl

# Check each table
EXIT_CODE=0
for table_file in "$TEMP_DIR/model/tables"/*.tmdl; do
    table_name=$(basename "$table_file" .tmdl)
    echo "Checking table: $table_name"

    # Get lakehouse schema
    lakehouse_schema=$(fab table schema "$WORKSPACE/$LAKEHOUSE.Lakehouse/Tables/$table_name" 2>/dev/null)

    if [ -z "$lakehouse_schema" ]; then
        echo "✗ Table $table_name not found in lakehouse"
        EXIT_CODE=1
        continue
    fi

    # Extract columns from TMDL
    tmdl_columns=$(grep "sourceColumn:" "$table_file" | sed 's/.*sourceColumn: //' | sort)

    # Extract columns from lakehouse (simplified - adjust based on actual output format)
    lakehouse_columns=$(echo "$lakehouse_schema" | grep -oP 'column: \K\w+' | sort)

    # Compare
    if [ "$tmdl_columns" != "$lakehouse_columns" ]; then
        echo "✗ Schema mismatch for $table_name"
        echo "  TMDL columns: $tmdl_columns"
        echo "  Lakehouse columns: $lakehouse_columns"
        EXIT_CODE=1
    else
        echo "✓ $table_name schema valid"
    fi
done

# Cleanup
rm -rf "$TEMP_DIR"

exit $EXIT_CODE
```

### Pattern 4: Workspace Item Inventory

**Use Case:** Generate inventory report of all items in workspace for auditing.

```bash
#!/bin/bash
# workspace_inventory.sh

WORKSPACE="$1"
OUTPUT_FILE="inventory_$(date +%Y%m%d_%H%M%S).csv"

if [ -z "$WORKSPACE" ]; then
    echo "Usage: $0 <WorkspacePath>"
    exit 1
fi

echo "Generating inventory for $WORKSPACE..."

# Get all items with metadata
fab ls "$WORKSPACE" -l --format json | \
  jq -r '["Name","Type","Modified","Size"],
         (.[] | [.displayName, .type, .modifiedDateTime, .size]) |
         @csv' > "$OUTPUT_FILE"

echo "Inventory saved to $OUTPUT_FILE"
cat "$OUTPUT_FILE"
```

### Pattern 5: Conditional Deployment

**Use Case:** Deploy only if changes detected (using git).

```bash
#!/bin/bash
# conditional_deploy.sh

MODEL_PATH="./models/sales-model"
WORKSPACE="/Production.Workspace"
MODEL_NAME="SalesModel"

# Check if model files changed
if git diff --quiet HEAD~1 HEAD -- "$MODEL_PATH"; then
    echo "No changes detected in $MODEL_PATH. Skipping deployment."
    exit 0
fi

echo "Changes detected. Deploying $MODEL_NAME..."

# Validate first
./validate_schemas.sh "$MODEL_NAME" "ProductionLakehouse"

if [ $? -ne 0 ]; then
    echo "Validation failed. Aborting deployment."
    exit 1
fi

# Deploy
fab import "$MODEL_PATH" \
  "$WORKSPACE/$MODEL_NAME.SemanticModel" \
  --overwrite

if [ $? -eq 0 ]; then
    echo "✓ Deployment successful"

    # Tag the deployment
    git tag "deploy-$MODEL_NAME-$(date +%Y%m%d_%H%M%S)"
else
    echo "✗ Deployment failed"
    exit 1
fi
```

### Pattern 6: Rollback Mechanism

**Use Case:** Rollback to previous version if deployment fails.

```bash
#!/bin/bash
# deploy_with_rollback.sh

MODEL_PATH="$1"
WORKSPACE="$2"
MODEL_NAME="$3"
BACKUP_DIR="./backups"

if [ -z "$MODEL_PATH" ] || [ -z "$WORKSPACE" ] || [ -z "$MODEL_NAME" ]; then
    echo "Usage: $0 <model-path> <workspace> <model-name>"
    exit 1
fi

echo "Backing up current model..."
mkdir -p "$BACKUP_DIR"
BACKUP_PATH="$BACKUP_DIR/${MODEL_NAME}_$(date +%Y%m%d_%H%M%S)"

fab export "$WORKSPACE/$MODEL_NAME.SemanticModel" "$BACKUP_PATH" --format tmdl

if [ $? -ne 0 ]; then
    echo "✗ Backup failed. Aborting deployment."
    exit 1
fi

echo "✓ Backup saved to $BACKUP_PATH"
echo "Deploying new version..."

fab import "$MODEL_PATH" \
  "$WORKSPACE/$MODEL_NAME.SemanticModel" \
  --overwrite

if [ $? -ne 0 ]; then
    echo "✗ Deployment failed. Rolling back..."

    fab import "$BACKUP_PATH" \
      "$WORKSPACE/$MODEL_NAME.SemanticModel" \
      --overwrite

    if [ $? -eq 0 ]; then
        echo "✓ Rollback successful"
    else
        echo "✗ Rollback failed - manual intervention required!"
    fi
    exit 1
fi

echo "✓ Deployment successful"
```

## Advanced Patterns

### Pattern 7: Multi-Workspace Deployment

**Use Case:** Deploy same model to multiple workspaces (multi-tenant scenario).

```bash
#!/bin/bash
# multi_workspace_deploy.sh

MODEL_PATH="./models/shared-model"
MODEL_NAME="SharedAnalytics"

WORKSPACES=(
    "/Customer1.Workspace"
    "/Customer2.Workspace"
    "/Customer3.Workspace"
)

for workspace in "${WORKSPACES[@]}"; do
    echo "Deploying to $workspace..."

    fab import "$MODEL_PATH" \
      "$workspace/$MODEL_NAME.SemanticModel" \
      --overwrite

    if [ $? -eq 0 ]; then
        echo "✓ $workspace deployment successful"
    else
        echo "✗ $workspace deployment failed"
    fi
done
```

### Pattern 8: Data Quality Checks Pre-Deployment

**Use Case:** Validate data quality before deploying models that depend on it.

```bash
#!/bin/bash
# deploy_with_quality_checks.sh

WORKSPACE="/Production.Workspace"
LAKEHOUSE="DataLakehouse"
MODEL="SalesModel"
MODEL_PATH="./models/sales-model"

echo "Running data quality checks..."

# Check for null values in critical columns
null_count=$(fab table query "$WORKSPACE/$LAKEHOUSE.Lakehouse/Tables/FactSales" \
  --query "SELECT COUNT(*) as nulls FROM FactSales WHERE SalesAmount IS NULL" \
  --format json | jq -r '.[0].nulls')

if [ "$null_count" -gt 0 ]; then
    echo "✗ Data quality issue: $null_count null values in SalesAmount"
    exit 1
fi

# Check row count threshold
row_count=$(fab table query "$WORKSPACE/$LAKEHOUSE.Lakehouse/Tables/FactSales" \
  --query "SELECT COUNT(*) as cnt FROM FactSales" \
  --format json | jq -r '.[0].cnt')

if [ "$row_count" -lt 1000 ]; then
    echo "✗ Data quality issue: Only $row_count rows (expected > 1000)"
    exit 1
fi

echo "✓ Data quality checks passed"
echo "Deploying model..."

fab import "$MODEL_PATH" \
  "$WORKSPACE/$MODEL.SemanticModel" \
  --overwrite
```

## Error Handling Best Practices

### Robust Error Handling Template

```bash
#!/bin/bash
# robust_deploy.sh

set -euo pipefail  # Exit on error, undefined variable, pipe failure

# Logging function
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}

# Error handler
error_exit() {
    log "ERROR: $1"
    exit 1
}

# Cleanup function
cleanup() {
    if [ -d "$TEMP_DIR" ]; then
        rm -rf "$TEMP_DIR"
    fi
}

trap cleanup EXIT  # Always cleanup on exit

# Main logic
TEMP_DIR=$(mktemp -d)
WORKSPACE="/Production.Workspace"
MODEL="SalesModel"

log "Starting deployment..."

# Check authentication
fab auth status > /dev/null || error_exit "Not authenticated to Fabric"

# Check workspace exists
fab desc "$WORKSPACE" > /dev/null || error_exit "Workspace not found"

# Deploy
log "Deploying model..."
fab import ./models/sales-model \
  "$WORKSPACE/$MODEL.SemanticModel" \
  --overwrite || error_exit "Deployment failed"

log "✓ Deployment successful"
```

## Scheduling and Orchestration

### Cron Job Example

```bash
# /etc/cron.d/fabric-backup
# Daily backup of all semantic models at 2 AM
0 2 * * * username /path/to/export_all_models.sh >> /var/log/fabric-backup.log 2>&1
```

### Airflow DAG Example

```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'data-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'fabric_model_deployment',
    default_args=default_args,
    schedule_interval='0 2 * * *',  # Daily at 2 AM
    catchup=False,
)

auth_task = BashOperator(
    task_id='authenticate',
    bash_command='fab auth login --service-principal --tenant "$TENANT" --client-id "$CLIENT" --client-secret "$SECRET"',
    dag=dag,
)

validate_task = BashOperator(
    task_id='validate_schema',
    bash_command='/path/to/validate_schemas.sh SalesModel DataLakehouse',
    dag=dag,
)

deploy_task = BashOperator(
    task_id='deploy_model',
    bash_command='fab import ./models/sales-model /Prod.Workspace/SalesModel.SemanticModel --overwrite',
    dag=dag,
)

auth_task >> validate_task >> deploy_task
```

## Monitoring and Alerting

### Health Check Script

```bash
#!/bin/bash
# health_check.sh

WORKSPACE="/Production.Workspace"
MODELS=("SalesModel" "CustomerModel" "InventoryModel")

FAILED=0

for model in "${MODELS[@]}"; do
    status=$(fab desc "$WORKSPACE/$model.SemanticModel" 2>&1)

    if [ $? -ne 0 ]; then
        echo "✗ $model is not accessible"
        FAILED=$((FAILED + 1))
    else
        echo "✓ $model is healthy"
    fi
done

if [ $FAILED -gt 0 ]; then
    echo "Health check failed: $FAILED model(s) not accessible"
    # Send alert (email, Slack, etc.)
    exit 1
fi

echo "All models healthy"
```

## Best Practices Summary

1. **Always use service principals for automation** - Never interactive auth in scripts
2. **Implement proper error handling** - Use `set -euo pipefail` and trap cleanup
3. **Log everything** - Timestamps and structured logging for troubleshooting
4. **Validate before deploying** - Schema checks, data quality checks
5. **Backup before changes** - Enable rollback capability
6. **Use version control** - Tag deployments, track changes
7. **Secure credentials** - Environment variables or secret managers, never hardcode
8. **Test in dev first** - Always validate automation in non-production
9. **Monitor deployments** - Health checks and alerts
10. **Document your pipelines** - README with setup and troubleshooting steps

## Additional Resources

- Fabric REST API documentation: https://learn.microsoft.com/rest/api/fabric/
- CI/CD best practices: https://learn.microsoft.com/power-bi/developer/projects/projects-git
- Service principal setup: https://learn.microsoft.com/fabric/admin/metadata-scanning-setup
