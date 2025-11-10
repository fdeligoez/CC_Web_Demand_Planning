#!/bin/bash
# sync_environments.sh
# Synchronize Fabric items between workspaces (dev -> staging -> prod)

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

log_step() {
    echo -e "${BLUE}[STEP]${NC} $*"
}

# Usage function
usage() {
    cat <<EOF
Usage: $0 [OPTIONS]

Synchronize Fabric items between workspaces.

Options:
  --source <workspace>      Source workspace path (required)
  --target <workspace>      Target workspace path (required)
  --type <item-type>        Item type to sync (required)
                           Examples: SemanticModel, Report, Notebook
  --items <item1,item2>     Specific items to sync (optional, comma-separated)
                           If not specified, syncs all items of the type
  --dry-run                 Show what would be synced without making changes
  --backup                  Backup target items before overwriting
  --help                    Show this help message

Examples:
  # Sync all reports from dev to staging
  $0 --source /Dev.Workspace --target /Staging.Workspace --type Report

  # Sync specific semantic models
  $0 --source /Dev.Workspace --target /Prod.Workspace \\
     --type SemanticModel --items "SalesModel,CustomerModel"

  # Dry run to preview changes
  $0 --source /Dev.Workspace --target /Staging.Workspace \\
     --type Notebook --dry-run

  # Sync with backup
  $0 --source /Staging.Workspace --target /Prod.Workspace \\
     --type Report --backup

Requirements:
  - Fabric CLI installed and authenticated
  - Read permissions on source workspace
  - Write permissions on target workspace

EOF
    exit 1
}

# Parse command line arguments
SOURCE_WORKSPACE=""
TARGET_WORKSPACE=""
ITEM_TYPE=""
SPECIFIC_ITEMS=""
DRY_RUN=false
BACKUP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --source)
            SOURCE_WORKSPACE="$2"
            shift 2
            ;;
        --target)
            TARGET_WORKSPACE="$2"
            shift 2
            ;;
        --type)
            ITEM_TYPE="$2"
            shift 2
            ;;
        --items)
            SPECIFIC_ITEMS="$2"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --backup)
            BACKUP=true
            shift
            ;;
        --help)
            usage
            ;;
        *)
            log_error "Unknown option: $1"
            usage
            ;;
    esac
done

# Validate required arguments
if [ -z "$SOURCE_WORKSPACE" ] || [ -z "$TARGET_WORKSPACE" ] || [ -z "$ITEM_TYPE" ]; then
    log_error "Missing required arguments"
    usage
fi

# Validate workspace paths
for ws in "$SOURCE_WORKSPACE" "$TARGET_WORKSPACE"; do
    if [[ ! "$ws" =~ ^/.*\.Workspace$ ]]; then
        log_error "Invalid workspace path: $ws"
        log_error "Expected format: /WorkspaceName.Workspace"
        exit 1
    fi
done

# Check authentication
log_info "Checking authentication..."
if ! fab auth status > /dev/null 2>&1; then
    log_error "Not authenticated to Fabric. Run: fab auth login"
    exit 1
fi

# Verify workspaces exist
log_info "Verifying workspace access..."
for ws in "$SOURCE_WORKSPACE" "$TARGET_WORKSPACE"; do
    if ! fab desc "$ws" > /dev/null 2>&1; then
        log_error "Cannot access workspace: $ws"
        exit 1
    fi
done
log_info "Workspaces accessible"

# Get list of items to sync
if [ -n "$SPECIFIC_ITEMS" ]; then
    # Use specified items
    IFS=',' read -ra ITEMS_ARRAY <<< "$SPECIFIC_ITEMS"
    log_info "Syncing specific items: ${ITEMS_ARRAY[*]}"
else
    # Get all items of specified type from source
    log_info "Retrieving list of $ITEM_TYPE items from source workspace..."
    items_json=$(fab ls "$SOURCE_WORKSPACE/*.$ITEM_TYPE" --format json 2>/dev/null)

    if [ -z "$items_json" ] || [ "$items_json" = "[]" ]; then
        log_warn "No $ITEM_TYPE items found in source workspace"
        exit 0
    fi

    mapfile -t ITEMS_ARRAY < <(echo "$items_json" | jq -r '.[].displayName')
