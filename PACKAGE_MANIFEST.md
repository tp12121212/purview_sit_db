# Package Contents & File Manifest

## 📦 Complete Package Inventory

### Core Python Modules (Production-Ready)

| File | Size | Purpose | Language |
|------|------|---------|----------|
| `purview_entity_extract.py` | ~25KB | Main extraction engine with 7-step pipeline | Python 3.8+ |
| `purview_integration.py` | ~12KB | Purview SIT builder & API client | Python 3.8+ |
| `example_scenarios.py` | ~15KB | 5 practical usage scenarios | Python 3.8+ |

### Configuration Files

| File | Purpose | Content |
|------|---------|---------|
| `requirements.txt` | Python dependencies | 6 packages with pinned versions |
| `setup.bat` | Windows automated setup | Batch script for Windows users |
| `setup.sh` | Unix/Linux automated setup | Bash script for macOS/Linux users |
| `create_package.py` | Package creation tool | Creates deployment zip file |

### Documentation

| File | Pages | Purpose |
|------|-------|---------|
| `QUICKSTART.md` | 2 | 5-minute setup and basic usage |
| `README_guide.md` | 8+ | Comprehensive technical documentation |
| `INSTALLATION.md` | 6 | Detailed setup instructions & troubleshooting |
| `PACKAGE_MANIFEST.md` | This file | Complete package inventory |

### Generated Files (After Setup)

These files are created when you run the scripts:

| File | Created By | Contents |
|------|-----------|----------|
| `venv/` | setup.bat/setup.sh | Virtual environment directory |
| `scenario1_results.json` | example_scenarios.py | Extraction results |
| `scan_report.json` | example_scenarios.py | Document scan report |
| `custom_sit_config.json` | example_scenarios.py | Purview SIT configuration |
| `custom_sit_config.xml` | example_scenarios.py | Purview XML format |

---

## 🔧 Installation & Deployment Steps

### Option A: Quick Automated Setup (Recommended)

1. **Extract the zip file**
   ```
   unzip enterprise-entity-extraction.zip
   cd enterprise-entity-extraction
   ```

2. **Run setup (choose your OS)**
   - **Windows**: Double-click `setup.bat` or run in Command Prompt
   - **macOS/Linux**: Run `bash setup.sh` in Terminal

3. **Verify installation**
   ```bash
   python example_scenarios.py
   ```

**Time: 3-5 minutes**

### Option B: Manual Setup (Advanced Users)

1. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

2. **Activate it**
   - Windows: `venv\Scripts\activate.bat`
   - macOS/Linux: `source venv/bin/activate`

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run examples**
   ```bash
   python example_scenarios.py
   ```

**Time: 5-10 minutes**

---

## 📋 Dependencies Included

### Core Libraries (Required)

| Package | Version | Purpose | Size |
|---------|---------|---------|------|
| PyPDF2 | 3.0.1 | PDF text extraction | 3.2 MB |
| python-docx | 0.8.11 | Word document processing | 1.8 MB |
| openpyxl | 3.10.10 | Excel file processing | 4.5 MB |
| requests | 2.31.0 | HTTP requests for APIs | 1.2 MB |

### Cloud Integration (Optional)

| Package | Version | Purpose | Size |
|---------|---------|---------|------|
| azure-identity | 1.14.0 | Azure authentication | 2.1 MB |
| azure-purview-catalog | 1.0.0 | Purview API client | 1.8 MB |

**Total installed size with all dependencies: ~180-200 MB**

---

## 🎯 Main Classes & Functionality

### purview_entity_extract.py

```
CandidatePoolGenerator
  ├─ extract_candidates()
  └─ filter_by_capitalization()

PatternExtractor
  ├─ extract_patterns()
  └─ deduplicate_patterns()

SemiSupervisedNB
  ├─ score_patterns()
  ├─ score_entities()
  └─ bootstrap_iterations()

SemanticPatternGraph
  ├─ build_from_web_data()
  ├─ get_relation()
  └─ visualize_pattern_layers()

PatternSmoother
  └─ smooth_patterns()

EnterpriseEntityExtractor (Main Orchestrator)
  ├─ extract_from_documents()
  ├─ extract_from_text()
  ├─ to_purview_format()
  └─ save_results()

DocumentProcessor (Abstract)
  ├─ PDFProcessor
  └─ OfficeProcessor
```

### purview_integration.py

```
PurviewSITBuilder
  ├─ build_xml_sit()
  └─ build_json_sit()

PurviewAPIClient
  ├─ authenticate()
  ├─ upload_custom_sit()
  └─ run_scan_with_custom_sit()

DocumentScannerWithPurview
  ├─ scan_document_local()
  ├─ scan_documents_batch()
  └─ generate_scan_report()
```

---

## 🧪 Example Scenarios Included

### Scenario 1: Microsoft Products Extraction
- **Seed entities**: Office, Windows, Visual Studio, SQL Server, etc.
- **Corpus**: Microsoft Q&A forum-like data
- **Output**: `scenario1_results.json`
- **Use case**: Identifying product mentions in documentation

### Scenario 2: Sensitive Data Classification
- **Entity classes**: Employees, Projects, Systems, Configurations
- **Multi-class extraction**: 4 different sensitive data types
- **Use case**: Classification of multiple sensitive information categories

### Scenario 3: Document Scanning
- **Scan format**: Purview SIT integration
- **Input**: Multiple documents (PDFs, Office files)
- **Output**: Scan report with matching details
- **Use case**: Production document scanning workflows

