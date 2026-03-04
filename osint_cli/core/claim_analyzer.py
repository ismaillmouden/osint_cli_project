import spacy
from typing import List, Dict
from ..utils.logger import logger

class ClaimAnalyzer:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.error("spaCy model not found. Run: python -m spacy download en_core_web_sm")
            raise
        self.emotional_keywords = {"shocking", "outrageous", "unbelievable", "breaking", "explosive", "!"}

    def analyze(self, text: str) -> Dict:
        """Extract entities, detect emotional language, identify factual parts."""
        doc = self.nlp(text)
        entities = list({ent.text for ent in doc.ents if ent.label_ in {"PERSON", "ORG", "GPE", "DATE", "EVENT"}})
        
        emotional_score = sum(1 for token in doc if token.lower_ in self.emotional_keywords or "!" in token.text)
        factual_score = len([sent for sent in doc.sents if len(sent) > 5])  # heuristic

        logger.info("Claim analyzed", entities_count=len(entities), emotional_score=emotional_score)
        
        return {
            "entities": entities[:10],
            "emotional_language": emotional_score > 2,
            "factual_components": factual_score,
            "raw_text": text[:500]
        }