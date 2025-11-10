---
name: fabric-cli
description: Use this agent when the user needs to interact with Microsoft Fabric workspaces, semantic models, reports, or other Fabric items through the CLI. This includes tasks like navigating workspaces and listing items, exporting or importing semantic models/reports/other Fabric artifacts, validating semantic model schemas against lakehouse sources, troubleshooting schema mismatch errors proactively, checking item properties or existence, managing workspace items (copy, move, delete), opening items in browser, querying item metadata, and performing authentication operations.
license: Complete terms in LICENSE.txt
---

# Fabric CLI

Execute Microsoft Fabric operations through the command-line interface (`fab`). This skill provides guidance for managing Fabric workspaces, items (lakehouses, warehouses, notebooks, semantic models, reports), and data operations using the installed Fabric CLI.

## When to Use This Skill

Trigger this skill when users request:

- **Navigation & Exploration**: List workspaces, browse items, check current location
- **Item Management**: Create, copy, move, delete, or open Fabric items
- **Data Operations**: Export/import semantic models (TMDL/PBIX), manage lakehouses, handle notebooks
- **Schema Validation**: Compare semantic model schemas with lakehouse tables, identify mismatches
- **Authentication**: Login, logout, check authentication status
- **Metadata Operations**: Query item properties, descriptions, job status
- **Troubleshooting**: Diagnose connection issues, validate configurations

**Examples of trigger phrases:**
- "Export the sales semantic model as TMDL"
- "List all items in the Production workspace"
- "Validate the schema for my semantic model against the lakehouse"
- "Import this PBIX file to the Development workspace"
- "Check if I'm still logged into Fabric"
- "Copy this notebook to another workspace"

## Core Fabric CLI Concepts

### Hierarchical Structure

Fabric CLI mirrors a filesystem hierarchy:

```
Tenant (root)
└── Workspaces (like user directories)
    ├── Folders (organizational units)
    ├── Items (lakehouses, warehouses, notebooks, semantic models, reports)
    └── Virtual Containers (.sparkpools, .managedidentities, etc.)
```

**Path Examples:**
- Workspace: `/Analytics.Workspace`
- Item: `/Analytics.Workspace/SalesModel.SemanticModel`
- OneLake file: `/Analytics.Workspace/DataLakehouse.Lakehouse/Files/sales/data.parquet`

### Item Types

Common Fabric item types (case-sensitive):
- `Lakehouse`, `Warehouse`, `SQLEndpoint`
- `SemanticModel` (Power BI datasets), `Report`
- `Notebook`, `SparkJobDefinition`
- `DataPipeline`, `Dataflow`, `DataflowGen2`
- `MLModel`, `MLExperiment`
- `Dashboard`, `PaginatedReport`

## Authentication

### Check Current Status

```bash
fab auth status
```

### Interactive Login

```bash
fab auth login
```

Opens browser for user authentication. Required before any workspace operations.

### Logout

```bash
fab auth logout
```

### Service Principal (Automation)

```bash
fab auth login --service-principal \
  --tenant <tenant-id> \
  --client-id <client-id> \
  --client-secret <secret>
```

## Navigation & Exploration

### List Workspaces

```bash
# List all accessible workspaces
fab ls

# Detailed listing with metadata
fab ls -l

# Filter by name pattern
fab ls *Analytics*
```

### Navigate to Workspace

```bash
# Change to specific workspace
fab cd /ProductionWorkspace.Workspace

# Verify current location
fab pwd
```

### List Items in Workspace

```bash
# List all items in current workspace
fab ls

# List specific item type
fab ls *.SemanticModel

# List with details (size, modified date)
fab ls -l

# Recursive listing
fab ls -R
```

### Get Item Details

```bash
# Show item properties
fab desc /Analytics.Workspace/SalesModel.SemanticModel

# Show workspace properties
fab desc /Analytics.Workspace
```

## Item Management

### Export Semantic Models

**Export as TMDL (recommended for version control):**

