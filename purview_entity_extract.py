# Enterprise Entity Extraction for Microsoft Purview
# Based on: "Leveraging Pattern Semantics for Extracting Entities in Enterprises"
# Paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC4688019/
#
# Implements semantic pattern graph approach for sensitive data detection in:
# - PDF documents
# - Office files (Word, Excel, PowerPoint)
# - Scanned/OCR'd documents

import re
import json
import logging
from typing import List, Dict, Set, Tuple, Optional
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
from pathlib import Path
import math
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Entity:
    """Represents a candidate entity from corpus"""
    text: str
    entity_class: str
    score: float = 0.0
    patterns: List[str] = None
    context: str = ""
    source_doc: str = ""
    
    def __post_init__(self):
        if self.patterns is None:
            self.patterns = []


@dataclass
class Pattern:
    """Represents a lexico-syntactic pattern"""
    pattern: str  # e.g., "+developer", "-existing"
    position: str  # "before" or "after"
    word: str  # the actual word
    frequency_positive: int = 0
    frequency_negative: int = 0
    score: float = 0.0
    
    def __hash__(self):
        return hash(self.pattern)


@dataclass
class PatternRelation:
    """Represents semantic relation between two patterns"""
    pattern_p: str
    pattern_q: str
    s_p_to_q: float  # S_p→q = |E_p ∩ E_q| / |E_p|
    s_q_to_p: float  # S_q→p = |E_p ∩ E_q| / |E_q|
    relation_type: str  # "belonging", "equal", "independent"


# ============================================================================
# DOCUMENT PROCESSING
# ============================================================================

class DocumentProcessor(ABC):
    """Abstract base class for document processing"""
    
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """Extract text from document"""
        pass


class PDFProcessor(DocumentProcessor):
    """Process PDF documents"""
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from PDF using pypdf"""
        try:
            import PyPDF2
            text = ""
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except ImportError:
            logger.warning("PyPDF2 not installed. Install with: pip install PyPDF2")
            return ""


class OfficeProcessor(DocumentProcessor):
    """Process Office documents (DOCX, XLSX, PPTX)"""
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from Office files using python-docx"""
        try:
            from docx import Document
            from openpyxl import load_workbook
            
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.docx':
                doc = Document(file_path)
                return '\n'.join([p.text for p in doc.paragraphs])
            
            elif file_ext == '.xlsx':
                wb = load_workbook(file_path)
                text = ""
                for sheet in wb.sheetnames:
                    ws = wb[sheet]
                    for row in ws.iter_rows(values_only=True):
                        text += ' '.join([str(cell) if cell else "" for cell in row]) + "\n"
                return text
            
            else:
                logger.warning(f"Unsupported Office format: {file_ext}")
                return ""
        
        except ImportError:
            logger.warning("python-docx/openpyxl not installed. Install with: pip install python-docx openpyxl")
            return ""


# ============================================================================
# CANDIDATE POOL GENERATION (Section 3.1)
# ============================================================================

class CandidatePoolGenerator:
    """
    Generates candidate entities from enterprise corpus.
    Section 3.1: Generation of Candidate Pool
    """
    
    def __init__(self, capitalization_threshold: float = 0.1):
        """
        Args:
            capitalization_threshold: threshold for capitalized ratio
                                     (|C_t| / (|C_t| + |U_t|) <= threshold)
        """
        self.capitalization_threshold = capitalization_threshold
        self.pos_pattern = re.compile(r'\b([A-Z][a-z]*(?:\s+[A-Z][a-z]*)*)\b')
    
    def extract_candidates(self, text: str) -> List[str]:
        """
        Extract noun phrases that are capitalized at least once.
        
        Args:
            text: Enterprise corpus text
            
        Returns:
            List of candidate entities
        """
        candidates = set()
        lines = text.split('\n')
        
        for line in lines:
            # Extract capitalized phrases (2-4 words)
            words = line.split()
            for i in range(len(words)):
                for length in range(1, 5):  # 1-4 word phrases
                    if i + length <= len(words):
                        phrase = ' '.join(words[i:i+length])
                        # Check if phrase contains capitalized words
                        if any(w[0].isupper() for w in phrase.split()):
                            candidates.add(phrase)
        
        return list(candidates)
    
    def filter_by_capitalization(self, 
                                 candidates: List[str], 
                                 text: str) -> Tuple[List[str], Set[str]]:
        """
        Filter candidates by capitalization ratio.
        Automatically generate negative seeds.
        
        Args:
            candidates: List of candidate entities
            text: Enterprise corpus text
            
        Returns:
            (filtered_candidates, negative_seeds)
        """
        filtered = []
        negative_seeds = set()
        
        for candidate in candidates:
            # Count capitalized vs total mentions
            pattern = re.compile(r'\b' + re.escape(candidate) + r'\b', re.IGNORECASE)
            total_count = len(pattern.findall(text))
            
            # Count capitalized mentions
            cap_pattern = re.compile(r'\b' + re.escape(candidate) + r'\b')
            cap_count = len(cap_pattern.findall(text))
            
            if total_count > 0:
                cap_ratio = cap_count / total_count
                
                if cap_ratio > self.capitalization_threshold:
                    filtered.append(candidate)
                else:
                    negative_seeds.add(candidate)
        
        return filtered, negative_seeds


