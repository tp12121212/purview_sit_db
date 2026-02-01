#!/usr/bin/env python3
"""
Script to create a zip file with all project files
Run: python create_package.py
"""

import os
import zipfile
import sys
from pathlib import Path
from datetime import datetime


def create_zip_package(output_filename="enterprise-entity-extraction.zip"):
    """
    Create a zip file containing all project files
    
    Args:
        output_filename: Name of the output zip file
    """
    
    # Files to include in the zip
    files_to_include = [
        # Python source files
        "purview_entity_extract.py",
        "purview_integration.py",
        "example_scenarios.py",
        
        # Configuration and dependency files
        "requirements.txt",
        
        # Setup scripts
        "setup.bat",
        "setup.sh",
        
        # Documentation
        "QUICKSTART.md",
        "README_guide.md",
        "INSTALLATION.md",
    ]
    
    # Create zip file
    print("=" * 70)
    print("Creating Enterprise Entity Extraction Package")
    print("=" * 70)
    print()
    
    try:
        with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            print(f"Creating: {output_filename}")
            print()
            
            # Add files to zip
            for file_path in files_to_include:
                if os.path.exists(file_path):
                    # Add file to zip with relative path
                    arcname = f"enterprise-entity-extraction/{file_path}"
                    zipf.write(file_path, arcname=arcname)
                    
                    # Get file size
                    file_size = os.path.getsize(file_path)
                    print(f"✓ Added: {file_path:<40} ({file_size:>10,} bytes)")
                else:
                    print(f"⚠ Skipped (not found): {file_path}")
            
            # Add a README for the package
            readme_content = """# Enterprise Entity Extraction for Microsoft Purview

This package contains all files needed for extracting sensitive information
from documents using semantic pattern graphs and Microsoft Purview integration.

## Quick Start

1. Extract this zip file
2. Navigate to the extracted folder
3. Run the setup script for your OS:
   - Windows: setup.bat
   - macOS/Linux: bash setup.sh

## Files Included

- purview_entity_extract.py     - Main extraction engine
- purview_integration.py         - Purview integration layer
- example_scenarios.py           - 5 practical examples
- requirements.txt               - Python dependencies
- setup.bat / setup.sh           - Automated setup scripts
- QUICKSTART.md                  - 5-minute quick start guide
- README_guide.md                - Comprehensive documentation
- INSTALLATION.md                - Detailed setup instructions

## System Requirements

- Python 3.8 or higher
- 2GB RAM minimum (4GB+ recommended)
- Windows, macOS, or Linux

## First Steps

1. Run the setup script appropriate for your OS
2. Read QUICKSTART.md for basic usage
3. Run: python example_scenarios.py
4. Review README_guide.md for advanced features

## Support

For issues or questions:
- Check INSTALLATION.md for troubleshooting
- Review QUICKSTART.md for common tasks
- See README_guide.md for detailed documentation
- Examine example_scenarios.py for usage patterns

Happy extracting!
"""
            
            zipf.writestr(
                "enterprise-entity-extraction/PACKAGE_README.txt",
                readme_content
            )
            print(f"✓ Added: PACKAGE_README.txt")
            
            # Print summary
            print()
            print("=" * 70)
            
            # Get zip file size
            zip_size = os.path.getsize(output_filename)
            
            print(f"Package created successfully!")
            print(f"Filename: {output_filename}")
            print(f"Size: {zip_size / (1024*1024):.2f} MB")
            print(f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print()
            print("=" * 70)
            print()
            print("Next steps:")
            print(f"1. Download or copy: {output_filename}")
            print("2. Extract to a folder")
            print("3. Run the setup script:")
            print("   - Windows: setup.bat")
            print("   - macOS/Linux: bash setup.sh")
            print()
            print("Then read QUICKSTART.md for usage instructions")
            print()
            
            return True
            
    except Exception as e:
        print()
        print("ERROR: Failed to create zip file")
        print(f"Reason: {str(e)}")
        return False


def verify_files():
    """Verify that all required files exist"""
    
    required_files = [
        "purview_entity_extract.py",
        "purview_integration.py",
        "example_scenarios.py",
        "requirements.txt",
        "setup.bat",
        "setup.sh",
        "QUICKSTART.md",
        "README_guide.md",
        "INSTALLATION.md",
    ]
    
    print("Verifying required files...")
    print()
    
    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ Found: {file_path}")
        else:
            print(f"✗ Missing: {file_path}")
            all_exist = False
    
    print()
    
    if all_exist:
        print("All required files found!")
        return True
    else:
        print("ERROR: Some files are missing!")
        print("Please ensure all files are in the same directory as this script.")
        return False


def main():
    """Main function"""
    
    print()
    
    # Verify files exist
    if not verify_files():
        sys.exit(1)
    
    # Create zip file
    if create_zip_package():
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
