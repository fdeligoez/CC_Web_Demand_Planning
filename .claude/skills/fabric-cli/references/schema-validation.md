# Schema Validation Reference

Detailed patterns and workflows for validating semantic model schemas against Microsoft Fabric lakehouse sources.

## Overview

Schema mismatches between semantic models and their lakehouse sources are a common cause of refresh failures in production. Proactive validation during development prevents these issues.

## Common Schema Mismatch Scenarios

### 1. Column Name Changes

**Scenario:** Lakehouse table column renamed, but semantic model still references old name.

**Detection:**
```bash
# Export semantic model
fab export /Dev.Workspace/SalesModel.SemanticModel ./sales-tmdl --format tmdl

# Check lakehouse table schema
fab table schema /Dev.Workspace/SalesLakehouse.Lakehouse/Tables/FactSales

# Compare column names in ./sales-tmdl/tables/FactSales.tmdl
```

**Resolution:**
1. Edit `./sales-tmdl/tables/FactSales.tmdl`
2. Update column references (sourceColumn property)
3. Update any measures/calculated columns using the old name
4. Re-import: `fab import ./sales-tmdl /Dev.Workspace/SalesModel.SemanticModel --overwrite`

### 2. Data Type Mismatches

**Scenario:** Lakehouse column type changed (e.g., `int` → `bigint`, `string` → `date`).

**Detection Pattern:**

Lakehouse schema shows:
```
CustomerID: bigint
OrderDate: date
```

TMDL file shows:
```
column CustomerID
  dataType: int64
  sourceColumn: CustomerID

column OrderDate
  dataType: string
  sourceColumn: OrderDate
```

**Resolution:**
1. Update `dataType` in TMDL to match lakehouse
2. For semantic changes (string → date), also update `formatString`
3. Check all calculations using the column for compatibility
4. Re-import model

### 3. Missing Columns

**Scenario:** Semantic model references columns that no longer exist in lakehouse.

**Detection:**
```bash
# List current lakehouse columns
fab table schema /Workspace/Lakehouse.Lakehouse/Tables/TableName | grep "column:"

# Compare with TMDL table definition
cat ./tmdl-export/tables/TableName.tmdl | grep "column "
```

**Resolution:**
- Remove column from TMDL if no longer needed
- Update source query if column moved to different table
- Add new column in lakehouse if accidentally deleted
- Update DAX expressions removing references to deleted column

### 4. New Columns in Lakehouse

**Scenario:** Lakehouse table has new columns that should be added to semantic model.

**Detection:**
Compare lakehouse schema output with TMDL file columns list.

**Resolution:**
1. Add new column definition to TMDL:
```
column NewColumn
  dataType: <type>
  sourceColumn: NewColumn
  summarizeBy: <none|sum|average|etc>
```
2. Set appropriate properties (isHidden, formatString, etc.)
3. Re-import model

### 5. Partition Column Changes

**Scenario:** Lakehouse partition strategy changed, but semantic model partition definitions outdated.

**Detection:**
```bash
# Check current lakehouse partitioning
fab ls /Workspace/Lakehouse.Lakehouse/Tables/PartitionedTable

# Review partition definitions in TMDL
cat ./tmdl-export/tables/PartitionedTable.tmdl | grep -A5 "partition"
```

**Resolution:**
1. Update partition expressions in TMDL
2. Ensure partition column exists and has correct type
3. Verify partition filter expressions are valid
4. Test refresh after re-import

## Validation Workflow Templates

### Pre-Deployment Validation

Use before promoting semantic model from dev → staging → prod:

```bash
#!/bin/bash
# validate-before-deploy.sh

MODEL_NAME="SalesModel"
WORKSPACE="/Production.Workspace"
LAKEHOUSE="$WORKSPACE/DataLakehouse.Lakehouse"

echo "Exporting current model..."
fab export "$WORKSPACE/$MODEL_NAME.SemanticModel" ./validation-export --format tmdl

echo "Checking table schemas..."
for table_file in ./validation-export/tables/*.tmdl; do
    table_name=$(basename "$table_file" .tmdl)
    echo "Validating $table_name..."

    # Get lakehouse schema
    fab table schema "$LAKEHOUSE/Tables/$table_name" > "./lakehouse-$table_name.schema"

    # Extract columns from TMDL
    grep "sourceColumn:" "$table_file" | sed 's/.*sourceColumn: //' > "./tmdl-$table_name.columns"

    # Manual comparison step
    echo "Compare lakehouse-$table_name.schema with tmdl-$table_name.columns"
done

echo "Validation artifacts created. Review comparison files."
```

