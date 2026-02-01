# Enterprise Entity Extraction for Microsoft Purview
## Implementing Semantic Pattern Graph from Academic Research

Based on research paper:
**"Leveraging Pattern Semantics for Extracting Entities in Enterprises"**
- Authors: Fangbo Tao, Bo Zhao, Ariel Fuxman, Yang Li, Jiawei Han
- Published: WWW Conference 2015
- Paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC4688019/

---

## 📋 Overview

This implementation converts academic research on enterprise entity extraction into production-ready code for detecting sensitive information in scanned documents (PDFs, Office files) using Microsoft Purview.

### Key Components

| Component | Purpose | Research Section |
|-----------|---------|------------------|
| **CandidatePoolGenerator** | Extract noun phrases from corpus | Section 3.1 |
| **PatternExtractor** | Generate lexico-syntactic patterns | Section 3.2 |
| **SemiSupervisedNB** | Score patterns/entities with bootstrapping | Section 3.3, Algorithm 1 |
| **SemanticPatternGraph** | Build pattern relationship graph from web data | Section 4.1 |
| **PatternSmoother** | Refine scores using graph semantics | Section 4.2 |
| **EnterpriseEntityExtractor** | Main orchestrator | Full pipeline |
| **PurviewSITBuilder** | Convert to Purview format | Integration layer |

---

## 🔧 Installation

### Prerequisites
- Python 3.8+
- pip or conda

### Setup

```bash
# Clone or extract the code
cd enterprise-entity-extraction

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install PyPDF2 python-docx openpyxl requests

# Optional: Azure dependencies for Purview cloud integration
pip install azure-identity azure-purview-catalog
```

### File Structure
```
.
├── purview_entity_extract.py          # Main extraction engine
├── purview_integration.py             # Purview SIT builder & API client
├── README.md                          # This file
├── example_usage.py                   # Usage examples
├── extraction_results.json            # Sample output
└── custom_sit_config.json            # Sample Purview config
```

---

## 🚀 Quick Start

### Basic Usage: Extract Entities from Documents

```python
from purview_entity_extract import EnterpriseEntityExtractor

# Define seed entities for your domain
positive_seeds = [
    "Visual Studio",
    "SQL Server",
    "Azure",
    "Office 365",
    "SharePoint",
    "Windows Server"
]

# Initialize extractor
extractor = EnterpriseEntityExtractor(
    entity_class="Microsoft Products",
    positive_seeds=positive_seeds,
    iterations=10,
    alpha=0.3,
    k=50
)

# Process documents (PDFs, Word, Excel, PowerPoint)
files = [
    "document1.pdf",
    "document2.docx",
    "scan_result.pdf"
]

results = extractor.extract_from_documents(
    file_paths=files,
    use_spg_smoothing=True
)

# Display top entities
for entity, score in list(results.items())[:20]:
    print(f"{entity:30s} -> {score:.3f}")
```

### Output Example
```
Visual Studio                  -> 0.945
SQL Server                     -> 0.928
Azure                          -> 0.912
Office 365                     -> 0.891
SharePoint                     -> 0.867
Windows Server                 -> 0.856
Active Directory               -> 0.843
Outlook                        -> 0.824
Excel                          -> 0.821
PowerPoint                     -> 0.809
```

---

## 🔍 How It Works

### 7-Step Pipeline (from paper Algorithm 1)

```
1. CANDIDATE POOL GENERATION
   └─ Extract noun phrases from corpus (Section 3.1)
   └─ Filter by capitalization ratio
   └─ Auto-generate negative seeds

2. PATTERN EXTRACTION
   └─ Extract ±1 word context patterns (Section 3.2)
   └─ Format: "-word" (before) or "+word" (after)
   └─ Examples: "-existing", "+developer", "-debug"

3. SEMI-SUPERVISED NAIVE BAYES
   └─ Calculate pattern scores with seed entities (Section 3.3)
   └─ Multinomial NB classifier: P(f|+) vs P(f|-)
   └─ Normalize to [-1, 1] range

4. BOOTSTRAP ITERATIONS
   └─ Add top-M positive/negative entities to seeds
   └─ Re-calculate pattern scores with expanded seeds
   └─ Default: 10 iterations, top-20 entities per iteration

5. SEMANTIC PATTERN GRAPH CONSTRUCTION
   └─ Use web bigram data to understand pattern semantics (Section 4.1)
   └─ Calculate relation scores: S_p→q = |E_p ∩ E_q| / |E_p|
   └─ Build complete directed graph of patterns

6. PATTERN SMOOTHING
   └─ Identify Type I/II/III patterns (central/general/sparse) (Section 4.2)
   └─ Demote bad general patterns (Type II)
   └─ Promote good sparse patterns (Type III)
   └─ Formula: R'(q) = (1-α)R(q) + α·SF(q)

7. ENTITY RANKING & OUTPUT
   └─ Re-rank candidates with smoothed patterns
   └─ Convert to Purview Custom SIT format
   └─ Output high-confidence entities
```

