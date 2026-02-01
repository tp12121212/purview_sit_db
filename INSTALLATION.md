# Installation & Setup Guide

## System Requirements

- **Python**: 3.8 or higher
- **OS**: Windows, macOS, or Linux
- **Disk Space**: ~200MB (including virtual environment)
- **RAM**: Minimum 2GB (4GB+ recommended for large documents)

---

## Automatic Setup (Recommended)

### Windows

1. **Open Command Prompt** or **PowerShell**
2. **Navigate to the project directory**:
   ```cmd
   cd path\to\enterprise-entity-extraction
   ```
3. **Run the setup script**:
   ```cmd
   setup.bat
   ```
4. **Wait for installation to complete** (2-5 minutes depending on internet speed)
5. The virtual environment will be automatically activated

### macOS / Linux

1. **Open Terminal**
2. **Navigate to the project directory**:
   ```bash
   cd path/to/enterprise-entity-extraction
   ```
3. **Make the script executable**:
   ```bash
   chmod +x setup.sh
   ```
4. **Run the setup script**:
   ```bash
   bash setup.sh
   ```
5. **Activate the virtual environment** (if not auto-activated):
   ```bash
   source venv/bin/activate
   ```

---

## Manual Setup (Alternative)

If you prefer to set up manually or the automatic scripts don't work:

### Step 1: Create Virtual Environment

**Windows**:
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux**:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Upgrade pip

```bash
python -m pip install --upgrade pip setuptools wheel
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
python -c "import PyPDF2, docx, openpyxl, requests; print('All packages installed successfully!')"
```

---

## Verify Everything Works

Run the example scenarios:

```bash
python example_scenarios.py
```

Expected output:
```
======================================================================
ENTERPRISE ENTITY EXTRACTION FOR MICROSOFT PURVIEW
Academic Research Implementation - Practical Examples
======================================================================

SCENARIO 1: Microsoft Product/Project Names Extraction
...
```

---

## Common Installation Issues

### Issue: "Python command not found"

**Windows**: Add Python to PATH
- Right-click "This PC" → Properties → Advanced system settings → Environment Variables
- Add Python installation path to PATH variable
- Restart Command Prompt

**macOS/Linux**: Use python3 instead of python
```bash
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
```

### Issue: "Permission denied" on setup.sh

Run with proper permissions:
```bash
sudo bash setup.sh
```

Or make it executable:
```bash
chmod +x setup.sh
bash setup.sh
```

### Issue: "Module not found" errors

Ensure virtual environment is activated:

**Windows**:
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux**:
```bash
source venv/bin/activate
```

### Issue: pip install fails with network error

Try installing with a different package index:
```bash
pip install -r requirements.txt -i https://pypi.tsinghua.edu.cn/simple
```

Or install packages individually:
```bash
pip install PyPDF2
pip install python-docx
pip install openpyxl
pip install requests
pip install azure-identity
```

### Issue: Azure packages won't install

These are optional. You can skip them if you don't need cloud integration:
```bash
# Remove azure packages from requirements.txt
# Or install without azure:
pip install PyPDF2 python-docx openpyxl requests
```

---

## File Structure After Setup

```
enterprise-entity-extraction/
├── venv/                              # Virtual environment (created by setup)
│   ├── bin/ or Scripts/              # Executables
│   ├── lib/                          # Installed packages
│   └── ...
├── purview_entity_extract.py         # Main extraction engine
├── purview_integration.py            # Purview SIT builder
├── example_scenarios.py              # 5 practical examples
├── requirements.txt                  # Dependencies list
├── setup.bat                         # Windows setup script
├── setup.sh                          # macOS/Linux setup script
├── INSTALLATION.md                   # This file
├── QUICKSTART.md                     # Quick start guide
├── README_guide.md                   # Comprehensive documentation
├── extraction_results.json           # Sample output (after running)
├── scan_report.json                  # Sample report (after running)
└── custom_sit_config.json           # Sample Purview config
```

---

## Updating Dependencies

To update all packages to the latest versions:

```bash
pip install --upgrade -r requirements.txt
```

Or update specific packages:

```bash
pip install --upgrade PyPDF2
pip install --upgrade python-docx
```

---

## Deactivating Virtual Environment

When you're done working:

```bash
deactivate
```

---

## Reactivating Later

To use the environment again in a new terminal session:

**Windows**:
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux**:
```bash
source venv/bin/activate
```

---

## Troubleshooting Checklist

- [ ] Python 3.8+ installed: `python --version`
- [ ] Virtual environment created: `venv` folder exists
- [ ] Virtual environment activated: Prompt shows `(venv)`
- [ ] Dependencies installed: `pip list` shows required packages
- [ ] Examples run: `python example_scenarios.py` completes without errors

---

## Getting Help

If you encounter issues:

1. **Check Python version**: `python --version` (must be 3.8+)
2. **Check virtual environment**: `which python` (should point to venv)
3. **Check installed packages**: `pip list`
4. **Review QUICKSTART.md** for usage examples
5. **Check README_guide.md** for detailed documentation
6. **Review error messages** carefully - they usually indicate the issue

---

## Next Steps

1. ✅ Complete setup (you are here)
2. Run example scenarios: `python example_scenarios.py`
3. Read QUICKSTART.md for basic usage
4. Review README_guide.md for advanced usage
5. Modify example_scenarios.py with your own data
6. Deploy custom SIT to Microsoft Purview

---

## System Specifications for Different Use Cases

### Minimal (Testing Only)
- Python 3.8+
- 2GB RAM
- 200MB disk space

### Standard (Small to Medium Corpora)
- Python 3.10+
- 4GB RAM
- 500MB disk space
- SSD recommended

### Production (Large Corpora, Batch Processing)
- Python 3.10+
- 8GB+ RAM
- 2GB+ disk space
- SSD required
- Multi-core processor recommended

---

## For Cloud Integration (Optional)

If using Microsoft Purview cloud features:

1. Install additional Azure packages:
   ```bash
   pip install azure-identity azure-purview-catalog
   ```

2. Set up Azure authentication:
   - Create Azure service principal
   - Set environment variables for credentials
   - See README_guide.md for detailed instructions

3. Configure Purview connection in your code:
   ```python
   from purview_integration import PurviewAPIClient
   
   client = PurviewAPIClient(
       tenant_id="your-tenant-id",
       client_id="your-client-id",
       client_secret="your-client-secret"
   )
   ```

---

**Ready to start? Run your setup script now!**

```bash
# Windows
setup.bat

# macOS/Linux
bash setup.sh
```

Then proceed to QUICKSTART.md for your first extraction.
