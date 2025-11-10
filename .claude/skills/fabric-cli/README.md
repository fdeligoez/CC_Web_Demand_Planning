# Fabric CLI Skill

A comprehensive Claude Code skill for interacting with Microsoft Fabric workspaces and resources through the Fabric CLI.

## Overview

This skill enables Claude Code to perform Microsoft Fabric operations via the command-line interface, including workspace navigation, item management (semantic models, reports, notebooks, lakehouses), schema validation, and automation workflows.

## Prerequisites

- **Fabric CLI installed**: `pip install ms-fabric-cli`
- **Authentication**: `fab auth login` (interactive) or service principal for automation
- **Permissions**: Appropriate workspace access (Admin, Member, or Contributor)

## What This Skill Provides

### 1. Comprehensive CLI Guidance (`SKILL.md`)

- Core Fabric CLI concepts and hierarchical structure
- Authentication methods (interactive, service principal, managed identity)
- Navigation and exploration commands
- Item management operations (export, import, copy, move, delete)
- Schema validation workflows for semantic models
- Data operations (lakehouse tables, OneLake files, notebooks)
- Best practices and troubleshooting

### 2. Reference Documentation (`references/`)

- **`schema-validation.md`**: Detailed patterns for validating semantic model schemas against lakehouse sources, including common mismatch scenarios, resolution steps, and validation workflows
- **`automation-patterns.md`**: CI/CD pipeline examples, automation scripts, and deployment patterns for GitHub Actions, Azure DevOps, Airflow, and more
- **`troubleshooting.md`**: Comprehensive troubleshooting guide for authentication, paths, exports/imports, performance, and CLI issues

### 3. Utility Scripts (`scripts/`)

- **`export_all_models.sh`**: Batch export all semantic models from a workspace for backup or version control
- **`validate_schema.py`**: Python tool for automated schema comparison between semantic models and lakehouse tables
- **`sync_environments.sh`**: Synchronize items between workspaces (dev → staging → prod) with backup and dry-run options

## Quick Start

### Using the Skill

The skill is automatically triggered when you request Fabric-related operations:

**Examples:**
- "Export the SalesModel semantic model as TMDL"
- "List all items in the Production workspace"
- "Validate the schema for CustomerModel against the DataLakehouse"
- "Copy this notebook to the Staging workspace"
- "Check if I'm authenticated to Fabric"

### Manual Script Usage

#### Export All Models

```bash
# Export all semantic models from a workspace
.claude/skills/fabric-cli/scripts/export_all_models.sh /Production.Workspace

# Export to specific directory
.claude/skills/fabric-cli/scripts/export_all_models.sh /Analytics.Workspace ./backups/analytics
```

#### Validate Schema

```bash
# Validate semantic model against lakehouse
.claude/skills/fabric-cli/scripts/validate_schema.py /Dev.Workspace SalesModel DataLakehouse

# With verbose output
.claude/skills/fabric-cli/scripts/validate_schema.py /Dev.Workspace SalesModel DataLakehouse --verbose
```

#### Sync Environments

```bash
# Sync all reports from dev to staging
.claude/skills/fabric-cli/scripts/sync_environments.sh \
  --source /Dev.Workspace \
  --target /Staging.Workspace \
  --type Report

# Sync specific items with backup
.claude/skills/fabric-cli/scripts/sync_environments.sh \
  --source /Staging.Workspace \
  --target /Prod.Workspace \
  --type SemanticModel \
  --items "SalesModel,CustomerModel" \
  --backup

# Dry run to preview changes
.claude/skills/fabric-cli/scripts/sync_environments.sh \
  --source /Dev.Workspace \
  --target /Staging.Workspace \
  --type Notebook \
  --dry-run
```

## Common Use Cases

### 1. Version Control for Semantic Models

Export models as TMDL and commit to git:

```bash
# Export model
fab export /Dev.Workspace/SalesModel.SemanticModel ./models/sales-model --format tmdl

# Review changes
git diff models/sales-model

# Commit
git add models/sales-model
git commit -m "Update sales model: add new product dimension"
```

### 2. Schema Validation Before Deployment

Prevent refresh failures by validating schemas:

```bash
# Automated validation
.claude/skills/fabric-cli/scripts/validate_schema.py \
  /Staging.Workspace \
  SalesModel \
  StagingLakehouse

# If validation passes, deploy
fab import ./models/sales-model /Production.Workspace/SalesModel.SemanticModel --overwrite
```

### 3. Environment Promotion

Promote validated changes through environments:

```bash
# Dev → Staging
.claude/skills/fabric-cli/scripts/sync_environments.sh \
  --source /Dev.Workspace \
  --target /Staging.Workspace \
  --type SemanticModel \
  --backup

# Test in staging, then Staging → Prod
.claude/skills/fabric-cli/scripts/sync_environments.sh \
  --source /Staging.Workspace \
  --target /Prod.Workspace \
  --type SemanticModel \
  --backup
```