fi

item_count=${#ITEMS_ARRAY[@]}
log_info "Found $item_count item(s) to sync"

if [ "$DRY_RUN" = true ]; then
    log_warn "DRY RUN MODE - No changes will be made"
    echo ""
fi

# Create backup directory if needed
BACKUP_DIR=""
if [ "$BACKUP" = true ] && [ "$DRY_RUN" = false ]; then
    BACKUP_DIR="./sync-backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    log_info "Backup directory: $BACKUP_DIR"
fi

# Sync each item
success_count=0
fail_count=0
skipped_count=0
failed_items=()

for item in "${ITEMS_ARRAY[@]}"; do
    log_step "Processing: $item"

    source_path="$SOURCE_WORKSPACE/$item.$ITEM_TYPE"
    target_path="$TARGET_WORKSPACE/$item.$ITEM_TYPE"

    # Check if item exists in source
    if ! fab desc "$source_path" > /dev/null 2>&1; then
        log_error "  Item not found in source workspace: $item"
        fail_count=$((fail_count + 1))
        failed_items+=("$item (not found in source)")
        continue
    fi

    # Backup target item if it exists and backup is enabled
    if [ "$BACKUP" = true ] && [ "$DRY_RUN" = false ]; then
        if fab desc "$target_path" > /dev/null 2>&1; then
            log_info "  Backing up existing target item..."
            if fab export "$target_path" "$BACKUP_DIR/$item" --format tmdl > /dev/null 2>&1; then
                log_info "  ✓ Backup created"
            else
                log_warn "  Backup failed (continuing anyway)"
            fi
        fi
    fi

    # Dry run: just report what would happen
    if [ "$DRY_RUN" = true ]; then
        log_info "  Would sync: $source_path -> $target_path"
        success_count=$((success_count + 1))
        continue
    fi

    # Create temp directory for export/import
    temp_dir=$(mktemp -d)

    # Export from source
    log_info "  Exporting from source..."
    if ! fab export "$source_path" "$temp_dir/$item" > /dev/null 2>&1; then
        log_error "  ✗ Export failed"
        rm -rf "$temp_dir"
        fail_count=$((fail_count + 1))
        failed_items+=("$item (export failed)")
        continue
    fi

    # Import to target
    log_info "  Importing to target..."
    if fab import "$temp_dir/$item" "$target_path" --overwrite > /dev/null 2>&1; then
        log_info "  ✓ Successfully synced: $item"
        success_count=$((success_count + 1))
    else
        log_error "  ✗ Import failed"
        fail_count=$((fail_count + 1))
        failed_items+=("$item (import failed)")
    fi

    # Cleanup
    rm -rf "$temp_dir"

    echo ""
done

# Summary
echo "=============================================="
echo "Synchronization Summary"
echo "=============================================="
echo "Source:      $SOURCE_WORKSPACE"
echo "Target:      $TARGET_WORKSPACE"
echo "Item type:   $ITEM_TYPE"
echo "Total items: $item_count"

if [ "$DRY_RUN" = true ]; then
    echo "Mode:        DRY RUN (no changes made)"
    echo "Would sync:  $success_count"
else
    echo "Successful:  $success_count"
    echo "Failed:      $fail_count"
    echo "Skipped:     $skipped_count"
fi

if [ "$BACKUP" = true ] && [ "$DRY_RUN" = false ]; then
    echo "Backups:     $BACKUP_DIR"
fi

if [ $fail_count -gt 0 ]; then
    echo ""
    echo "Failed items:"
    for item in "${failed_items[@]}"; do
        echo "  - $item"
    done
    echo ""
    log_error "Some synchronizations failed"
    exit 1
else
    echo ""
    if [ "$DRY_RUN" = true ]; then
        log_info "Dry run completed successfully"
    else
        log_info "All items synchronized successfully!"
    fi
    exit 0
fi