# ============================================================================
# PATTERN EXTRACTION (Section 3.2)
# ============================================================================

class PatternExtractor:
    """
    Extracts lexico-syntactic patterns from corpus.
    Section 3.2: Generation of Patterns
    """
    
    WINDOW_SIZE = 1  # One word before/after entity
    STOP_WORDS = {'a', 'an', 'the', 'is', 'are', 'was', 'be', 'been'}
    
    def __init__(self, window_size: int = 1):
        self.window_size = window_size
    
    def extract_patterns(self, text: str, candidates: List[str]) -> Dict[str, List[Pattern]]:
        """
        Extract patterns from context around entities.
        
        Args:
            text: Corpus text
            candidates: List of candidate entities
            
        Returns:
            Dictionary mapping patterns to Pattern objects
        """
        patterns = defaultdict(list)
        words = text.split()
        
        for candidate in candidates:
            candidate_lower = candidate.lower()
            
            for i, word in enumerate(words):
                if word.lower() == candidate_lower or word == candidate:
                    # Extract before pattern
                    if i > 0:
                        before_word = words[i - 1].lower()
                        if before_word not in self.STOP_WORDS:
                            pattern_str = f"-{before_word}"
                            patterns[pattern_str].append(
                                Pattern(pattern=pattern_str, position="before", 
                                       word=before_word)
                            )
                    
                    # Extract after pattern
                    if i < len(words) - 1:
                        after_word = words[i + 1].lower()
                        if after_word not in self.STOP_WORDS:
                            pattern_str = f"+{after_word}"
                            patterns[pattern_str].append(
                                Pattern(pattern=pattern_str, position="after", 
                                       word=after_word)
                            )
        
        return patterns
    
    def deduplicate_patterns(self, 
                            patterns: Dict[str, List[Pattern]]) -> Dict[str, Pattern]:
        """Deduplicate and aggregate pattern statistics"""
        deduplicated = {}
        
        for pattern_str, pattern_list in patterns.items():
            deduplicated[pattern_str] = pattern_list[0]
            deduplicated[pattern_str].frequency_positive = len(pattern_list)
        
        return deduplicated


# ============================================================================
# SEMI-SUPERVISED NAIVE BAYES (Section 3.3)
# ============================================================================

