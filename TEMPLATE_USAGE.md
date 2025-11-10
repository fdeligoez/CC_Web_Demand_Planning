# Claude Code Project Template Usage

This template provides a comprehensive starting point for Claude Code projects, incorporating best practices and your data engineering preferences.

## Quick Start

### 1. Copy Template to New Project
```bash
# Copy entire template directory to new project location
cp -r /path/to/CC_setup /path/to/new-project
cd /path/to/new-project

# Remove template-specific files
rm TEMPLATE_USAGE.md
```

### 2. Customize CLAUDE.md
1. **Replace Placeholders:**
   - `[PROJECT_NAME]` → Your actual project name
   - `[Data Pipeline/Web App/etc.]` → Your project type
   - `[Python/SQL/etc.]` → Your technology stack

2. **Update Commands:**
   - Fill in actual development commands
   - Add project-specific build/test commands
   - Update deployment instructions

3. **Remove Unused Sections:**
   - Remove sections not relevant to your project
   - Add project-specific sections as needed

### 3. Configure Settings
1. **Update `.claude/settings.json`:**
   - Modify `allowedTools` based on project needs
   - Update `projectSpecific` configuration
   - Adjust `permissions` for your environment

2. **Set Project-Specific Permissions:**
   - Run `/permissions` in Claude Code to customize tool access
   - Configure file/directory restrictions

### 4. Custom Slash Commands
The template includes custom slash commands in `.claude/commands/`:
- `/project:fix-github-issue` - Analyze and fix GitHub issues
- `/project:debug-data-quality` - Debug data quality issues
- `/project:optimize-dax-measure` - Optimize DAX measures for performance
- `/project:analyze-notebook-performance` - Analyze PySpark notebook performance
- `/project:create-semantic-model` - Create Power BI semantic models
- `/project:review-sql-query` - Review and optimize SQL queries

**Usage:** Type `/` in Claude Code to access these commands, then provide arguments as needed.
**Example:** `/project:debug-data-quality sales_data.csv` or `/project:optimize-dax-measure "Total Sales YTD"`

## Template Types

### Data Engineering Projects
**Best for:** ETL pipelines, data warehousing, Microsoft Fabric projects

**Key Features:**
- Medallion architecture (Bronze/Silver/Gold)
- PySpark and SQL standards
- Microsoft Fabric integration
- Power BI semantic model development

**Customization Steps:**
1. Update Fabric workspace configuration
2. Configure lakehouse/data warehouse connections
3. Set up pipeline orchestration commands
4. Define data validation strategies

### Web Application Projects
**Best for:** Streamlit apps, FastAPI services, dashboard applications

**Key Features:**
- Web framework standards
- API development patterns
- Frontend/backend separation
- Testing and deployment workflows

**Customization Steps:**
1. Choose web framework (Streamlit, FastAPI, Flask)
2. Configure database connections
3. Set up authentication/authorization
4. Define API testing strategies

### Power BI Projects
**Best for:** Business intelligence, reporting, data visualization

**Key Features:**
- Star schema modeling standards
- DAX best practices
- Semantic model development
- Report deployment workflows

**Customization Steps:**
1. Configure Power BI workspace
2. Set up data source connections
3. Define measure and calculation standards
4. Establish report governance

### General Purpose Projects
**Best for:** Mixed projects, prototyping, experimental work

**Key Features:**
- Flexible structure
- Multiple language support
- Modular configuration
- Extensible architecture

## Directory Structure Explained

```
CC_setup/                       # Template root
├── .claude/
│   └── settings.json          # Claude Code configuration
├── templates/                  # Project type templates
│   ├── data-engineering/      # Data engineering specific files
│   ├── web-app/              # Web application templates
│   ├── power-bi/             # Power BI project templates
│   └── general/              # General purpose templates
├── config/                   # Configuration files
├── docs/                     # Documentation
├── src/                      # Source code
├── tests/                    # Test files
├── data/                     # Data files (Fabric projects)
│   ├── bronze/              # Raw data layer
│   ├── silver/              # Cleaned data layer
│   └── gold/                # Business-ready data layer
├── notebooks/               # Jupyter notebooks
├── pipelines/               # Data pipelines
├── scripts/                 # Utility scripts
├── CLAUDE.md               # Main Claude Code instructions
└── TEMPLATE_USAGE.md       # This file
```

