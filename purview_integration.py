# Purview Integration & Implementation Guide
# Using Semantic Pattern Graph Entity Extraction with Microsoft Purview

import json
import xml.etree.ElementTree as ET
from typing import List, Dict, Any
import requests


# ============================================================================
# PURVIEW CUSTOM SENSITIVE INFORMATION TYPE (SIT) BUILDER
# ============================================================================

class PurviewSITBuilder:
    """
    Converts extracted entities to Microsoft Purview Custom Sensitive Information Type format.
    Supports both XML (for upload) and JSON (for API) formats.
    """
    
    def __init__(self, entity_type_name: str, publisher: str = "Custom"):
        """
        Args:
            entity_type_name: Name of the SIT (e.g., "ProjectNames", "ProductNames")
            publisher: Publisher name for the SIT
        """
        self.entity_type_name = entity_type_name
        self.publisher = publisher
    
    def build_xml_sit(self,
                     entities: Dict[str, float],
                     patterns: Dict[str, float],
                     confidence_level: str = "High",
                     min_confidence: float = 0.5) -> str:
        """
        Build XML representation of Custom SIT for Purview import.
        
        Format: Microsoft Purview Custom Sensitive Information Type XML
        
        Args:
            entities: Dictionary of entities and their scores
            patterns: Dictionary of patterns and their scores
            confidence_level: Confidence level for the SIT
            min_confidence: Minimum confidence threshold
            
        Returns:
            XML string ready for Purview import
        """
        # Filter entities by minimum confidence
        high_confidence_entities = [
            e for e, score in entities.items() 
            if score >= min_confidence
        ]
        
        # Build XML structure
        root = ET.Element('RulePackage', {
            'xmlns': 'http://schemas.microsoft.com/office/2011/mce'
        })
        
        # Metadata
        metadata = ET.SubElement(root, 'Metadata')
        ET.SubElement(metadata, 'Item', {'key': 'DisplayName'}).text = self.entity_type_name
        ET.SubElement(metadata, 'Item', {'key': 'Description'}).text = \
            f"Custom SIT for detecting {self.entity_type_name} using semantic pattern matching"
        ET.SubElement(metadata, 'Item', {'key': 'Version'}).text = "1.0"
        
        # Rule store
        rule_store = ET.SubElement(root, 'RuleStore')
        
        # Entity
        entity = ET.SubElement(rule_store, 'Entity', {
            'id': self.entity_type_name,
            'pattern': '|'.join(high_confidence_entities[:100])  # Limit to 100 entities
        })
        
        # Patterns
        for pattern, score in list(sorted(patterns.items(), 
                                         key=lambda x: x[1], reverse=True))[:20]:
            ET.SubElement(entity, 'Pattern', {
                'type': 'regex',
                'value': self._escape_pattern(pattern)
            })
        
        # Rules
        rules = ET.SubElement(root, 'Rules')
        rule = ET.SubElement(rules, 'Rule', {
            'id': f'{self.entity_type_name}_Rule',
            'priority': '100',
            'endorsed': 'true'
        })
        
        # Rule definition
        definition = ET.SubElement(rule, 'Definition')
        pattern_elem = ET.SubElement(definition, 'Pattern', {
            'confidenceLevel': confidence_level
        })
        ET.SubElement(pattern_elem, 'Entity', {'idRef': self.entity_type_name})
        
        # Convert to pretty-printed string
        return ET.tostring(root, encoding='unicode')
    
    def build_json_sit(self,
                      entities: Dict[str, float],
                      patterns: Dict[str, float],
                      min_confidence: float = 0.5) -> Dict[str, Any]:
        """
        Build JSON representation of Custom SIT (Purview API format).
        
        Args:
            entities: Dictionary of entities and their scores
            patterns: Dictionary of patterns and their scores
            min_confidence: Minimum confidence threshold
            
        Returns:
            Dictionary representing the Custom SIT
        """
        # Filter high-confidence entities
        high_confidence = {
            e: s for e, s in entities.items() 
            if s >= min_confidence
        }
        
        sit_config = {
            "name": self.entity_type_name,
            "id": f"CUSTOM_{self.entity_type_name.upper()}",
            "pattern": {
                "keywords": list(high_confidence.keys()),
                "proximity": 300,
                "match_type": "exact",
                "case_insensitive": True
            },
            "classifications": [
                {
                    "name": "Enterprise Entity",
                    "description": f"Detected {self.entity_type_name}",
                    "confidence": "High",
                    "severity": "Medium"
                }
            ],
            "metadata": {
                "method": "Semantic Pattern Graph",
                "extraction_confidence": round(
                    sum(high_confidence.values()) / len(high_confidence), 3
                ) if high_confidence else 0,
                "entity_count": len(high_confidence),
                "pattern_count": len(patterns)
            }
        }
        
        return sit_config
    
    @staticmethod
    def _escape_pattern(pattern: str) -> str:
        """Escape pattern for regex"""
        # Remove direction indicators (+/-)
        pattern = pattern.lstrip('+-')
        # Escape regex special characters
        special_chars = r'\.+*?^${}()|[]'
        for char in special_chars:
            pattern = pattern.replace(char, f'\\{char}')
        return pattern