class SemiSupervisedNB:
    """
    Semi-supervised Naive Bayes classifier for pattern scoring.
    Section 3.3: Scoring Patterns using Semi-supervised NB
    Algorithm 1: Semi-NB for Enterprise Entity Extraction
    """
    
    def __init__(self, 
                 positive_seeds: List[str],
                 negative_seeds: Set[str],
                 iterations: int = 10,
                 top_m: int = 20):
        """
        Args:
            positive_seeds: Seed entities marked as target class
            negative_seeds: Seed entities marked as non-target
            iterations: Number of bootstrap iterations
            top_m: Top M entities to add per iteration
        """
        self.positive_seeds = set(positive_seeds)
        self.negative_seeds = negative_seeds
        self.iterations = iterations
        self.top_m = top_m
        
        # Pattern scores: R(f) ∈ [-1, 1]
        self.pattern_scores = {}
        
        # Entity scores: T(e)
        self.entity_scores = {}
    
    def score_patterns(self, 
                      patterns: Dict[str, Pattern],
                      entity_pattern_map: Dict[str, Set[str]]) -> Dict[str, float]:
        """
        Calculate pattern scores using Semi-Supervised NB.
        
        Score formula: R(f) = λ(log P(f|+) − log P(f|−))
        
        Args:
            patterns: Dictionary of patterns
            entity_pattern_map: Maps entities to their patterns
            
        Returns:
            Dictionary of pattern scores
        """
        scores = {}
        
        for pattern_str, pattern_obj in patterns.items():
            # Count occurrences with positive and negative seeds
            pos_count = 0
            neg_count = 0
            
            for entity, entity_patterns in entity_pattern_map.items():
                if pattern_str in entity_patterns:
                    if entity in self.positive_seeds:
                        pos_count += 1
                    elif entity in self.negative_seeds:
                        neg_count += 1
            
            # Smoothed counts
            total_patterns = len(patterns)
            p_f_pos = (pos_count + 1) / (len(self.positive_seeds) + total_patterns)
            p_f_neg = (neg_count + 1) / (len(self.negative_seeds) + total_patterns)
            
            # Calculate log odds
            if p_f_pos > 0 and p_f_neg > 0:
                log_odds = math.log(p_f_pos) - math.log(p_f_neg)
            else:
                log_odds = 0
            
            # Normalize to [-1, 1]
            scores[pattern_str] = max(-1.0, min(1.0, log_odds))
        
        return scores
    
    def score_entities(self,
                      candidates: List[str],
                      patterns: Dict[str, Pattern],
                      entity_pattern_map: Dict[str, Set[str]]) -> Dict[str, float]:
        """
        Calculate entity scores using Naive Bayes.
        
        Score formula: T(e) = ∑_f S(e,f) · R(f) + c
        
        Args:
            candidates: List of candidate entities
            patterns: Dictionary of patterns with scores
            entity_pattern_map: Maps entities to their patterns
            
        Returns:
            Dictionary of entity scores
        """
        scores = {}
        pattern_scores = self.pattern_scores
        
        for entity in candidates:
            entity_score = 0.0
            entity_patterns = entity_pattern_map.get(entity, set())
            
            for pattern_str in entity_patterns:
                if pattern_str in pattern_scores:
                    # S(e,f) = log(count(e,f) + 1)
                    s_ef = math.log(1 + 1)  # count = 1 per pattern
                    r_f = pattern_scores[pattern_str]
                    entity_score += s_ef * r_f
            
            scores[entity] = entity_score
        
        return scores
    
    def bootstrap_iterations(self,
                            candidates: List[str],
                            patterns: Dict[str, Pattern],
                            entity_pattern_map: Dict[str, Set[str]]) -> Tuple[Dict[str, float], Dict[str, float]]:
        """
        Execute semi-supervised bootstrap iterations (Algorithm 1).
        
        Iteratively add top-M positive/negative entities to seed set
        and re-score patterns.
        
        Args:
            candidates: List of candidate entities
            patterns: Dictionary of patterns
            entity_pattern_map: Maps entities to their patterns
            
        Returns:
            (entity_scores, pattern_scores)
        """
        for iteration in range(self.iterations):
            logger.info(f"Bootstrap iteration {iteration + 1}/{self.iterations}")
            
            # Score patterns with current seed set
            self.pattern_scores = self.score_patterns(patterns, entity_pattern_map)
            
            # Score entities
            entity_scores = self.score_entities(candidates, patterns, entity_pattern_map)
            
            # Add top M positive entities to seed set
            sorted_entities = sorted(entity_scores.items(), key=lambda x: x[1], reverse=True)
            for entity, _ in sorted_entities[:self.top_m]:
                self.positive_seeds.add(entity)
            
            # Add top M negative entities
            for entity, _ in sorted_entities[-self.top_m:]:
                self.negative_seeds.add(entity)
        
        return entity_scores, self.pattern_scores


# ============================================================================
# SEMANTIC PATTERN GRAPH (Section 4)
# ============================================================================

