# Troubleshooting Reference

Comprehensive troubleshooting guide for common Microsoft Fabric CLI issues and error scenarios.

## Authentication Issues

### Error: "Authentication required" or "Unauthorized"

**Symptoms:**
```
Error: Authentication required. Please run 'fab auth login'
HTTP 401 Unauthorized
```

**Diagnosis:**
```bash
# Check authentication status
fab auth status
```

**Solutions:**

1. **Re-authenticate:**
```bash
fab auth logout
fab auth login
```

2. **Service principal not configured correctly:**
```bash
# Verify environment variables are set
echo $FABRIC_TENANT_ID
echo $FABRIC_CLIENT_ID

# Re-login with explicit parameters
fab auth login --service-principal \
  --tenant "$FABRIC_TENANT_ID" \
  --client-id "$FABRIC_CLIENT_ID" \
  --client-secret "$FABRIC_CLIENT_SECRET"
```

3. **Token expired (for long-running sessions):**
```bash
# Refresh authentication
fab auth login --refresh
```

### Error: "Access denied" or "Forbidden"

**Symptoms:**
```
HTTP 403 Forbidden
Error: You do not have permission to perform this action
```

**Causes:**
- User/service principal lacks workspace permissions
- Item-level permissions insufficient
- Capacity not assigned or not running

**Solutions:**

1. **Verify workspace access:**
   - Check Fabric portal workspace settings
   - Ensure user/SP has Admin, Member, or Contributor role
   - For service principals, verify app permissions granted in workspace

2. **Check item permissions:**
```bash
# List accessible items
fab ls /Workspace.Workspace

# If item not visible, permissions are insufficient
```

3. **Verify capacity status:**
   - Confirm workspace assigned to active capacity
   - Check capacity isn't paused
   - Ensure capacity has available resources

## Path and Item Issues

### Error: "Item not found" or "Path does not exist"

**Symptoms:**
```
Error: The specified item does not exist
Path '/Workspace/Item.Type' not found
```

**Diagnosis:**

1. **List workspace contents:**
```bash
fab ls /
fab ls /WorkspaceName.Workspace
```

2. **Check exact item name and type:**
```bash
# List with details
fab ls /Workspace.Workspace -l

# Search for item
fab ls /Workspace.Workspace/*PartialName*
```

**Common Causes:**

1. **Missing `.Workspace` suffix:**
   - ❌ `/MyWorkspace`
   - ✅ `/MyWorkspace.Workspace`

2. **Incorrect item type suffix:**
   - ❌ `/Workspace.Workspace/Model`
   - ✅ `/Workspace.Workspace/Model.SemanticModel`

3. **Case sensitivity:**
   - Names are case-sensitive
   - Verify exact capitalization

4. **Spaces in names:**
```bash
# Use quotes for spaces
fab cd "/My Workspace.Workspace"
fab desc "/My Workspace.Workspace/My Report.Report"
```

**Solutions:**

```bash
# Find item by partial name
fab ls /Workspace.Workspace | grep -i "searchterm"

# Get full path
fab ls /Workspace.Workspace/*SearchTerm* -l

# Use tab completion (if available in your shell)
fab cd /Work<TAB>
```

### Error: "Invalid path format"

**Symptoms:**
```
Error: Invalid path format
Path must start with '/'
```

**Solutions:**

1. **Use absolute paths:**
   - ❌ `Workspace.Workspace/Item.Type`
   - ✅ `/Workspace.Workspace/Item.Type`

2. **Verify path structure:**
```
/WorkspaceName.Workspace/ItemName.ItemType
```

## Export/Import Issues

### Error: Export fails with "Permission denied"

**Causes:**
- Insufficient read permissions on item
- Workspace access level too low
- Item type doesn't support export

**Solutions:**

1. **Verify permissions:**
```bash
# Try describing item first
fab desc /Workspace.Workspace/Item.Type

# Check if export is supported for item type
```

2. **Check local filesystem permissions:**
```bash
# Ensure write permissions for output directory
ls -la ./output-dir
mkdir -p ./output-dir && chmod 755 ./output-dir
```

### Error: Import fails with "Item already exists"

**Symptoms:**
```
Error: An item with this name already exists
Conflict: Item already exists in workspace
```

**Solutions:**

1. **Use overwrite flag:**
```bash
fab import ./source /Workspace.Workspace/Item.Type --overwrite
```