# ============================================================================
# PURVIEW API CLIENT
# ============================================================================

class PurviewAPIClient:
    """
    Client for interacting with Microsoft Purview APIs.
    Requires Azure authentication and appropriate permissions.
    """
    
    def __init__(self, tenant_id: str, client_id: str, client_secret: str):
        """
        Args:
            tenant_id: Azure tenant ID
            client_id: Azure app registration client ID
            client_secret: Azure app registration client secret
        """
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.token = None
        self.base_url = "https://purview.azure.com/api"
    
    def authenticate(self) -> str:
        """Get authentication token from Azure AD"""
        token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'https://purview.azure.com/.default'
        }
        
        response = requests.post(token_url, data=payload)
        if response.status_code == 200:
            self.token = response.json()['access_token']
            return self.token
        else:
            raise Exception(f"Failed to authenticate: {response.text}")
    
    def upload_custom_sit(self, sit_config: Dict[str, Any]) -> Dict:
        """
        Upload custom SIT to Purview.
        
        Args:
            sit_config: JSON SIT configuration
            
        Returns:
            API response
        """
        if not self.token:
            self.authenticate()
        
        headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
        
        url = f"{self.base_url}/sit/definitions"
        
        response = requests.post(url, json=sit_config, headers=headers)
        return response.json()
    
    def run_scan_with_custom_sit(self,
                                data_source_id: str,
                                custom_sit_id: str) -> Dict:
        """
        Run a classification scan using custom SIT.
        
        Args:
            data_source_id: ID of the data source (blob, file share, etc.)
            custom_sit_id: ID of the custom SIT to use
            
        Returns:
            Scan job details
        """
        if not self.token:
            self.authenticate()
        
        headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'dataSourceId': data_source_id,
            'scanRules': [
                {
                    'ruleId': 'ClassificationRule',
                    'classifications': [custom_sit_id]
                }
            ]
        }
        
        url = f"{self.base_url}/scans/run"
        response = requests.post(url, json=payload, headers=headers)
        
        return response.json()


# ============================================================================
# DOCUMENT SCANNER WITH PURVIEW INTEGRATION
# ============================================================================