```bash
# Export to current directory
fab export /Analytics.Workspace/SalesModel.SemanticModel ./output-folder

# Export with specific format
fab export /Analytics.Workspace/SalesModel.SemanticModel ./output-folder --format tmdl
```

**Export as PBIX:**

```bash
fab export /Analytics.Workspace/SalesModel.SemanticModel ./SalesModel.pbix --format pbix
```

### Import Semantic Models

**Import TMDL:**

```bash
# Import from TMDL folder structure
fab import ./tmdl-folder /TargetWorkspace.Workspace/NewModel.SemanticModel

# Overwrite existing model
fab import ./tmdl-folder /TargetWorkspace.Workspace/ExistingModel.SemanticModel --overwrite
```

**Import PBIX:**

```bash
fab import ./model.pbix /TargetWorkspace.Workspace/ImportedModel.SemanticModel
```

### Copy Items

```bash
# Copy within same workspace
fab cp /Workspace1.Workspace/Report1.Report /Workspace1.Workspace/Report1_Copy.Report

# Copy to different workspace
fab cp /Workspace1.Workspace/Report1.Report /Workspace2.Workspace/Report1.Report
```

### Move Items

```bash
fab mv /Workspace1.Workspace/OldName.Report /Workspace1.Workspace/NewName.Report
```

### Delete Items

```bash
# Delete single item
fab rm /Workspace1.Workspace/OldReport.Report

# Delete multiple items (use with caution)
fab rm /Workspace1.Workspace/*.Report
```

### Create Folders

```bash
# Create organizational folder in workspace
fab mkdir /Analytics.Workspace/Reports
```

### Open in Browser

```bash
# Open workspace in Fabric portal
fab open /Analytics.Workspace

# Open specific item
fab open /Analytics.Workspace/SalesReport.Report
```

## Schema Validation Workflow

One of the most valuable use cases is validating semantic model schemas against lakehouse tables to prevent deployment failures.

### Validation Process

1. **Export semantic model as TMDL:**

```bash
fab export /Dev.Workspace/SalesModel.SemanticModel ./sales-tmdl --format tmdl
```

2. **Review table definitions** in `./sales-tmdl/tables/` directory

3. **Compare with lakehouse schema:**

```bash
# List tables in lakehouse
fab ls /Dev.Workspace/SalesLakehouse.Lakehouse/Tables

# Get table schema details
fab table schema /Dev.Workspace/SalesLakehouse.Lakehouse/Tables/FactSales
```

4. **Identify mismatches** by comparing:
   - Column names
   - Data types
   - Partitioning columns
   - Missing/extra columns

5. **Update TMDL files** to match lakehouse schema

6. **Re-import corrected model:**

```bash
fab import ./sales-tmdl /Dev.Workspace/SalesModel.SemanticModel --overwrite
```

See `references/schema-validation.md` for detailed troubleshooting patterns.

## Data Operations

### Lakehouse Tables

```bash
# List tables in lakehouse
fab ls /Workspace.Workspace/MyLakehouse.Lakehouse/Tables

# Get table schema
fab table schema /Workspace.Workspace/MyLakehouse.Lakehouse/Tables/DimCustomer

# Query table data (first 10 rows)
fab table query /Workspace.Workspace/MyLakehouse.Lakehouse/Tables/DimCustomer --limit 10
```

### OneLake Files

```bash
# List files in lakehouse
fab ls /Workspace.Workspace/MyLakehouse.Lakehouse/Files

# Upload file to OneLake
fab cp ./local-file.parquet /Workspace.Workspace/MyLakehouse.Lakehouse/Files/data/

# Download file from OneLake
fab cp /Workspace.Workspace/MyLakehouse.Lakehouse/Files/data/file.parquet ./local-file.parquet
```

### Notebooks

```bash
# Export notebook
fab export /Workspace.Workspace/ETL_Notebook.Notebook ./notebooks/

# Import notebook
fab import ./notebooks/ETL_Notebook.Notebook /Workspace.Workspace/ETL_Notebook.Notebook
```