class SemanticPatternGraph:
    """
    Semantic Pattern Graph for understanding pattern semantics.
    Section 4: Semantic Pattern Graph
    Section 4.1: SPG Construction
    """
    
    def __init__(self, web_bigram_data: Optional[Dict[str, Dict[str, int]]] = None):
        """
        Args:
            web_bigram_data: Web bigram counts from Microsoft Web N-gram or similar
                            Format: {pattern: {entity: count}}
        """
        self.web_bigram_data = web_bigram_data or {}
        self.edges = {}  # (p, q) -> PatternRelation
        self.patterns = set()
    
    def build_from_web_data(self, 
                           patterns: List[str],
                           entities: List[str],
                           pmi_threshold: float = 0.1) -> 'SemanticPatternGraph':
        """
        Build SPG from web bigram data.
        
        Edge weight calculation:
        S_p→q = |E_p ∩ E_q| / |E_p|
        
        Args:
            patterns: List of patterns to include
            entities: List of entities (for filtering by Anti-Semantic-Drifting)
            pmi_threshold: PMI threshold for filtering bigrams
            
        Returns:
            Self for chaining
        """
        self.patterns = set(patterns)
        
        # Build entity sets for each pattern from web data
        pattern_entities = defaultdict(set)
        
        for pattern in patterns:
            if pattern in self.web_bigram_data:
                for entity, count in self.web_bigram_data[pattern].items():
                    # Filter by domain (Anti-Semantic-Drifting)
                    if entity in entities:
                        pattern_entities[pattern].add(entity)
        
        # Build complete directed graph
        patterns_list = list(patterns)
        for i, p in enumerate(patterns_list):
            for q in patterns_list:
                if p != q:
                    # Calculate edge weights
                    e_p = pattern_entities.get(p, set())
                    e_q = pattern_entities.get(q, set())
                    
                    if len(e_p) > 0 and len(e_q) > 0:
                        intersection = len(e_p & e_q)
                        s_p_to_q = intersection / len(e_p)
                        s_q_to_p = intersection / len(e_q)
                        
                        # Determine relation type
                        if s_p_to_q > 0.7 and s_q_to_p < 0.3:
                            relation = "belonging"  # q belongs to p
                        elif s_p_to_q > 0.6 and s_q_to_p > 0.6:
                            relation = "equal"
                        else:
                            relation = "independent"
                        
                        self.edges[(p, q)] = PatternRelation(
                            pattern_p=p,
                            pattern_q=q,
                            s_p_to_q=s_p_to_q,
                            s_q_to_p=s_q_to_p,
                            relation_type=relation
                        )
        
        logger.info(f"Built SPG with {len(patterns)} patterns and {len(self.edges)} edges")
        return self
    
    def get_relation(self, pattern_p: str, pattern_q: str) -> Optional[PatternRelation]:
        """Get relationship between two patterns"""
        return self.edges.get((pattern_p, pattern_q))
    
    def visualize_pattern_layers(self, top_k: int = 10) -> Dict[str, List[str]]:
        """
        Visualize SPG layers (Type I/II/III patterns).
        
        Returns:
            Dictionary with layer -> patterns mapping
        """
        # Calculate pattern generality (in-degree / out-degree)
        pattern_generality = defaultdict(float)
        
        for (p, q), relation in self.edges.items():
            # More specific patterns have higher scores
            pattern_generality[p] += relation.s_p_to_q
            pattern_generality[q] += (1 - relation.s_q_to_p)
        
        # Sort by generality
        sorted_patterns = sorted(pattern_generality.items(), 
                                key=lambda x: x[1], reverse=True)
        
        layers = {
            "type_i_central": [p for p, _ in sorted_patterns[:top_k]],
            "type_ii_general": [p for p, _ in sorted_patterns[top_k:top_k*2]],
            "type_iii_sparse": [p for p, _ in sorted_patterns[top_k*2:top_k*3]]
        }
        
        return layers


# ============================================================================
# PATTERN SMOOTHING (Section 4.2)
# ============================================================================