### Automated Schema Comparison

For programmatic validation (requires Python):

```python
# See scripts/validate_schema.py for full implementation
```

### Post-Pipeline Validation

After data pipeline runs that modify lakehouse schemas:

```bash
#!/bin/bash
# post-pipeline-check.sh

WORKSPACE="/Dev.Workspace"
MODEL="TransformedDataModel"
LAKEHOUSE="TransformationLakehouse"

echo "Pipeline completed. Checking for schema drift..."

# Export current model
fab export "$WORKSPACE/$MODEL.SemanticModel" ./drift-check --format tmdl

# Check each table
for table in FactSales DimProduct DimCustomer; do
    echo "Checking $table..."
    fab table schema "$WORKSPACE/$LAKEHOUSE.Lakehouse/Tables/$table" | \
        grep -E "column|type" > "./current-$table.schema"

    # Compare with TMDL (manual or scripted)
    echo "Schema extracted to current-$table.schema"
done

echo "Review schema files for drift"
```

## Troubleshooting Failed Refreshes

### Symptoms of Schema Issues

**Error messages indicating schema problems:**
- "Column 'X' not found in table 'Y'"
- "Data type mismatch for column 'Z'"
- "Cannot convert value of type A to type B"
- "Expression.Error: The column 'X' was not found"

### Diagnostic Steps

1. **Check refresh error details:**
```bash
fab jobs /Workspace.Workspace --status Failed | tail -1
```

2. **Export current model:**
```bash
fab export /Workspace/FailingModel.SemanticModel ./diagnosis --format tmdl
```

3. **Identify failing table from error message**

4. **Compare schemas:**
```bash
# Lakehouse current schema
fab table schema /Workspace/Lakehouse.Lakehouse/Tables/FailingTable

# TMDL table definition
cat ./diagnosis/tables/FailingTable.tmdl
```

5. **Locate specific column issue in error message**

6. **Fix TMDL and re-import:**
```bash
# Edit the file
vim ./diagnosis/tables/FailingTable.tmdl

# Re-import
fab import ./diagnosis /Workspace/FailingModel.SemanticModel --overwrite
```

7. **Verify refresh succeeds:**
```bash
# Trigger refresh through Fabric portal or API
# Monitor job status
fab jobs /Workspace.Workspace
```

## Best Practices

### Development Workflow

1. **Version control TMDL exports** - Track semantic model changes in git
2. **Schema validation in CI/CD** - Automate validation before deployment
3. **Align change cycles** - Coordinate lakehouse schema changes with model updates
4. **Test in dev workspace first** - Never test schema changes in production
5. **Document schema contracts** - Maintain documentation of expected schemas

### Prevention Strategies

1. **Establish schema change process:**
   - Data engineers notify BI developers of schema changes
   - Both teams review impact on semantic models
   - Changes deployed and validated in dev environment
   - Staged promotion through environments

2. **Use defensive modeling patterns:**
   - Reference only necessary columns
   - Handle nulls gracefully in DAX
   - Use try/catch patterns in M queries
   - Document column dependencies

3. **Automated monitoring:**
   - Schedule periodic schema validation
   - Alert on schema drift detection
   - Log refresh failures for analysis

4. **Communication protocols:**
   - Shared schema documentation
   - Change notification system
   - Regular sync meetings between data and BI teams

## Validation Checklist

Before deploying semantic model updates:

- [ ] Export current model as TMDL
- [ ] For each table source:
  - [ ] Compare column names (TMDL vs lakehouse)
  - [ ] Compare data types
  - [ ] Verify partition columns exist
  - [ ] Check for new columns to add
  - [ ] Confirm removed columns aren't referenced
- [ ] Review DAX measures for impacted calculations
- [ ] Test refresh in development workspace
- [ ] Verify relationships still valid
- [ ] Check calculated columns/tables for errors
- [ ] Document changes in git commit message
- [ ] Update semantic model documentation

## Additional Resources

- Official Fabric CLI table commands: https://microsoft.github.io/fabric-cli/commands/table/
- TMDL format specification: https://learn.microsoft.com/power-bi/developer/tmdl/tmdl-overview
- Semantic model refresh troubleshooting: https://learn.microsoft.com/power-bi/connect-data/refresh-troubleshooting-refresh-scenarios