## Jobs & Monitoring

### List Jobs

```bash
# Show recent jobs in workspace
fab jobs /Analytics.Workspace

# Show jobs with specific status
fab jobs /Analytics.Workspace --status Running
```

### Job Details

```bash
fab jobs /Analytics.Workspace/<job-id>
```

## Advanced Operations

### API Access

```bash
# Direct REST API calls with authentication
fab api GET "https://api.fabric.microsoft.com/v1/workspaces"

# POST with JSON body
fab api POST "https://api.fabric.microsoft.com/v1/workspaces/<id>/items" \
  --body '{"displayName":"NewItem","type":"Lakehouse"}'
```

### Configuration

```bash
# Show current configuration
fab config list

# Set configuration value
fab config set <key> <value>

# Common configs: default workspace, output format, timeout
fab config set default-workspace /Analytics.Workspace
```

## Best Practices

### Error Handling

Always check command output for errors before proceeding with dependent operations:

```bash
# Good practice: capture and check status
fab export /Workspace/Model.SemanticModel ./output
if [ $? -eq 0 ]; then
    echo "Export successful"
else
    echo "Export failed - check permissions and item path"
fi
```

### Path Quoting

Use quotes for paths with spaces:

```bash
fab cd "/My Analytics Workspace.Workspace"
```

### Batch Operations

Use scripting for repetitive tasks:

```bash
# Export all semantic models from workspace
for model in $(fab ls /Workspace.Workspace/*.SemanticModel --format json | jq -r '.[].displayName'); do
    fab export "/Workspace.Workspace/$model.SemanticModel" "./exports/$model"
done
```

### Version Control

When exporting TMDL for version control:

1. Export to dedicated folder structure
2. Review changes with `git diff` before committing
3. Use meaningful commit messages referencing Fabric item changes
4. Test imports in development workspace before production

### Performance

- Use `--format json` for programmatic parsing
- Limit recursive listings (`-R`) to necessary directories
- Cache workspace lists locally when doing multiple operations

## Common Troubleshooting

### Authentication Issues

**Problem:** "Unauthorized" or "Authentication failed"

**Solution:**
```bash
fab auth status  # Check current status
fab auth logout  # Clear cached credentials
fab auth login   # Re-authenticate
```

### Item Not Found

**Problem:** "Item does not exist"

**Solution:**
- Verify exact path with `fab ls`
- Check item type suffix (e.g., `.SemanticModel`)
- Confirm workspace access permissions
- Use `fab desc` to check item existence

### Export/Import Failures

**Problem:** Export or import fails with schema errors

**Solution:**
1. Check item permissions (Build/Write required)
2. Verify destination workspace capacity is running
3. For semantic models, validate schema compatibility (see `references/schema-validation.md`)
4. Check disk space for exports

### Slow Performance

**Problem:** Commands taking too long

**Solution:**
- Avoid listing large directories recursively
- Use specific item paths instead of wildcards
- Check network connectivity
- Consider service principal for automation (faster than interactive)

## Reference Materials

For detailed guidance on specific workflows:

- `references/schema-validation.md` - Comprehensive schema validation patterns
- `references/automation-patterns.md` - CI/CD and scripting examples
- `references/troubleshooting.md` - Extended troubleshooting scenarios

For command reference and API details:
- Official documentation: https://microsoft.github.io/fabric-cli/
- Command reference: https://microsoft.github.io/fabric-cli/commands/
- GitHub repository: https://github.com/microsoft/fabric-cli

## Utility Scripts

The `scripts/` directory contains helper utilities:

- `scripts/export_all_models.sh` - Batch export all semantic models from workspace
- `scripts/validate_schema.py` - Automated schema comparison tool
- `scripts/sync_environments.sh` - Sync items between dev/staging/prod workspaces

Execute scripts as needed for common workflows. Review script contents before execution to understand their actions.