### 4. Disaster Recovery Backups

Regular backups of all semantic models:

```bash
# Daily backup (add to cron)
.claude/skills/fabric-cli/scripts/export_all_models.sh /Production.Workspace ./backups/prod

# Weekly backup of all workspaces
for ws in "Production" "Staging" "Analytics"; do
  .claude/skills/fabric-cli/scripts/export_all_models.sh "/${ws}.Workspace" "./backups/${ws}"
done
```

### 5. CI/CD Integration

Integrate with GitHub Actions or Azure DevOps:

```yaml
# GitHub Actions example
- name: Validate Schema
  run: |
    .claude/skills/fabric-cli/scripts/validate_schema.py \
      /Production.Workspace \
      SalesModel \
      ProductionLakehouse

- name: Deploy Model
  if: success()
  run: |
    fab import ./models/sales-model \
      /Production.Workspace/SalesModel.SemanticModel \
      --overwrite
```

## Key Features

### Schema Validation

Proactively identify schema mismatches:
- Column name changes
- Data type mismatches
- Missing or new columns
- Partition column changes

Prevents costly refresh failures in production.

### Automation Support

- Service principal authentication for headless operation
- Batch operations for multiple items
- Retry logic and error handling
- Dry-run mode for safe testing
- Backup capabilities before modifications

### Comprehensive Guidance

- Step-by-step workflows for common tasks
- Troubleshooting for authentication, permissions, performance issues
- Best practices for version control, deployment, and monitoring
- CI/CD pipeline examples and patterns

## File Structure

```
fabric-cli/
├── SKILL.md                          # Main skill instructions
├── LICENSE.txt                       # MIT License
├── README.md                         # This file
├── references/                       # Reference documentation
│   ├── schema-validation.md          # Schema validation patterns
│   ├── automation-patterns.md        # CI/CD and automation examples
│   └── troubleshooting.md            # Troubleshooting guide
└── scripts/                          # Utility scripts
    ├── export_all_models.sh          # Batch export semantic models
    ├── validate_schema.py            # Schema validation tool
    └── sync_environments.sh          # Environment synchronization
```

## Requirements

### System

- Python 3.10, 3.11, or 3.12
- Fabric CLI: `pip install ms-fabric-cli`
- For Python scripts: Standard library (no additional packages)
- For bash scripts: Standard Unix utilities (jq recommended for JSON parsing)

### Fabric Access

- Microsoft Fabric account with active capacity
- Workspace access:
  - **Read operations**: Viewer or higher
  - **Write operations**: Contributor or higher
  - **Admin operations**: Admin role
- Service principal setup (for automation):
  - Registered app in Azure AD (Entra ID)
  - Client secret or certificate
  - Granted workspace permissions

## Troubleshooting

### Common Issues

**Authentication fails:**
```bash
fab auth logout
fab auth login
```

**Item not found:**
```bash
# Verify exact path
fab ls /Workspace.Workspace
fab ls /Workspace.Workspace/*SearchTerm*
```

**Export/import timeout:**
```bash
fab config set timeout 600  # Increase to 10 minutes
```

**Schema validation errors:**
See `references/schema-validation.md` for detailed resolution steps.

### Getting Help

- Built-in help: `fab --help` or `fab <command> --help`
- Skill reference docs in `references/` directory
- Official Fabric CLI docs: https://microsoft.github.io/fabric-cli/
- GitHub: https://github.com/microsoft/fabric-cli

## Best Practices

1. **Always test in dev first** - Validate changes in development workspace before production
2. **Use TMDL for version control** - Export semantic models as TMDL (not PBIX) for git
3. **Validate schemas before deployment** - Run validation script to prevent refresh failures
4. **Backup before modifications** - Use `--backup` flag when syncing to production
5. **Use service principals for automation** - Never use interactive auth in CI/CD
6. **Implement proper error handling** - Add retry logic for transient failures
7. **Monitor after changes** - Check item status and refresh success after deployment
8. **Document your workflows** - Maintain runbooks for team consistency

## Contributing

To enhance this skill:

1. Update `SKILL.md` with new patterns or guidance
2. Add reference documentation for new scenarios in `references/`
3. Create utility scripts for common workflows in `scripts/`
4. Test thoroughly with various workspace configurations
5. Document script usage and examples

## License

MIT License - See LICENSE.txt for complete terms.

## Version

**Version:** 1.0.0
**Last Updated:** January 2025
**Compatible with:** Fabric CLI 1.1.0+

## Additional Resources

- **Official Documentation**: https://microsoft.github.io/fabric-cli/
- **Command Reference**: https://microsoft.github.io/fabric-cli/commands/
- **GitHub Repository**: https://github.com/microsoft/fabric-cli
- **Fabric Community**: https://community.fabric.microsoft.com/
- **Microsoft Learn**: https://learn.microsoft.com/fabric/

---

**Questions or Issues?**

Ask Claude Code directly, consult the reference documentation in `references/`, or check the official Fabric CLI documentation.
