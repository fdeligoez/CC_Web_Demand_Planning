#!/usr/bin/env python3
"""
validate_schema.py
Automated schema validation tool for Fabric semantic models against lakehouse sources.

Compares semantic model TMDL table definitions with lakehouse table schemas
to identify mismatches before deployment.
"""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple


class Colors:
    """ANSI color codes for terminal output."""
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    NC = '\033[0m'  # No Color


def log_info(message: str) -> None:
    """Log info message."""
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {message}")


def log_warn(message: str) -> None:
    """Log warning message."""
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {message}")


def log_error(message: str) -> None:
    """Log error message."""
    print(f"{Colors.RED}[ERROR]{Colors.NC} {message}", file=sys.stderr)


def run_fab_command(command: List[str]) -> Tuple[bool, str]:
    """
    Run a Fabric CLI command and return success status and output.

    Args:
        command: Command arguments list

    Returns:
        Tuple of (success, output)
    """
    try:
        result = subprocess.run(
            ['fab'] + command,
            capture_output=True,
            text=True,
            check=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr
    except FileNotFoundError:
        log_error("Fabric CLI (fab) not found. Ensure it's installed and in PATH.")
        sys.exit(1)


def export_semantic_model(workspace: str, model: str, output_dir: Path) -> bool:
    """
    Export semantic model as TMDL to temporary directory.

    Args:
        workspace: Workspace path
        model: Model name
        output_dir: Output directory path

    Returns:
        True if successful
    """
    log_info(f"Exporting semantic model: {model}")
    model_path = f"{workspace}/{model}.SemanticModel"

    success, output = run_fab_command([
        'export',
        model_path,
        str(output_dir),
        '--format', 'tmdl'
    ])

    if not success:
        log_error(f"Failed to export model: {output}")
        return False

    log_info("Model exported successfully")
    return True


def parse_tmdl_table(tmdl_file: Path) -> Dict[str, str]:
    """
    Parse TMDL table file to extract column names and data types.

    Args:
        tmdl_file: Path to TMDL table file

    Returns:
        Dictionary mapping column names to data types
    """
    columns = {}
    current_column = None

    with open(tmdl_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()

            # Match column definition
            column_match = re.match(r'column\s+[\'"]?(\w+)[\'"]?', line)
            if column_match:
                current_column = column_match.group(1)
                continue

            # Match dataType within column definition
            if current_column and 'dataType:' in line:
                datatype_match = re.search(r'dataType:\s*(\w+)', line)
                if datatype_match:
                    columns[current_column] = datatype_match.group(1)
                    current_column = None

    return columns


def get_lakehouse_table_schema(workspace: str, lakehouse: str, table: str) -> Dict[str, str]:
    """
    Get lakehouse table schema using Fabric CLI.

    Args:
        workspace: Workspace path
        lakehouse: Lakehouse name
        table: Table name

    Returns:
        Dictionary mapping column names to data types
    """
    table_path = f"{workspace}/{lakehouse}.Lakehouse/Tables/{table}"

    success, output = run_fab_command([
        'table', 'schema', table_path
    ])

    if not success:
        log_warn(f"Could not retrieve schema for table: {table}")
        return {}

    # Parse schema output (format may vary - adapt as needed)
    columns = {}
    for line in output.split('\n'):
        # Example parsing - adjust based on actual output format
        # Expected format might be: "column_name    data_type"
        match = re.match(r'^\s*(\w+)\s+(\w+)', line)
        if match:
            col_name, col_type = match.groups()
            columns[col_name] = col_type

    return columns


def compare_schemas(tmdl_columns: Dict[str, str],
                   lakehouse_columns: Dict[str, str]) -> Tuple[bool, List[str]]:
    """
    Compare TMDL and lakehouse schemas and identify mismatches.

    Args:
        tmdl_columns: Columns from TMDL
        lakehouse_columns: Columns from lakehouse
        table_name: Table name for reporting

    Returns:
        Tuple of (is_valid, list_of_issues)
    """
    issues = []
    is_valid = True

    tmdl_cols = set(tmdl_columns.keys())
    lakehouse_cols = set(lakehouse_columns.keys())

    # Check for missing columns (in TMDL but not in lakehouse)
    missing_in_lakehouse = tmdl_cols - lakehouse_cols
    if missing_in_lakehouse:
        is_valid = False
        issues.append(f"  ✗ Columns in model but missing in lakehouse: {', '.join(missing_in_lakehouse)}")

    # Check for new columns (in lakehouse but not in TMDL)
    new_in_lakehouse = lakehouse_cols - tmdl_cols
    if new_in_lakehouse:
        issues.append(f"  ℹ New columns available in lakehouse: {', '.join(new_in_lakehouse)}")

    # Check for data type mismatches
    common_cols = tmdl_cols & lakehouse_cols
    for col in common_cols:
        tmdl_type = tmdl_columns[col].lower()
        lakehouse_type = lakehouse_columns[col].lower()

        # Normalize type names for comparison
        type_mappings = {
            'int64': ['bigint', 'long'],
            'string': ['varchar', 'text'],
            'double': ['float', 'decimal'],
            'datetime': ['timestamp'],
        }

        type_match = tmdl_type == lakehouse_type
        if not type_match:
            # Check if types are equivalent
            for normalized, variants in type_mappings.items():
                if (tmdl_type in variants or tmdl_type == normalized) and \
                   (lakehouse_type in variants or lakehouse_type == normalized):
                    type_match = True
                    break

        if not type_match:
            is_valid = False
            issues.append(f"  ✗ Type mismatch for column '{col}': "
                        f"TMDL={tmdl_type}, Lakehouse={lakehouse_type}")

    return is_valid, issues


def validate_model(workspace: str, model: str, lakehouse: str) -> bool:
    """
    Validate semantic model schema against lakehouse.

    Args:
        workspace: Workspace path
        model: Model name
        lakehouse: Lakehouse name

    Returns:
        True if validation passes
    """
    # Create temporary directory for export
    with tempfile.TemporaryDirectory() as temp_dir:
        export_path = Path(temp_dir)

        # Export model
        if not export_semantic_model(workspace, model, export_path):
            return False

        # Find tables directory
        tables_dir = export_path / 'tables'
        if not tables_dir.exists():
            log_error("No tables directory found in exported model")
            return False

        # Validate each table
        all_valid = True
        table_files = list(tables_dir.glob('*.tmdl'))

        if not table_files:
            log_warn("No table files found in model export")
            return True

        log_info(f"Validating {len(table_files)} table(s)...")
        print()

        for table_file in table_files:
            table_name = table_file.stem
            print(f"{Colors.BLUE}Table: {table_name}{Colors.NC}")

            # Parse TMDL
            tmdl_columns = parse_tmdl_table(table_file)
            if not tmdl_columns:
                log_warn(f"  No columns found in TMDL for {table_name}")
                continue

            # Get lakehouse schema
            lakehouse_columns = get_lakehouse_table_schema(workspace, lakehouse, table_name)
            if not lakehouse_columns:
                log_error(f"  Could not retrieve lakehouse schema for {table_name}")
                all_valid = False
                print()
                continue

            # Compare schemas
            is_valid, issues = compare_schemas(tmdl_columns, lakehouse_columns)

            if is_valid and not issues:
                log_info(f"  ✓ Schema valid ({len(tmdl_columns)} columns)")
            else:
                if not is_valid:
                    all_valid = False

                for issue in issues:
                    if issue.strip().startswith('✗'):
                        log_error(issue)
                    elif issue.strip().startswith('ℹ'):
                        log_info(issue)
                    else:
                        log_warn(issue)

            print()

        return all_valid


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Validate Fabric semantic model schema against lakehouse',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /Dev.Workspace SalesModel DataLakehouse
  %(prog)s /Prod.Workspace CustomerModel AnalyticsLakehouse

Requirements:
  - Fabric CLI installed and authenticated
  - Read permissions on workspace, model, and lakehouse
        """
    )

    parser.add_argument('workspace',
                       help='Workspace path (e.g., /Production.Workspace)')
    parser.add_argument('model',
                       help='Semantic model name')
    parser.add_argument('lakehouse',
                       help='Lakehouse name')
    parser.add_argument('--verbose', '-v',
                       action='store_true',
                       help='Verbose output')

    args = parser.parse_args()

    # Validate arguments
    if not args.workspace.startswith('/') or not args.workspace.endswith('.Workspace'):
        log_error("Invalid workspace path. Expected format: /WorkspaceName.Workspace")
        sys.exit(1)

    print("=" * 60)
    print("Fabric Schema Validation")
    print("=" * 60)
    print(f"Workspace:  {args.workspace}")
    print(f"Model:      {args.model}")
    print(f"Lakehouse:  {args.lakehouse}")
    print("=" * 60)
    print()

    # Validate
    is_valid = validate_model(args.workspace, args.model, args.lakehouse)

    print("=" * 60)
    if is_valid:
        log_info("✓ Validation PASSED - Schema is compatible")
        print("=" * 60)
        sys.exit(0)
    else:
        log_error("✗ Validation FAILED - Schema mismatches detected")
        print("=" * 60)
        sys.exit(1)


if __name__ == '__main__':
    main()
