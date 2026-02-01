# 🎯 MASTER SETUP INSTRUCTIONS - READ THIS FIRST!

**Complete setup in 5 minutes**

---

## ⚡ Quick Summary

You have received a complete Python package for extracting sensitive information from documents using academic research on entity extraction combined with Microsoft Purview integration.

### What's Included:
✅ Production-ready Python code (3 main modules)  
✅ Automated setup scripts (Windows, macOS, Linux)  
✅ Comprehensive documentation  
✅ 5 practical example scenarios  
✅ All dependencies listed  

**Total package size: ~15-20MB (compressed)**

---

## 🚀 FASTEST PATH (3 minutes)

### Step 1: Open Terminal/Command Prompt

**Windows**: Press `Win + R`, type `cmd`, press Enter

**macOS/Linux**: Open Terminal application

### Step 2: Navigate to Package Directory

```bash
cd path/to/enterprise-entity-extraction
```

### Step 3: Run Setup (Choose Your OS)

**Windows**:
```cmd
setup.bat
```

**macOS/Linux**:
```bash
bash setup.sh
```

### Step 4: Wait for Completion

Script will:
- Check Python version
- Create virtual environment
- Install all dependencies (~2-3 minutes)
- Verify installation
- Display "Setup Complete!" message

### Step 5: Run Examples

```bash
python example_scenarios.py
```

Watch the 5 scenarios execute and see the extracted entities!

---

## 📁 What You Just Installed

```
enterprise-entity-extraction/
├── venv/                    ← Virtual environment (isolated Python)
├── purview_entity_extract.py     ← Main extraction engine
├── purview_integration.py        ← Purview integration
├── example_scenarios.py          ← 5 practical examples
├── requirements.txt              ← Dependencies
├── QUICKSTART.md                 ← Quick reference
└── README_guide.md               ← Full documentation
```

---

## 🔑 Key Commands to Know

### After Setup, These Commands Work:

**Activate environment** (if not already active):
```bash
# Windows
venv\Scripts\activate.bat

# macOS/Linux
source venv/bin/activate
```

**Run examples**:
```bash
python example_scenarios.py
```

**Extract from your own corpus**:
```python
from purview_entity_extract import EnterpriseEntityExtractor

extractor = EnterpriseEntityExtractor(
    entity_class="products",
    positive_seeds=["Entity1", "Entity2", "Entity3"]
)
results = extractor.extract_from_text("Your text here...")
```

**Deactivate environment** (when done):
```bash
deactivate
```

---

## 📖 Next Steps by Goal

### I Want to...

**...understand what this does (5 min)**
→ Read: QUICKSTART.md

**...run the examples (2 min)**
→ Run: `python example_scenarios.py`

**...use it with my own data (15 min)**
→ Read: QUICKSTART.md + modify example_scenarios.py

**...deploy to Purview (30 min)**
→ Read: README_guide.md section on Purview Integration

**...understand the algorithm (2 hours)**
→ Read: README_guide.md - detailed explanation with paper citations

**...troubleshoot issues**
→ See: INSTALLATION.md or QUICKSTART.md troubleshooting section

---

## ⚠️ Common Issues & Fixes

### "Command not found: python"

**Windows**: Python not in PATH
- Download Python from python.org
- During installation, CHECK "Add Python to PATH"
- Restart Command Prompt

**macOS/Linux**: Use python3 instead
```bash
python3 --version
python3 -m venv venv
source venv/bin/activate
```

### "setup.bat won't run"

Right-click setup.bat → "Run as administrator"

Or run from Command Prompt:
```cmd
setup.bat
```

### "Permission denied on setup.sh"

```bash
chmod +x setup.sh
bash setup.sh
```

### "ModuleNotFoundError"

Make sure virtual environment is activated:
```bash
# Check this in terminal (should show (venv) prefix)
(venv) $ python example_scenarios.py
```

If not activated:
```bash
# Windows
venv\Scripts\activate.bat

# macOS/Linux
source venv/bin/activate
```

### "Pip install fails"

Try installing packages manually:
```bash
pip install PyPDF2
pip install python-docx
pip install openpyxl
pip install requests
```

---

## ✅ Verify Everything Works

Run this command to test:

```bash
python example_scenarios.py
```

**Expected output** (first few lines):
```
======================================================================
ENTERPRISE ENTITY EXTRACTION FOR MICROSOFT PURVIEW
Academic Research Implementation - Practical Examples
======================================================================

SCENARIO 1: Microsoft Product/Project Names Extraction
======================================================================

Processing documents...
Step 1: Generating candidate pool...
...
```

If you see this, everything is working! ✓

---

## 🎓 Learning Resources (In Your Package)

| File | Read Time | Best For |
|------|-----------|----------|
| QUICKSTART.md | 5 min | Getting started quickly |
| example_scenarios.py | 10 min | Learning by example |
| README_guide.md | 30 min | Understanding the algorithm |
| INSTALLATION.md | 15 min | Setup issues & troubleshooting |
| PACKAGE_MANIFEST.md | 10 min | Detailed inventory |

---

## 🔧 System Requirements (In Plain English)