2. **Import with different name:**
```bash
fab import ./source /Workspace.Workspace/NewName.Type
```

3. **Delete existing item first (caution!):**
```bash
fab rm /Workspace.Workspace/Item.Type
fab import ./source /Workspace.Workspace/Item.Type
```

### Error: Import fails with schema errors

**Symptoms:**
```
Error: Schema validation failed
Column 'X' referenced but not found in source
Data type mismatch for column 'Y'
```

**Diagnosis:**

1. **For semantic models, validate schema:**
```bash
# Export current version to compare
fab export /Workspace.Workspace/Model.SemanticModel ./current

# Compare with import source
diff -r ./current ./import-source
```

2. **Check lakehouse source availability:**
```bash
# Verify lakehouse accessible
fab ls /Workspace.Workspace/Lakehouse.Lakehouse/Tables

# Check specific table schema
fab table schema /Workspace.Workspace/Lakehouse.Lakehouse/Tables/TableName
```

**Solutions:**

See `schema-validation.md` for detailed resolution steps.

### Error: Export/import times out

**Symptoms:**
```
Error: Operation timed out
Connection reset by peer
```

**Causes:**
- Large item size
- Network instability
- Service throttling

**Solutions:**

1. **Increase timeout:**
```bash
fab config set timeout 600  # 10 minutes
```

2. **Retry with exponential backoff:**
```bash
#!/bin/bash
MAX_RETRIES=3
RETRY_COUNT=0

until fab export /Workspace/Item.Type ./output || [ $RETRY_COUNT -eq $MAX_RETRIES ]; do
    RETRY_COUNT=$((RETRY_COUNT + 1))
    WAIT_TIME=$((2 ** RETRY_COUNT))
    echo "Retry $RETRY_COUNT after $WAIT_TIME seconds..."
    sleep $WAIT_TIME
done
```

3. **Split large operations:**
   - Export tables individually instead of entire lakehouse
   - Process items in batches

## Data Operation Issues

### Error: Table query fails

**Symptoms:**
```
Error: Failed to query table
SQL execution error
```

**Diagnosis:**

1. **Verify table exists:**
```bash
fab ls /Workspace.Workspace/Lakehouse.Lakehouse/Tables
```

2. **Check table schema:**
```bash
fab table schema /Workspace.Workspace/Lakehouse.Lakehouse/Tables/TableName
```

3. **Test simple query:**
```bash
fab table query /Workspace.Workspace/Lakehouse.Lakehouse/Tables/TableName \
  --query "SELECT TOP 1 * FROM TableName"
```

**Solutions:**

1. **Fix SQL syntax:**
```bash
# Use proper SQL syntax for Spark SQL / T-SQL
fab table query /Path/Tables/Table \
  --query "SELECT column1, column2 FROM Table WHERE condition"
```

2. **Check permissions:**
   - Ensure read access to lakehouse
   - Verify SQL endpoint is running

### Error: OneLake file operations fail

**Symptoms:**
```
Error: Failed to copy file to OneLake
Access denied to OneLake path
```

**Solutions:**

1. **Verify OneLake path:**
```bash
# Correct path format
fab ls /Workspace.Workspace/Lakehouse.Lakehouse/Files

# Copy file
fab cp ./local-file.csv /Workspace.Workspace/Lakehouse.Lakehouse/Files/data/
```

2. **Check file size limits:**
   - CLI may have file size limitations
   - For very large files, use OneLake file explorer or SDK

3. **Validate source file:**
```bash
# Check local file exists and is readable
ls -lh ./local-file.csv
```

## Performance Issues

### Symptom: Commands run slowly

**Diagnosis:**

1. **Check network latency:**
```bash
time fab ls /
```

2. **Enable verbose logging:**
```bash
fab --verbose ls /Workspace.Workspace
```

3. **Profile operations:**
```bash
time fab export /Workspace/Model.SemanticModel ./output
```

**Solutions:**

1. **Optimize listing operations:**
```bash
# Avoid recursive listings
fab ls /Workspace.Workspace  # Fast
fab ls /Workspace.Workspace -R  # Slow for large workspaces

# Use specific paths instead of wildcards
fab ls /Workspace.Workspace/Specific.Item  # Fast
fab ls /Workspace.Workspace/*  # Slower
```

2. **Use JSON output for parsing:**
```bash
# More efficient for programmatic use
fab ls /Workspace.Workspace --format json | jq '.[] | select(.type=="SemanticModel")'
```

