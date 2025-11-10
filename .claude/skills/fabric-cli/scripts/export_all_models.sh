#!/bin/bash
# export_all_models.sh
# Exports all semantic models from a specified Fabric workspace

set -euo pipefail

# Configuration
WORKSPACE="${1:-}"
EXPORT_DIR="${2:-./exports/$(date +%Y%m%d_%H%M%S)}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $*"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $*"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $*"
}

# Usage function
usage() {
    cat <<EOF
Usage: $0 <workspace-path> [export-directory]

Export all semantic models from a Fabric workspace.

Arguments:
  workspace-path    Full workspace path (e.g., /Production.Workspace)
  export-directory  Output directory (default: ./exports/TIMESTAMP)

Examples:
  $0 /Production.Workspace
  $0 /Analytics.Workspace ./backups/analytics

Requirements:
  - Fabric CLI installed (fab)
  - Authenticated to Fabric (fab auth status)
  - Read permissions on workspace

EOF
    exit 1
}

# Check arguments
if [ -z "$WORKSPACE" ]; then
    log_error "Workspace path is required"
    usage
fi

# Verify workspace path format
if [[ ! "$WORKSPACE" =~ ^/.*\.Workspace$ ]]; then
    log_error "Invalid workspace path format. Expected: /WorkspaceName.Workspace"
    usage
fi

# Check authentication
log_info "Checking authentication..."
if ! fab auth status > /dev/null 2>&1; then
    log_error "Not authenticated to Fabric. Run: fab auth login"
    exit 1
fi
log_info "Authentication OK"

# Verify workspace exists
log_info "Verifying workspace access..."
if ! fab desc "$WORKSPACE" > /dev/null 2>&1; then
    log_error "Cannot access workspace: $WORKSPACE"
    log_error "Check workspace path and permissions"
    exit 1
fi
log_info "Workspace accessible"

# Create export directory
log_info "Creating export directory: $EXPORT_DIR"
mkdir -p "$EXPORT_DIR"

# Get list of semantic models
log_info "Retrieving list of semantic models from $WORKSPACE..."
models=$(fab ls "$WORKSPACE/*.SemanticModel" --format json 2>/dev/null | \
    jq -r '.[].displayName' 2>/dev/null)

if [ -z "$models" ]; then
    log_warn "No semantic models found in $WORKSPACE"
    exit 0
fi

# Count models
model_count=$(echo "$models" | wc -l | xargs)
log_info "Found $model_count semantic model(s)"

# Export each model
success_count=0
fail_count=0
failed_models=()

while IFS= read -r model; do
    log_info "Exporting: $model"

    model_path="$WORKSPACE/$model.SemanticModel"
    output_path="$EXPORT_DIR/$model"

    if fab export "$model_path" "$output_path" --format tmdl > /dev/null 2>&1; then
        log_info "  ✓ Successfully exported: $model"
        success_count=$((success_count + 1))
    else
        log_error "  ✗ Failed to export: $model"
        fail_count=$((fail_count + 1))
        failed_models+=("$model")
    fi
done <<< "$models"

# Summary
echo ""
echo "====================================="
echo "Export Summary"
echo "====================================="
echo "Total models:      $model_count"
echo "Successful:        $success_count"
echo "Failed:            $fail_count"
echo "Export directory:  $EXPORT_DIR"

if [ $fail_count -gt 0 ]; then
    echo ""
    echo "Failed models:"
    for model in "${failed_models[@]}"; do
        echo "  - $model"
    done
    echo ""
    log_error "Some exports failed. Check permissions and model accessibility."
    exit 1
else
    echo ""
    log_info "All models exported successfully!"
    exit 0
fi