| Requirement | What It Means | Do You Have It? |
|-------------|---------------|-----------------|
| **Python 3.8+** | Programming language interpreter | Run `python --version` |
| **2GB RAM** | Computer memory | Check System Settings |
| **500MB disk space** | Free storage | Check available space |
| **Internet** | For downloading packages | You're reading this, so yes! |
| **Windows/Mac/Linux** | Operating system | You're already on one |

---

## 🚀 Your First Extraction (Copy-Paste Ready)

### Step 1: Activate Environment
```bash
# Windows
venv\Scripts\activate.bat

# macOS/Linux
source venv/bin/activate
```

### Step 2: Open Python (in same terminal)
```bash
python
```

### Step 3: Copy-Paste This Code
```python
from purview_entity_extract import EnterpriseEntityExtractor

# Your seed entities
seeds = ["Azure", "Office 365", "SQL Server"]

# Create extractor
extractor = EnterpriseEntityExtractor(
    entity_class="microsoft_products",
    positive_seeds=seeds
)

# Your text
text = """
We use Azure for cloud hosting. Office 365 is our productivity suite.
The SQL Server database is in production. We're migrating to Azure next month.
"""

# Extract entities
results = extractor.extract_from_text(text)

# Show results
for entity, score in list(results.items())[:5]:
    print(f"{entity}: {score:.3f}")
```

### Step 4: Press Enter to Exit
```python
exit()
```

**Done!** You've completed your first entity extraction!

---

## 📊 What Gets Created After Running

After `python example_scenarios.py`, these files appear:

| File | Contains |
|------|----------|
| scenario1_results.json | Extracted entities & scores |
| scan_report.json | Document scan results |
| custom_sit_config.json | Purview format (ready to import!) |
| custom_sit_config.xml | Alternative Purview format |

**Open any of these** with a text editor to see the results!

---

## 🎯 Success Checklist

- [ ] Downloaded/extracted the zip file
- [ ] Ran setup.bat (Windows) or bash setup.sh (macOS/Linux)
- [ ] Setup completed without errors
- [ ] Ran `python example_scenarios.py` successfully
- [ ] Saw the scenarios execute
- [ ] Understand basic usage
- [ ] Ready to use with your own data

**If all checked: You're ready!** ✓

---

## 📞 Quick Help

**Question**: Where do I put my documents?

**Answer**: See `example_scenarios.py` for examples:
```python
results = extractor.extract_from_documents([
    "path/to/document.pdf",
    "path/to/file.docx"
])
```

---

**Question**: How do I use my own entity seeds?

**Answer**: Replace the seeds list:
```python
extractor = EnterpriseEntityExtractor(
    entity_class="my_domain",
    positive_seeds=["Seed1", "Seed2", "Seed3", ...]
)
```

---

**Question**: Can I deploy to Purview?

**Answer**: Yes! See README_guide.md "Purview Integration" section

---

**Question**: What if something breaks?

**Answer**:
1. Read INSTALLATION.md troubleshooting section
2. Check QUICKSTART.md
3. Review example_scenarios.py for working code
4. Ensure virtual environment is activated: `(venv)` should appear in terminal

---

## 🎓 30-Day Learning Path

### Week 1: Get Running
- ✓ Complete setup (today)
- ✓ Run example scenarios (day 1)
- ✓ Read QUICKSTART.md (day 2)
- ✓ Modify an example with your own data (day 3)

### Week 2: Learn the Algorithm
- Read README_guide.md (day 8)
- Study the 7-step pipeline (day 9)
- Understand pattern semantics (day 10)
- Experiment with parameters (day 11)

### Week 3: Deploy & Integrate
- Set up Purview integration (day 15)
- Create custom SIT (day 16)
- Deploy to your environment (day 17)

### Week 4: Production
- Run on real documents (day 22)
- Monitor performance (day 23)
- Fine-tune parameters (day 24)
- Automate scanning (day 28)

---

## 🎉 You're All Set!

You now have a production-ready entity extraction system based on cutting-edge research!

### Start Now:
1. Open terminal/command prompt
2. Navigate to package directory
3. Run: `setup.bat` (Windows) or `bash setup.sh` (Mac/Linux)
4. Run: `python example_scenarios.py`
5. Read: QUICKSTART.md for next steps

**Total time: 5-10 minutes to working extraction!**

---

## 📚 Everything You Need Is Here

```
✓ Complete Python source code
✓ Setup automation
✓ Comprehensive documentation
✓ Working examples
✓ Dependency list
✓ Troubleshooting guide
```

**No additional downloads needed. Everything included!**

---

## 🚀 Ready to Start?

**Go run setup now!**

```bash
# Windows: setup.bat
# macOS/Linux: bash setup.sh
```

Questions? Check the relevant document:
- Setup issues → INSTALLATION.md
- Quick reference → QUICKSTART.md
- Deep learning → README_guide.md
- Everything listed → PACKAGE_MANIFEST.md

---

**Happy extracting! 🎯**

*Based on: "Leveraging Pattern Semantics for Extracting Entities in Enterprises"*  
*Tao, Zhao, Fuxman, Li, Han - WWW 2015*