## Customization Checklist

### Essential Updates
- [ ] Replace all `[PLACEHOLDER]` values in CLAUDE.md
- [ ] Update project overview section
- [ ] Configure development setup commands
- [ ] Add project-specific testing commands
- [ ] Update build and deployment instructions
- [ ] Configure git workflow standards

### Optional Updates
- [ ] Modify directory structure for project needs
- [ ] Add project-specific troubleshooting guides
- [ ] Configure CI/CD pipeline templates
- [ ] Add team contact information
- [ ] Create project-specific documentation templates

### Technology-Specific Updates

**For Data Engineering Projects:**
- [ ] Configure Microsoft Fabric workspace details
- [ ] Set up lakehouse/data warehouse connections
- [ ] Define data pipeline orchestration
- [ ] Configure Power BI integration
- [ ] Set up data validation frameworks

**For Web Applications:**
- [ ] Choose and configure web framework
- [ ] Set up database connections
- [ ] Configure authentication system
- [ ] Define API testing strategies
- [ ] Set up deployment pipeline

**For Power BI Projects:**
- [ ] Configure Power BI workspace
- [ ] Set up semantic model standards
- [ ] Define DAX calculation guidelines
- [ ] Configure report deployment process
- [ ] Set up data refresh schedules

## Best Practices

### 1. Keep Template Updated
- Update CLAUDE.md as project evolves
- Maintain accurate command documentation
- Update troubleshooting guides based on experience

### 2. Version Control
- Initialize git repository after customization
- Add meaningful .gitignore file
- Use conventional commit messages

### 3. Documentation
- Keep documentation close to code
- Update CLAUDE.md for major changes
- Include setup instructions for team members

### 4. Testing
- Always include test commands in CLAUDE.md
- Document testing strategies
- Include data validation for data projects

### 5. Security
- Never commit secrets or credentials
- Use environment variables for sensitive data
- Configure proper file permissions

## Integration with Global CLAUDE.md

This template works alongside your global CLAUDE.md (`~/.claude/CLAUDE.md`) which contains your data engineering preferences. The project-specific CLAUDE.md extends and customizes these global settings.

**Global Settings Applied:**
- Data engineering role and context
- Microsoft Fabric/Power BI preferences
- Code style standards (comments sparingly)
- Python/PySpark/SQL guidelines

**Project Settings Override:**
- Specific technology stack
- Project-specific commands
- Custom architecture patterns
- Team-specific workflows

## Common Workflows

### Starting a New Data Engineering Project
1. Copy template
2. Configure Fabric workspace details
3. Set up data source connections
4. Define pipeline architecture
5. Configure Power BI integration
6. Start development with bronze layer

### Starting a New Web Application
1. Copy template
2. Choose web framework (Streamlit/FastAPI)
3. Configure database connections
4. Set up authentication
5. Define API structure
6. Start with basic app structure

### Starting a New Power BI Project
1. Copy template
2. Configure Power BI workspace
3. Define data model structure
4. Set up semantic model
5. Create initial reports
6. Configure deployment pipeline

## Troubleshooting

### Common Issues
1. **Permission Errors:** Check `.claude/settings.json` permissions
2. **Missing Commands:** Update CLAUDE.md with correct commands
3. **Path Issues:** Ensure correct absolute paths in configurations

### Getting Help
- Check project CLAUDE.md for specific guidance
- Review global CLAUDE.md for general preferences
- Use Claude Code `/help` command
- Report issues to template maintainer

---

**Template Version:** 1.0
**Compatible with:** Claude Code 1.x
**Last Updated:** August 2025