### Pattern Types (Figure 4 in paper)

| Type | Characteristics | Examples | Action |
|------|-----------------|----------|--------|
| **Type I** | Non-sparse, high-ranked patterns | "+develop", "+infrastructure" | Keep |
| **Type II** | General, false-positive patterns | "-existing", "-new" | Demote |
| **Type III** | Sparse but semantically relevant | "+debug", "-verify" | Promote |

### Key Innovation: Semantic Drift Handling

The algorithm addresses **semantic drift** problem where enterprise terms have different meanings than web usage:
- Example: "Blue" = color (web) vs. "Windows Blue" (Microsoft internal)
- Solution: Use **Anti-Semantic-Drifting Filter** to limit web patterns to enterprise domain

---

## 📊 Advanced Usage

### With Web Bigram Data (SPG Smoothing)

```python
# Load web bigram data (e.g., from Microsoft Web N-gram service)
web_bigrams = {
    "+developer": {
        "Visual Studio": 1024,
        "project": 512,
        "software": 256
    },
    "-existing": {
        "system": 2048,
        "code": 1536,
        "any": 3000
    }
}

extractor = EnterpriseEntityExtractor(
    entity_class="projects",
    positive_seeds=seeds,
    alpha=0.3,  # Balance: 70% enterprise signal, 30% web signal
    k=50        # Top-50 patterns as smoothing seeds
)

results = extractor.extract_from_text(
    corpus_text,
    use_spg_smoothing=True,
    web_bigram_data=web_bigrams
)
```

### Custom Parameters

```python
extractor = EnterpriseEntityExtractor(
    entity_class="sensitive_data",
    positive_seeds=seeds,
    
    # Candidate generation
    capitalization_threshold=0.1,
    
    # Bootstrap settings
    iterations=15,          # More iterations = better coverage
    top_m=30,             # Add more seeds per iteration
    
    # SPG smoothing
    alpha=0.5,            # Higher = trust web data more
    k=100                 # More seeds = stronger smoothing
)
```

### Integration with Purview

```python
from purview_integration import PurviewSITBuilder, PurviewAPIClient

# Convert extracted entities to Purview format
builder = PurviewSITBuilder("CustomProductNames")

# Generate JSON for API upload
purview_config = builder.build_json_sit(
    entities=extractor.extracted_entities,
    patterns=extractor.pattern_scores,
    min_confidence=0.80
)

# Generate XML for manual import
xml_config = builder.build_xml_sit(
    entities=extractor.extracted_entities,
    patterns=extractor.pattern_scores,
    min_confidence=0.80
)

# Save for import
with open("custom_sit.json", "w") as f:
    json.dump(purview_config, f, indent=2)

with open("custom_sit.xml", "w") as f:
    f.write(xml_config)

# Optional: Upload directly to Purview via API
client = PurviewAPIClient(
    tenant_id="your-tenant-id",
    client_id="your-client-id",
    client_secret="your-client-secret"
)

response = client.upload_custom_sit(purview_config)
print(f"Uploaded SIT: {response}")
```

### Document Scanning

```python
from purview_integration import DocumentScannerWithPurview

scanner = DocumentScannerWithPurview(extractor)

# Scan a single document
findings = scanner.scan_document_local(
    file_path="sensitive_document.pdf",
    entities=extractor.extracted_entities,
    min_score=0.75
)

print("Detected entities:")
for entity, matches in findings.items():
    print(f"  {entity}: {len(matches)} occurrences")

# Scan multiple documents
batch_results = scanner.scan_documents_batch(
    file_paths=["doc1.pdf", "doc2.docx", "doc3.xlsx"],
    entities=extractor.extracted_entities,
    min_score=0.75
)

# Generate scan report
report = scanner.generate_scan_report(
    batch_results,
    output_file="scan_report.json"
)

print(f"Total matches: {report['summary']['total_matches']}")
print(f"Files with findings: {report['summary']['files_with_findings']}")
```

---

## 📈 Performance & Tuning

### Parameter Effects on Accuracy

| Parameter | Effect | Recommendation |
|-----------|--------|----------------|
| **alpha** | Balance web vs enterprise signals | 0.3-0.5 (70-50% enterprise) |
| **k** | Number of top patterns for smoothing | 30-100 (domain-dependent) |
| **iterations** | Bootstrap cycles | 5-20 (more ≈ better coverage) |
| **top_m** | Entities added per iteration | 10-50 (larger ≈ faster convergence) |
| **capitalization_threshold** | Candidate filtering | 0.1 (strict) to 0.3 (lenient) |

### Tuning Guide