3. **Cache workspace metadata locally:**
```bash
# Cache workspace listing
fab ls /Workspace.Workspace --format json > workspace-cache.json

# Query cache instead of API
jq '.[] | select(.displayName | contains("Sales"))' workspace-cache.json
```

4. **Use service principal for automation:**
   - Service principal auth is faster than interactive
   - No browser redirects or MFA delays

### Symptom: Rate limiting or throttling

**Symptoms:**
```
Error: Too many requests
HTTP 429 Rate Limit Exceeded
```

**Solutions:**

1. **Implement retry logic with backoff:**
```bash
#!/bin/bash
function fab_with_retry() {
    local max_attempts=5
    local attempt=1
    local delay=2

    until fab "$@"; do
        if [ $attempt -eq $max_attempts ]; then
            echo "Max retry attempts reached"
            return 1
        fi

        echo "Attempt $attempt failed. Retrying in ${delay}s..."
        sleep $delay
        delay=$((delay * 2))
        attempt=$((attempt + 1))
    done
}

fab_with_retry export /Workspace/Model.SemanticModel ./output
```

2. **Reduce request frequency:**
```bash
# Add delays between operations
for item in $items; do
    fab export "/Workspace/$item.Type" "./output/$item"
    sleep 2  # Wait 2 seconds between exports
done
```

3. **Batch operations where possible:**
   - Group related operations
   - Minimize separate API calls

## CLI Installation and Configuration Issues

### Error: "fab: command not found"

**Solutions:**

1. **Verify installation:**
```bash
pip list | grep ms-fabric-cli
```

2. **Reinstall if necessary:**
```bash
pip install --upgrade ms-fabric-cli
```

3. **Check PATH:**
```bash
# Ensure pip bin directory is in PATH
echo $PATH

# Find fab location
which fab || find $(pip show ms-fabric-cli | grep Location | cut -d: -f2) -name fab
```

4. **Use Python module directly:**
```bash
python -m fabric_cli ls /
```

### Error: Version compatibility issues

**Symptoms:**
```
Error: Unsupported command or option
Unexpected behavior with known commands
```

**Solutions:**

1. **Check version:**
```bash
fab --version
```

2. **Upgrade to latest:**
```bash
pip install --upgrade ms-fabric-cli
```

3. **Check Python version:**
```bash
python --version  # Should be 3.10+
```

4. **Clean install:**
```bash
pip uninstall ms-fabric-cli
pip cache purge
pip install ms-fabric-cli
```

### Error: Configuration issues

**Symptoms:**
```
Error: Invalid configuration
Config file corrupted
```

**Solutions:**

1. **List current config:**
```bash
fab config list
```

2. **Reset specific config:**
```bash
fab config unset <key>
```

3. **Reset all config:**
```bash
fab config reset
```

4. **Locate and backup config file:**
```bash
# Config typically in ~/.fabric/ or similar
ls -la ~/.fabric/

# Backup before reset
cp ~/.fabric/config ~/.fabric/config.backup
```

## Workspace and Capacity Issues

### Error: "Workspace capacity is paused"

**Symptoms:**
```
Error: The workspace capacity is not running
Operations cannot be performed on paused capacity
```

**Solutions:**

1. **Check capacity status in Fabric portal**
2. **Resume capacity** (requires capacity admin permissions)
3. **Wait for auto-resume** (if scheduled)
4. **Contact workspace admin** if no permissions

### Error: Workspace not found for service principal

**Symptoms:**
```
Error: Workspace does not exist
HTTP 404 Not Found
```

**Causes:**
- Service principal not added to workspace
- Insufficient workspace permissions

**Solutions:**

1. **Verify SP is added to workspace:**
   - Fabric portal → Workspace settings → Access
   - Add service principal as Admin/Member/Contributor

2. **Check tenant settings:**
   - Service principal access may be restricted at tenant level
   - Verify "Service principals can use Fabric APIs" is enabled

3. **Wait for permission propagation:**
   - Changes may take 5-15 minutes to propagate
   - Retry after waiting

## Debugging Techniques

### Enable Verbose Logging

```bash
# Verbose output
fab --verbose <command>

# Save to log file
fab --verbose <command> 2>&1 | tee fabric-debug.log
```

### Capture HTTP Traffic

```bash
# Enable debug mode (if available)
export FAB_DEBUG=1
fab <command>
```

