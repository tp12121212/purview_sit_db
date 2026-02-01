# Quick Start Guide - 5 Minute Setup

## Installation (1 minute)

```bash
# Install Python dependencies
pip install PyPDF2 python-docx openpyxl requests

# Or all at once:
pip install PyPDF2 python-docx openpyxl requests azure-identity
```

## Basic Usage (2 minutes)

```python
from purview_entity_extract import EnterpriseEntityExtractor

# Step 1: Define seed entities (examples from your domain)
seeds = ["Azure", "SQL Server", "Office 365", "SharePoint", "Visual Studio"]

# Step 2: Initialize extractor
extractor = EnterpriseEntityExtractor(
    entity_class="products",
    positive_seeds=seeds
)

# Step 3: Process documents or text
results = extractor.extract_from_documents([
    "document1.pdf",
    "document2.docx"
])

# Step 4: View results
for entity, score in list(results.items())[:10]:
    print(f"{entity}: {score:.3f}")
```

## Deploy to Purview (2 minutes)

```python
from purview_integration import PurviewSITBuilder

# Convert to Purview format
builder = PurviewSITBuilder("CustomSIT")

json_config = builder.build_json_sit(
    entities=extractor.extracted_entities,
    min_confidence=0.75
)

xml_config = builder.build_xml_sit(
    entities=extractor.extracted_entities,
    min_confidence=0.75
)

# Save for import into Purview
import json
with open("custom_sit.json", "w") as f:
    json.dump(json_config, f, indent=2)

# Upload to Purview (requires authentication)
# See README_guide.md for cloud integration
```

## Run Examples

```bash
# Run all scenarios
python example_scenarios.py

# Check results
cat scenario1_results.json
cat scan_report.json
```

---

## Common Tasks

### Extract from Documents
```python
results = extractor.extract_from_documents(["file.pdf", "file.docx"])
```

### Extract from Text
```python
results = extractor.extract_from_text("""
    Your corpus text here...
    Multiple lines...
""")
```

### Get Top Entities
```python
top_20 = dict(sorted(results.items(), key=lambda x: x[1], reverse=True)[:20])
```

### Save Results
```python
extractor.save_results("output.json")
```

### Generate Purview Config
```python
purview_config = extractor.to_purview_format(threshold=0.75, top_n=100)
```

---

## Troubleshooting

**Q: PyPDF2 not found**
```bash
pip install PyPDF2
```

**Q: Low accuracy**
- Use more seeds (≥10 entities recommended)
- Increase iterations: `iterations=15`
- Add more bootstrap: `top_m=30`

**Q: Too many false positives**
- Increase threshold: `threshold=0.80`
- Use SPG smoothing: `use_spg_smoothing=True`
- Reduce top_n in Purview: `top_n=50`

**Q: Processing large documents**
- Process in chunks
- Use `extract_from_text()` instead of full document
- Increase available memory

---

## Key Parameters

| Parameter | Default | Effect |
|-----------|---------|--------|
| `iterations` | 10 | More = better coverage, slower |
| `alpha` | 0.3 | Higher = trust web data more |
| `k` | 50 | More = stronger pattern smoothing |
| `top_m` | 20 | More = faster seed expansion |
| `threshold` | 0.5 | Higher = fewer false positives |

---

## Next Steps

1. Read `README_guide.md` for detailed documentation
2. Review `example_scenarios.py` for 5 different use cases
3. Check paper implementation details in code comments
4. Deploy custom SIT to your Purview environment
5. Run scans on your document repositories

---

## Resources

- **Paper**: https://pmc.ncbi.nlm.nih.gov/articles/PMC4688019/
- **Purview Docs**: https://learn.microsoft.com/microsoft-365/compliance/
- **Code Examples**: See `example_scenarios.py`
- **Full Guide**: See `README_guide.md`

---

## Support

For issues:
1. Check README_guide.md troubleshooting section
2. Review paper sections referenced in code
3. Examine parameter tuning guide
4. Check example scenarios for similar use case

---

**Ready to extract entities? Start with:**

```python
python example_scenarios.py
```

Then modify `scenario_microsoft_projects()` with your own seeds and corpus.