```python
# For sparse enterprise domains
# (few mentions, need high recall)
extractor = EnterpriseEntityExtractor(
    entity_class="internal_projects",
    positive_seeds=seeds,
    iterations=15,      # More iterations
    top_m=50,          # Add more seeds
    alpha=0.4,         # Trust web data more
    k=100              # Strong smoothing
)

# For common entities
# (many mentions, optimize precision)
extractor = EnterpriseEntityExtractor(
    entity_class="public_products",
    positive_seeds=seeds,
    iterations=5,       # Fewer iterations needed
    top_m=10,          # Conservative seed expansion
    alpha=0.2,         # Trust enterprise data more
    k=30               # Lighter smoothing
)
```

---

## 🧪 Testing & Evaluation

### Evaluation Metrics (from paper Section 5)

```python
# Precision@N: Percentage of top-N entities that are correct
precision_at_500 = sum(correct[:500]) / 500

# Coverage: Percentage of target entities found
coverage = len(found_entities) / len(gold_standard_entities)

# Mean Reciprocal Rank (MRR): Avg rank of first correct entity
mrr = 1.0 / avg([rank for rank in correct_ranks])
```

### Baseline Comparison (from paper experiments)

On Microsoft internal forum (484k threads, 2,080 target entities):

| Method | P@500 | Coverage | Notes |
|--------|-------|----------|-------|
| NELL (baseline) | 54.2% | 31.5% | High precision, low recall |
| Count baseline | 32.1% | 18.7% | Naive frequency approach |
| Our System (Semi-NB only) | 71.3% | 68.4% | Good improvement |
| **Our System (+ SPG Smoothing)** | **82.4%** | **81.7%** | Best performance |

---

## 🐛 Troubleshooting

### Issue: "PyPDF2 not installed"
```bash
pip install PyPDF2
```

### Issue: Low accuracy with few seeds
```python
# Use more bootstrap iterations
extractor = EnterpriseEntityExtractor(
    ...,
    iterations=20,  # Increased from 10
    top_m=30        # Add more entities per round
)
```

### Issue: Too many false positives
```python
# Use stricter filtering
results = extractor.extract_from_text(text, use_spg_smoothing=True)

# Apply higher confidence threshold
purview_config = extractor.to_purview_format(
    threshold=0.75,  # Increased from 0.5
    top_n=100
)
```

### Issue: Out of memory on large corpus
```python
# Process corpus in chunks
for i in range(0, len(texts), 10):
    chunk = texts[i:i+10]
    extractor.extract_from_text('\n'.join(chunk))
```

---

## 📚 Research Paper References

Key sections and algorithms implemented:

- **Section 3.1**: Candidate Pool Generation (noun phrase extraction + capitalization filtering)
- **Section 3.2**: Pattern Extraction (±1 window lexico-syntactic patterns)
- **Section 3.3**: Semi-supervised Naive Bayes scoring (Multinomial NB with smoothing)
- **Algorithm 1**: Bootstrap iterations (iterative seed expansion)
- **Section 4.1**: Semantic Pattern Graph construction (from web bigram data)
- **Section 4.2**: Pattern smoothing using ISG_wS (Induced Smoothing Graph with Seeds)
- **Section 5**: Experiments and evaluation metrics

---

## 🔐 Security Considerations

### For Production Use

1. **Authentication**
   - Use Azure Key Vault for credentials
   - Implement service principal authentication
   - Audit all access to sensitive data

2. **Data Handling**
   - Process documents in isolated environments
   - Implement data retention policies
   - Log all entity detections

3. **Purview Integration**
   - Use managed identities where possible
   - Implement role-based access control (RBAC)
   - Monitor custom SIT performance

### Example: Secure Purview Integration

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

# Use managed identity
credential = DefaultAzureCredential()
vault_url = "https://your-keyvault.vault.azure.net"
client = SecretClient(vault_url=vault_url, credential=credential)

# Retrieve credentials securely
tenant_id = client.get_secret("purview-tenant-id").value
client_id = client.get_secret("purview-client-id").value
client_secret = client.get_secret("purview-client-secret").value

# Use with PurviewAPIClient
purview = PurviewAPIClient(tenant_id, client_id, client_secret)
```

---

## 📝 License & Citation

This implementation is based on the research paper:

```bibtex
@inproceedings{tao2015leveraging,
  title={Leveraging pattern semantics for extracting entities in enterprises},
  author={Tao, Fangbo and Zhao, Bo and Fuxman, Ariel and Li, Yang and Han, Jiawei},
  booktitle={Proceedings of the 24th International Conference on World Wide Web},
  pages={1078--1088},
  year={2015},
  organization={ACM}
}
```

---

## 🤝 Contributing & Support

For issues, questions, or improvements:
1. Review the paper section references in comments
2. Check the troubleshooting section
3. Examine parameter tuning guides

---

## 📞 Contact & Questions

For questions about the implementation or paper methodology, refer to:
- Original paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC4688019/
- Microsoft Purview docs: https://learn.microsoft.com/en-us/microsoft-365/compliance/purview-compliance-center
- Azure Purview API: https://learn.microsoft.com/en-us/rest/api/purview/