class PatternSmoother:
    """
    Smooth pattern scores using Semantic Pattern Graph.
    Section 4.2: Smoothing Algorithm
    """
    
    def __init__(self, spg: SemanticPatternGraph, alpha: float = 0.3, k: int = 50):
        """
        Args:
            spg: Semantic Pattern Graph
            alpha: Balance between enterprise signals (1-α) and web signals (α)
            k: Number of top patterns to use as seeds
        """
        self.spg = spg
        self.alpha = alpha
        self.k = k
    
    def smooth_patterns(self, 
                       pattern_scores: Dict[str, float]) -> Dict[str, float]:
        """
        Smooth pattern scores using ISG_wS (Induced Smoothing Graph with Seeds).
        
        Formula: R'(q) = (1-α) R(q) + α · SF(q)
        where SF(q) = (1/K) ∑_{p∈top-K} T_{p→q} · R(p)
        
        Args:
            pattern_scores: Original pattern scores from Semi-NB
            
        Returns:
            Smoothed pattern scores
        """
        # Select top-K patterns as seeds
        sorted_patterns = sorted(pattern_scores.items(), 
                                key=lambda x: x[1], reverse=True)
        top_k_patterns = [p for p, _ in sorted_patterns[:self.k]]
        
        smoothed_scores = {}
        
        for pattern_q in pattern_scores.keys():
            original_score = pattern_scores[pattern_q]
            
            # Calculate smoothing factor
            smoothing_factor = 0.0
            
            for pattern_p in top_k_patterns:
                relation = self.spg.get_relation(pattern_p, pattern_q)
                if relation:
                    # T_{p→q} = κ · (S_{q→p} − S_{p→q}) · S_{p→q} · S_{q→p}
                    # κ = 4 (normalization constant)
                    kappa = 4.0
                    t_p_to_q = kappa * (relation.s_q_to_p - relation.s_p_to_q) * \
                               relation.s_p_to_q * relation.s_q_to_p
                    
                    # Normalize to [-1, 1]
                    t_p_to_q = max(-1.0, min(1.0, t_p_to_q))
                    
                    smoothing_factor += t_p_to_q * pattern_scores[pattern_p]
            
            # Average smoothing factor
            smoothing_factor = (smoothing_factor / self.k) if self.k > 0 else 0.0
            
            # Combine original and smoothed scores
            smoothed_score = (1 - self.alpha) * original_score + \
                            self.alpha * smoothing_factor
            
            smoothed_scores[pattern_q] = smoothed_score
        
        return smoothed_scores


# ============================================================================
# MAIN ORCHESTRATOR
# ============================================================================