### Scenario 4: Pattern Analysis
- **Focus**: Understanding pattern semantics
- **Demonst rates**: Semantic drift detection
- **Output**: Pattern scores and interpretations
- **Use case**: Debugging and validation

### Scenario 5: Limited Seeds Bootstrapping
- **Challenge**: Minimal training data (2 seeds)
- **Strategy**: More bootstrap iterations (12 vs default 10)
- **Output**: Entity discovery despite sparsity
- **Use case**: Low-resource domains

---

## 📚 Documentation Map

```
START HERE
    ↓
Read: QUICKSTART.md (5 min)
    ↓
Run: python example_scenarios.py
    ↓
Choose your path:
    ├─ Quick setup?     → QUICKSTART.md
    ├─ Detailed setup?  → INSTALLATION.md
    ├─ Advanced use?    → README_guide.md
    └─ Troubleshooting? → INSTALLATION.md (section 4)
```

### QUICKSTART.md
- Basic installation (1 min)
- First extraction (2 min)
- Deploy to Purview (2 min)
- Common tasks and troubleshooting

### INSTALLATION.md
- System requirements
- Automatic vs manual setup
- Issue resolution
- Virtual environment management
- Dependency updates

### README_guide.md
- Research paper background
- Detailed algorithm explanation
- Parameter tuning guide
- Performance metrics
- Security considerations
- API integration examples

---

## 🚀 Quick Command Reference

### Setup
```bash
# Windows
setup.bat

# macOS/Linux
bash setup.sh
```

### Basic Usage
```bash
# Activate environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate.bat  # Windows

# Run examples
python example_scenarios.py

# Deactivate when done
deactivate
```

### Extraction Examples
```python
from purview_entity_extract import EnterpriseEntityExtractor

# Extract from documents
extractor = EnterpriseEntityExtractor(
    entity_class="products",
    positive_seeds=["Azure", "Office", "Windows"]
)
results = extractor.extract_from_documents(["file.pdf"])

# Extract from text
results = extractor.extract_from_text(corpus_text)

# Get results
for entity, score in list(results.items())[:10]:
    print(f"{entity}: {score:.3f}")

# Save results
extractor.save_results("output.json")
```

### Purview Integration
```python
from purview_integration import PurviewSITBuilder

builder = PurviewSITBuilder("CustomSIT")
config = builder.build_json_sit(
    entities=extractor.extracted_entities,
    min_confidence=0.75
)
# Deploy to Purview...
```

---

## 🔍 Package Size Breakdown

| Component | Size | Notes |
|-----------|------|-------|
| Python files (3) | ~52KB | Source code |
| Configuration | 2KB | requirements.txt, setup scripts |
| Documentation | ~100KB | 4 markdown files |
| Virtual env (after setup) | ~150-200MB | Installed packages |
| **Zip file (before extraction)** | **~15-20MB** | Compressed |

---

## ✅ Pre-Installation Checklist

- [ ] Python 3.8 or higher installed (`python --version`)
- [ ] At least 2GB RAM available
- [ ] Internet connection for package downloads
- [ ] Write permissions in target directory
- [ ] 500MB free disk space (+ 200MB for virtual environment)

---

## 🐛 Troubleshooting Quick Links

| Issue | Solution Location |
|-------|-------------------|
| Python not found | INSTALLATION.md, Section 3 |
| Permission denied | INSTALLATION.md, Section 3 |
| Module not found | INSTALLATION.md, Section 4 |
| Low accuracy | README_guide.md, Parameter Tuning |
| Too many false positives | QUICKSTART.md, Troubleshooting |
| Azure integration issues | README_guide.md, Cloud Integration |

---

## 📞 Support Resources

### In-Package Help
1. **QUICKSTART.md** - Start here for immediate help
2. **README_guide.md** - Detailed technical reference
3. **INSTALLATION.md** - Setup and environment help
4. **example_scenarios.py** - Working code examples

### External Resources
- **Paper**: https://pmc.ncbi.nlm.nih.gov/articles/PMC4688019/
- **Purview Docs**: https://learn.microsoft.com/microsoft-365/compliance/
- **Python Docs**: https://docs.python.org/3/

---

## 🎓 Learning Path

1. **Basics (30 min)**
   - Extract QUICKSTART.md
   - Run setup script
   - Execute example_scenarios.py
   - Modify Scenario 1 with your own seeds

2. **Intermediate (2 hours)**
   - Read README_guide.md Sections 2-3
   - Review all 5 scenarios
   - Understand pattern extraction
   - Try parameter tuning

3. **Advanced (4+ hours)**
   - Study Algorithm 1 (bootstrapping)
   - Understand SPG construction & smoothing
   - Set up cloud integration
   - Deploy custom SIT to Purview

4. **Production (ongoing)**
   - Deploy to your environment
   - Monitor custom SIT performance
   - Tune parameters for your domain
   - Automate scans

---

## 📝 Version Information

| Component | Version |
|-----------|---------|
| PyPDF2 | 3.0.1 |
| python-docx | 0.8.11 |
| openpyxl | 3.10.10 |
| requests | 2.31.0 |
| azure-identity | 1.14.0 |
| azure-purview-catalog | 1.0.0 |
| Python (required) | 3.8+ |
| Package created | February 2026 |

---

## 🔐 Security Notes

- Virtual environment isolates dependencies
- No root/admin rights needed (except Azure integration)
- Credentials stored in environment variables (not in code)
- All document processing done locally by default
- Cloud integration optional (Purview integration)

---

**Ready to get started? Follow the QUICKSTART.md guide!**
