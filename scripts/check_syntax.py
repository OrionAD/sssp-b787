"""
Check Python syntax for all Python files in the project.
"""

import ast
import sys
from pathlib import Path


def check_file_syntax(file_path: Path) -> tuple[bool, str]:
    """
    Check if a Python file has valid syntax.
    
    Args:
        file_path: Path to Python file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        ast.parse(source, filename=str(file_path))
        return True, ""
    except SyntaxError as e:
        return False, f"Syntax error at line {e.lineno}: {e.msg}"
    except Exception as e:
        return False, f"Error: {str(e)}"


def main():
    """Check syntax of all Python files."""
    project_root = Path(__file__).parent.parent
    
    # Find all Python files
    python_files = []
    for pattern in ['**/*.py']:
        python_files.extend(project_root.glob(pattern))
    
    # Exclude __pycache__ and virtual environments
    python_files = [
        f for f in python_files
        if '__pycache__' not in str(f) and 'venv' not in str(f)
    ]
    
    print("=" * 60)
    print("Python Syntax Check")
    print("=" * 60)
    print(f"Checking {len(python_files)} Python files...\n")
    
    errors = []
    checked = 0
    
    for py_file in sorted(python_files):
        relative_path = py_file.relative_to(project_root)
        is_valid, error_msg = check_file_syntax(py_file)
        
        if is_valid:
            print(f"✅ {relative_path}")
            checked += 1
        else:
            print(f"❌ {relative_path}: {error_msg}")
            errors.append((relative_path, error_msg))
            checked += 1
    
    print()
    print("=" * 60)
    if errors:
        print(f"❌ Found {len(errors)} file(s) with syntax errors:")
        for file_path, error in errors:
            print(f"   - {file_path}: {error}")
        return 1
    else:
        print(f"✅ All {checked} Python files have valid syntax!")
        return 0


if __name__ == "__main__":
    sys.exit(main())
