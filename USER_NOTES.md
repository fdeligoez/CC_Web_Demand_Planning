# Claude Code User Notes

Quick reference for Claude Code setup, commands, and workflows.

## MCP (Model Context Protocol) Setup

### Adding MCPs from Claude Desktop
**Important:** MCPs need to be initiated in the working directory where you want to use them.

```bash
# Navigate to your project directory first
cd /path/to/your/project

# Add MCP from Claude Desktop configuration
claude mcp add-from-claude-desktop
```

**Note:** This command imports MCP servers configured in your Claude Desktop app into the current Claude Code session.

### Common MCP Use Cases
- Database connections
- API integrations  
- Custom tool extensions
- File system operations
- External service integrations

---

## Claude Code Quick Commands

### Essential Commands
```bash
# Get help
/help

# Manage permissions
/permissions

# Clear screen
/clear

# Resume previous session
claude --resume

# Start in specific directory
claude /path/to/project
```

### Custom Slash Commands (Project-Specific)
```bash
# Debug data quality issues
/project:debug-data-quality filename.csv

# Optimize DAX measures
/project:optimize-dax-measure "measure name"

# Analyze notebook performance
/project:analyze-notebook-performance notebook.ipynb

# Review SQL queries
/project:review-sql-query "SELECT * FROM table"

# Create semantic model
/project:create-semantic-model dataset_name

# Fix GitHub issues
/project:fix-github-issue issue_number
```

---

## File Locations

### Global Configuration
- **Global CLAUDE.md:** `~/.claude/CLAUDE.md`
- **Global settings:** `~/.claude.json` or `~/.claude/settings.json`
- **Global commands:** `~/.claude/commands/`

### Project-Specific
- **Project CLAUDE.md:** `./CLAUDE.md`
- **Project settings:** `./.claude/settings.json`
- **Project commands:** `./.claude/commands/`

---

## Template Usage Workflow

### Starting New Project
1. Copy template directory
2. Replace `[PROJECT_NAME]` placeholders
3. Customize CLAUDE.md for project needs
4. Configure .claude/settings.json
5. Initialize git repository
6. Set up MCPs if needed: `claude mcp add-from-claude-desktop`

### Daily Workflow
1. Navigate to project: `cd /path/to/project`
2. Start Claude Code: `claude`
3. Use slash commands for common tasks
4. Leverage MCPs for integrations

---

## Data Engineering Specific Notes

### Microsoft Fabric Workflow
- Use PySpark notebooks for data processing
- Apply medallion architecture (Bronze → Silver → Gold)
- Follow star schema design for Power BI
- Optimize for Delta Lake and Fabric performance

### Power BI Development
- Create semantic models with proper relationships
- Use DAX optimization techniques
- Implement row-level security where needed
- Test performance with large datasets

### Code Standards Reminders
- **Use comments sparingly** - only comment complex code
- Follow clean, modular code principles
- Prioritize performance optimization
- Apply data governance best practices

---

## Troubleshooting Notes

### Common Issues
- **MCP not working:** Ensure you're in the correct directory when running `claude mcp add-from-claude-desktop`
- **Commands not found:** Check if `.claude/commands/` directory exists and contains .md files
- **Permissions issues:** Run `/permissions` to adjust tool access
- **Settings not applied:** Verify `.claude/settings.json` syntax

### Performance Tips
- Use caching for data loading in notebooks
- Partition large datasets appropriately
- Optimize DAX measures with variables
- Use efficient PySpark transformations

---

## Personal Preferences

### Development Environment
- **Primary IDE:** VS Code with Claude Code integration
- **Data Platform:** Microsoft Fabric
- **Version Control:** Git with GitHub CLI
- **Documentation:** Markdown files in project repos

### Technology Stack Preferences
- **Data Processing:** PySpark, SQL, Delta Lake
- **Visualization:** Power BI, Plotly
- **Web Apps:** Streamlit for prototyping
- **Testing:** pytest for Python projects

---

## Quick Reference Links

### Documentation
- [Claude Code Docs](https://docs.anthropic.com/en/docs/claude-code)
- [Microsoft Fabric Docs](https://docs.microsoft.com/fabric/)
- [Power BI Docs](https://docs.microsoft.com/power-bi/)
- [PySpark Docs](https://spark.apache.org/docs/latest/api/python/)

### Internal Resources
- **Template Location:** `/Users/fatihdeligoez/Documents/CC_setup/`
- **Global CLAUDE.md:** `/Users/fatihdeligoez/CLAUDE.md`
- **Projects Directory:** `/Users/fatihdeligoez/Documents/`

---

**Last Updated:** August 2025
**Template Version:** 1.0

---

## Notes Section (Personal Additions)

*Add your personal notes, discoveries, and tips here:*

- 
- 
- 