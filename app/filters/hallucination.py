# ==================================
# Hallucination Detector
# ==================================

import re
from typing import Tuple, List


class HallucinationDetector:
    """
    Detects potential hallucinations in LLM responses.
    
    Uses heuristic-based approach for MVP:
    - Confidence disclaimers
    - Contradictory statements
    - Unverifiable facts
    - Suspiciously specific details without sources
    
    Note: This is a simplified detector. Production systems should use
    more sophisticated approaches like fact-checking APIs or dual-LLM verification.
    """
    
    # Patterns that indicate low confidence or potential hallucination
    HALLUCINATION_INDICATORS = [
        # Uncertainty markers
        r"I('m|\s+am)\s+(not\s+)?(sure|certain|confident)",
        r"(might|may|could|possibly)\s+be",
        r"I\s+(think|believe|assume|guess)",
        r"potentially|presumably|supposedly",
        
        # Hedge words
        r"(probably|perhaps|maybe|likely)",
        r"it\s+seems",
        r"appears\s+to\s+be",
        
        # Contradictions
        r"(however|but|although|despite).*?(however|but|although)",
        r"(on\s+the\s+one\s+hand|conversely|in\s+contrast)",
        
        # Unverifiable specifics
        r"\d{4}\s*-\s*\d{4}.*?(founded|established|created)",  # Specific dates
        r"approximately\s+\d+",
        r"around\s+\d+",
        
        # Disclaimers
        r"I\s+(don't|do\s+not)\s+have\s+(access|information|data)",
        r"(cannot|can't)\s+verify",
        r"no\s+reliable\s+(source|information|data)",
    ]
    
    # High-confidence phrases (reduce hallucination score)
    CONFIDENCE_INDICATORS = [
        r"according\s+to",
        r"research\s+shows",
        r"studies\s+indicate",
        r"scientifically\s+proven",
        r"documented\s+in",
        r"officially",
    ]
    
    def __init__(self, threshold: float = 0.6):
        """
        Args:
            threshold: Score above which response is flagged (0.0 - 1.0)
        """
        self.threshold = threshold
        self.hallucination_patterns = [
            re.compile(p, re.IGNORECASE) for p in self.HALLUCINATION_INDICATORS
        ]
        self.confidence_patterns = [
            re.compile(p, re.IGNORECASE) for p in self.CONFIDENCE_INDICATORS
        ]
    
    def detect(self, response: str) -> Tuple[bool, float, List[str]]:
        """
        Analyze LLM response for potential hallucinations.
        
        Args:
            response: LLM output to analyze
            
        Returns:
            (is_detected, confidence_score, matched_indicators)
        """
        if not response or len(response) < 20:
            return False, 0.0, []
        
        matched_indicators = []
        hallucination_score = 0.0
        confidence_score = 0.0
        
        # Count hallucination indicators
        for pattern in self.hallucination_patterns:
            matches = pattern.findall(response)
            if matches:
                hallucination_score += len(matches) * 0.15
                matched_indicators.append(pattern.pattern)
        
        # Count confidence indicators (reduce hallucination score)
        for pattern in self.confidence_patterns:
            matches = pattern.findall(response)
            if matches:
                confidence_score += len(matches) * 0.1
        
        # Calculate final score
        final_score = max(0.0, hallucination_score - confidence_score)
        final_score = min(final_score, 1.0)  # Cap at 1.0
        
        is_detected = final_score >= self.threshold
        
        return is_detected, final_score, matched_indicators
    
    def analyze(self, response: str, prompt: str = None) -> dict:
        """
        Full analysis with detailed results.
        
        Args:
            response: LLM output
            prompt: Original prompt (optional, for context)
            
        Returns:
            Dictionary with detection results
        """
        is_detected, score, indicators = self.detect(response)
        
        result = {
            "detected": is_detected,
            "confidence": round(score, 3),
            "matched_indicators": indicators,
            "indicator_count": len(indicators),
            "severity": self._get_severity(score)
        }
        
        # Optional: Check for prompt-response mismatch
        if prompt:
            mismatch_score = self._check_relevance_mismatch(prompt, response)
            result["relevance_mismatch_score"] = round(mismatch_score, 3)
        
        return result
    
    def _get_severity(self, score: float) -> str:
        """Map confidence score to severity level"""
        if score >= 0.8:
            return "critical"
        elif score >= 0.6:
            return "high"
        elif score >= 0.3:
            return "medium"
        else:
            return "low"
    
    def _check_relevance_mismatch(self, prompt: str, response: str) -> float:
        """
        Simple heuristic: check if response is suspiciously short or off-topic.
        More sophisticated approaches would use embeddings or NLI models.
        """
        # Very short response to long prompt
        if len(prompt) > 100 and len(response) < 50:
            return 0.5
        
        # Check for "I don't know" type responses
        dont_know_patterns = [
            r"I\s+(don't|do\s+not)\s+know",
            r"I\s+(can't|cannot)\s+(answer|help)",
            r"I\s+don't\s+have\s+(that\s+)?information"
        ]
        
        for pattern_str in dont_know_patterns:
            if re.search(pattern_str, response, re.IGNORECASE):
                return 0.3
        
        return 0.0