class DocumentScannerWithPurview:
    """
    Scans documents for sensitive information using extracted entities
    and Purview custom SIT.
    """
    
    def __init__(self, extractor, purview_client: PurviewAPIClient = None):
        """
        Args:
            extractor: EnterpriseEntityExtractor instance
            purview_client: Optional PurviewAPIClient for cloud integration
        """
        self.extractor = extractor
        self.purview_client = purview_client
    
    def scan_document_local(self,
                           file_path: str,
                           entities: Dict[str, float],
                           min_score: float = 0.5) -> Dict[str, List[Dict]]:
        """
        Scan document locally for extracted entities.
        
        Args:
            file_path: Path to document file
            entities: Dictionary of extracted entities
            min_score: Minimum confidence score
            
        Returns:
            Dictionary mapping entity types to matches
        """
        # Extract text from document
        from purview_entity_extract import PDFProcessor, OfficeProcessor
        
        if file_path.endswith('.pdf'):
            processor = PDFProcessor()
        else:
            processor = OfficeProcessor()
        
        document_text = processor.extract_text(file_path)
        
        # Find entities in document
        findings = defaultdict(list)
        high_confidence_entities = [
            e for e, score in entities.items()
            if score >= min_score
        ]
        
        for entity in high_confidence_entities:
            # Case-insensitive search
            pattern = re.compile(re.escape(entity), re.IGNORECASE)
            
            for match in pattern.finditer(document_text):
                # Get context (50 chars before/after)
                start = max(0, match.start() - 50)
                end = min(len(document_text), match.end() + 50)
                context = document_text[start:end]
                
                findings[entity].append({
                    'position': match.start(),
                    'match': match.group(),
                    'context': context,
                    'confidence': entities[entity]
                })
        
        return dict(findings)
    
    def scan_documents_batch(self,
                            file_paths: List[str],
                            entities: Dict[str, float],
                            min_score: float = 0.5) -> Dict[str, Dict]:
        """
        Scan multiple documents.
        
        Args:
            file_paths: List of file paths
            entities: Dictionary of extracted entities
            min_score: Minimum confidence score
            
        Returns:
            Dictionary mapping files to findings
        """
        results = {}
        
        for file_path in file_paths:
            results[file_path] = self.scan_document_local(
                file_path, entities, min_score
            )
        
        return results
    
    def generate_scan_report(self,
                            scan_results: Dict[str, Dict],
                            output_file: str = "scan_report.json"):
        """
        Generate detailed scan report.
        
        Args:
            scan_results: Results from scan_documents_batch
            output_file: Output file path
        """
        report = {
            "summary": {
                "total_files_scanned": len(scan_results),
                "total_matches": sum(
                    len(matches) 
                    for file_matches in scan_results.values()
                    for matches in file_matches.values()
                ),
                "files_with_findings": len([
                    f for f, findings in scan_results.items()
                    if any(findings.values())
                ])
            },
            "detailed_findings": {}
        }
        
        for file_path, findings in scan_results.items():
            if findings:  # Only include files with findings
                report["detailed_findings"][file_path] = findings
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report


# ============================================================================
# EXAMPLE INTEGRATION
# ============================================================================

if __name__ == "__main__":
    # Example: Create and upload custom SIT for Microsoft projects/products
    
    # Sample extracted entities (would come from EnterpriseEntityExtractor)
    sample_entities = {
        "Visual Studio": 0.95,
        "SQL Server": 0.93,
        "Azure": 0.91,
        "Office 365": 0.89,
        "SharePoint": 0.87,
        "Windows Server": 0.86,
        "Active Directory": 0.85,
        "Outlook": 0.84,
        "Excel": 0.82,
        "PowerPoint": 0.81
    }
    
    sample_patterns = {
        "+developer": 0.92,
        "+infrastructure": 0.88,
        "-integrate": 0.85,
        "+verify": 0.80,
        "-debug": 0.78,
        "+infrastructure": 0.75
    }
    
    # Build XML SIT
    sit_builder = PurviewSITBuilder("MicrosoftProductNames")
    xml_sit = sit_builder.build_xml_sit(
        sample_entities,
        sample_patterns,
        min_confidence=0.80
    )
    
    print("XML SIT Configuration:")
    print(xml_sit[:500] + "...")
    
    # Build JSON SIT (API format)
    json_sit = sit_builder.build_json_sit(
        sample_entities,
        sample_patterns,
        min_confidence=0.80
    )
    
    print("\nJSON SIT Configuration:")
    print(json.dumps(json_sit, indent=2))
    
    # Save configurations
    with open("custom_sit_config.xml", "w") as f:
        f.write(xml_sit)
    
    with open("custom_sit_config.json", "w") as f:
        json.dump(json_sit, f, indent=2)
    
    print("\nConfigurations saved to custom_sit_config.xml and custom_sit_config.json")
    print("Ready for import into Microsoft Purview!")