class EnterpriseEntityExtractor:
    """
    Main orchestrator for enterprise entity extraction pipeline.
    Implements full workflow from Tao et al. paper.
    """
    
    def __init__(self, 
                 entity_class: str,
                 positive_seeds: List[str],
                 capitalization_threshold: float = 0.1,
                 iterations: int = 10,
                 top_m: int = 20,
                 alpha: float = 0.3,
                 k: int = 50):
        """
        Args:
            entity_class: Name of entity class to extract (e.g., "projects")
            positive_seeds: Seed entities for bootstrapping
            capitalization_threshold: Threshold for candidate filtering
            iterations: Bootstrap iterations
            top_m: Top-M entities per iteration
            alpha: Smoothing balance parameter
            k: Top-K patterns for SPG smoothing
        """
        self.entity_class = entity_class
        self.positive_seeds = positive_seeds
        
        # Initialize components
        self.candidate_generator = CandidatePoolGenerator(capitalization_threshold)
        self.pattern_extractor = PatternExtractor()
        
        # Auto-generate negative seeds
        self.negative_seeds = set()
        
        self.nb_classifier = SemiSupervisedNB(
            positive_seeds=positive_seeds,
            negative_seeds=self.negative_seeds,
            iterations=iterations,
            top_m=top_m
        )
        
        self.spg = None
        self.smoother = None
        
        self.alpha = alpha
        self.k = k
        
        # Results
        self.extracted_entities = {}
        self.pattern_scores = {}
        self.entity_scores = {}
    
    def extract_from_documents(self, 
                              file_paths: List[str],
                              use_spg_smoothing: bool = True) -> Dict[str, float]:
        """
        Extract entities from documents (PDFs, Office files, etc.).
        
        Args:
            file_paths: Paths to document files
            use_spg_smoothing: Whether to apply SPG smoothing
            
        Returns:
            Dictionary of extracted entities and their scores
        """
        # Step 1: Extract text from documents
        logger.info(f"Processing {len(file_paths)} documents...")
        corpus_text = ""
        
        for file_path in file_paths:
            logger.info(f"Processing: {file_path}")
            
            if file_path.endswith('.pdf'):
                processor = PDFProcessor()
            else:
                processor = OfficeProcessor()
            
            text = processor.extract_text(file_path)
            corpus_text += text + "\n"
        
        # Execute extraction pipeline
        return self.extract_from_text(corpus_text, use_spg_smoothing)
    
    def extract_from_text(self, 
                         text: str,
                         use_spg_smoothing: bool = True,
                         web_bigram_data: Optional[Dict] = None) -> Dict[str, float]:
        """
        Extract entities from text corpus.
        
        Args:
            text: Enterprise corpus text
            use_spg_smoothing: Whether to apply SPG smoothing
            web_bigram_data: Optional web bigram data for SPG construction
            
        Returns:
            Dictionary of extracted entities and scores
        """
        logger.info("Step 1: Generating candidate pool...")
        candidates = self.candidate_generator.extract_candidates(text)
        candidates, auto_neg_seeds = self.candidate_generator.filter_by_capitalization(
            candidates, text
        )
        self.negative_seeds.update(auto_neg_seeds)
        self.nb_classifier.negative_seeds = self.negative_seeds
        
        logger.info(f"Found {len(candidates)} candidate entities")
        logger.info(f"Auto-generated {len(self.negative_seeds)} negative seeds")
        
        # Step 2: Extract patterns
        logger.info("Step 2: Extracting patterns...")
        patterns = self.pattern_extractor.extract_patterns(text, candidates)
        patterns = self.pattern_extractor.deduplicate_patterns(patterns)
        
        logger.info(f"Extracted {len(patterns)} unique patterns")
        
        # Step 3: Build entity-pattern map
        logger.info("Step 3: Building entity-pattern map...")
        entity_pattern_map = self._build_entity_pattern_map(text, candidates, patterns)
        
        # Step 4: Semi-supervised NB scoring
        logger.info("Step 4: Running semi-supervised NB...")
        entity_scores, pattern_scores = self.nb_classifier.bootstrap_iterations(
            candidates, patterns, entity_pattern_map
        )
        
        # Step 5: SPG smoothing (optional)
        if use_spg_smoothing and web_bigram_data:
            logger.info("Step 5: Building Semantic Pattern Graph...")
            self.spg = SemanticPatternGraph(web_bigram_data)
            self.spg.build_from_web_data(
                list(patterns.keys()),
                candidates
            )
            
            logger.info("Step 6: Smoothing pattern scores...")
            self.smoother = PatternSmoother(self.spg, self.alpha, self.k)
            pattern_scores = self.smoother.smooth_patterns(pattern_scores)
            
            # Re-score entities with smoothed patterns
            logger.info("Step 7: Re-scoring entities with smoothed patterns...")
            entity_scores = self.nb_classifier.score_entities(
                candidates, patterns, entity_pattern_map
            )
        
        # Store results
        self.extracted_entities = entity_scores
        self.pattern_scores = pattern_scores
        self.entity_scores = entity_scores
        
        # Sort by score
        sorted_entities = sorted(entity_scores.items(), 
                                key=lambda x: x[1], reverse=True)
        
        logger.info(f"Extracted {len(sorted_entities)} candidate entities")
        logger.info(f"Top 10 entities:\n{json.dumps({e[0]: round(e[1], 3) for e in sorted_entities[:10]}, indent=2)}")
        
        return dict(sorted_entities)
    
    def _build_entity_pattern_map(self,
                                 text: str,
                                 candidates: List[str],
                                 patterns: Dict[str, Pattern]) -> Dict[str, Set[str]]:
        """Build mapping of entities to their patterns"""
        entity_pattern_map = defaultdict(set)
        words = text.split()
        
        for candidate in candidates:
            for i, word in enumerate(words):
                if word.lower() == candidate.lower() or word == candidate:
                    # Add before patterns
                    if i > 0:
                        before_word = words[i - 1].lower()
                        pattern_str = f"-{before_word}"
                        if pattern_str in patterns:
                            entity_pattern_map[candidate].add(pattern_str)
                    
                    # Add after patterns
                    if i < len(words) - 1:
                        after_word = words[i + 1].lower()
                        pattern_str = f"+{after_word}"
                        if pattern_str in patterns:
                            entity_pattern_map[candidate].add(pattern_str)
        
        return dict(entity_pattern_map)
    
    def to_purview_format(self, 
                         threshold: float = 0.5,
                         top_n: int = 100) -> Dict:
        """
        Convert extracted entities to Microsoft Purview custom SIT format.
        
        Args:
            threshold: Score threshold for including entities
            top_n: Maximum number of entities to include
            
        Returns:
            Dictionary in Purview SIT format (can be converted to XML/JSON)
        """
        # Filter by threshold and top-N
        filtered = [(e, s) for e, s in self.extracted_entities.items() if s >= threshold]
        filtered = filtered[:top_n]
        
        sit_config = {
            "entityType": f"CUSTOM_{self.entity_class.upper()}",
            "description": f"Custom sensitive information type for {self.entity_class}",
            "keywords": [e for e, _ in filtered],
            "patterns": list(set(self.pattern_scores.keys())),
            "method": "Semantic Pattern Graph",
            "parameters": {
                "alpha": self.alpha,
                "k": self.k,
                "threshold": threshold
            },
            "extracted_entities": {
                entity: {
                    "score": round(score, 3),
                    "patterns": list(self.entity_pattern_map.get(entity, []))
                }
                for entity, score in filtered
            }
        }
        
        return sit_config
    
    def save_results(self, output_path: str):
        """Save extraction results to JSON"""
        results = {
            "entity_class": self.entity_class,
            "entity_count": len(self.extracted_entities),
            "pattern_count": len(self.pattern_scores),
            "extracted_entities": {
                entity: round(score, 3)
                for entity, score in sorted(
                    self.extracted_entities.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            },
            "pattern_scores": {
                pattern: round(score, 3)
                for pattern, score in sorted(
                    self.pattern_scores.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            },
            "top_patterns": [
                {"pattern": p, "score": round(s, 3)}
                for p, s in sorted(
                    self.pattern_scores.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:20]
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Results saved to {output_path}")


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Example: Extract "projects" entities from Microsoft Q/A forum
    # (as in the paper)
    
    positive_seeds = [
        "office",
        "windows xp",
        "visual studio",
        "sql server",
        "office 365",
        "silverlight",
        "sharepoint 2013",
        "windows 8",
        "windows 7",
        "biztalk",
        "active directory",
        "asp",
        "azure",
        "outlook"
    ]
    
    # Example corpus (simplified)
    example_corpus = """
    We are developing a new feature in Visual Studio.
    The project uses Office 365 for collaboration.
    SQL Server handles database operations.
    Our team integrates with Azure cloud services.
    Windows 7 and Windows 8 are supported platforms.
    ASP developers are debugging the code.
    The infrastructure uses Active Directory.
    Office is the main productivity suite.
    We verify the code before release.
    New projects require infrastructure setup.
    Existing systems need to be migrated.
    """
    
    # Initialize extractor
    extractor = EnterpriseEntityExtractor(
        entity_class="projects",
        positive_seeds=positive_seeds,
        iterations=5,
        top_m=10,
        alpha=0.3,
        k=10
    )
    
    # Extract from text
    results = extractor.extract_from_text(example_corpus, use_spg_smoothing=False)
    
    # Display results
    print("\n" + "="*60)
    print("EXTRACTED ENTITIES")
    print("="*60)
    for entity, score in list(results.items())[:20]:
        print(f"{entity:30s} -> {score:7.3f}")
    
    # Convert to Purview format
    purview_config = extractor.to_purview_format(threshold=0.0, top_n=50)
    print("\n" + "="*60)
    print("PURVIEW SIT FORMAT")
    print("="*60)
    print(json.dumps(purview_config, indent=2)[:500] + "...")
    
    # Save results
    extractor.save_results("extraction_results.json")