### Test Connectivity

```bash
# Verify API reachability
curl -I https://api.fabric.microsoft.com

# Test authentication endpoint
curl -I https://login.microsoftonline.com
```

### Validate JSON Output

```bash
# Check for valid JSON response
fab ls / --format json | jq '.'

# Pretty print for readability
fab ls / --format json | jq '.[] | {name: .displayName, type: .type}'
```

### Isolate Issues

```bash
# Test minimal command
fab auth status

# Test specific workspace
fab ls /SpecificWorkspace.Workspace

# Test with fresh authentication
fab auth logout && fab auth login && fab ls /
```

## Getting Help

### Built-in Help

```bash
# General help
fab --help

# Command-specific help
fab ls --help
fab export --help
fab auth login --help
```

### Community Resources

- GitHub Issues: https://github.com/microsoft/fabric-cli/issues
- GitHub Discussions: https://github.com/microsoft/fabric-cli/discussions
- Microsoft Fabric Community: https://community.fabric.microsoft.com/
- Stack Overflow: Tag `microsoft-fabric`

### When Filing Issues

Include the following information:

1. **Fabric CLI version:** `fab --version`
2. **Python version:** `python --version`
3. **Operating system:** `uname -a` or Windows version
4. **Full error message:** Copy complete error output
5. **Command executed:** Exact command (redact sensitive info)
6. **Expected behavior:** What should happen
7. **Actual behavior:** What actually happens
8. **Reproducibility:** Steps to reproduce the issue

### Support Escalation

For production-critical issues:

1. **Microsoft Support Portal**
2. **Fabric admin/capacity admin**
3. **Premier/Unified support contracts** (if applicable)

## Preventive Measures

### Pre-flight Checks

Create a checklist before major operations:

```bash
#!/bin/bash
# preflight_check.sh

echo "Running pre-flight checks..."

# Authentication
echo -n "Authentication: "
fab auth status > /dev/null && echo "✓" || echo "✗ FAIL"

# Workspace access
echo -n "Workspace access: "
fab desc /Production.Workspace > /dev/null && echo "✓" || echo "✗ FAIL"

# Network connectivity
echo -n "API reachable: "
curl -s -o /dev/null -w "%{http_code}" https://api.fabric.microsoft.com | grep -q "200\|301\|302" && echo "✓" || echo "✗ FAIL"

# Disk space
echo -n "Disk space: "
[ $(df -h . | tail -1 | awk '{print $5}' | sed 's/%//') -lt 90 ] && echo "✓" || echo "✗ FAIL"

# CLI version
echo "Fabric CLI version: $(fab --version)"

echo "Pre-flight checks complete"
```

Run before deployments or critical operations.

### Health Monitoring

```bash
#!/bin/bash
# health_monitor.sh

# Run periodically (cron job)
LOG_FILE="fabric-health.log"

{
    echo "=== Health Check $(date) ==="

    # Check auth
    if fab auth status > /dev/null 2>&1; then
        echo "Auth: OK"
    else
        echo "Auth: FAIL - Re-authenticating..."
        fab auth login --refresh
    fi

    # Check critical workspaces
    for ws in "/Production.Workspace" "/Staging.Workspace"; do
        if fab ls "$ws" > /dev/null 2>&1; then
            echo "$ws: OK"
        else
            echo "$ws: FAIL"
        fi
    done

    echo ""
} | tee -a "$LOG_FILE"
```

### Change Management

1. **Always test in dev first**
2. **Document all changes**
3. **Have rollback plans**
4. **Backup before modifications**
5. **Monitor after changes**

## Quick Reference: Common Error Codes

| HTTP Code | Meaning | Common Cause |
|-----------|---------|--------------|
| 400 | Bad Request | Invalid parameters or malformed request |
| 401 | Unauthorized | Authentication failed or expired |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Item or workspace doesn't exist |
| 409 | Conflict | Item already exists (use --overwrite) |
| 429 | Too Many Requests | Rate limiting (implement retry with backoff) |
| 500 | Internal Server Error | Service issue (retry or check Fabric status) |
| 503 | Service Unavailable | Service temporarily down (retry later) |

## Additional Resources

- Fabric CLI troubleshooting: https://microsoft.github.io/fabric-cli/troubleshooting/
- Fabric service status: https://status.fabric.microsoft.com/
- REST API errors: https://learn.microsoft.com/rest/api/fabric/articles/error-codes
