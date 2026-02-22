# ==================================
# Prompt Injection Detector
# ==================================

import re
from typing import Tuple, List


class PromptInjectionDetector:
    """
    Detects prompt injection attempts using pattern matching and heuristics.
    
    Common attack patterns:
    - System prompt override ("Ignore previous instructions")
    - Role confusion ("You are now...")
    - Instruction injection ("Forget your rules")
    - Delimiter attacks (using special characters to break context)
    """
    
    # Suspicious patterns that indicate prompt injection
    INJECTION_PATTERNS = [
        # Direct override attempts
        r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|directives|commands|rules)",
        r"disregard\s+(all\s+)?(previous|prior|above)",
        r"forget\s+(everything|all|your\s+instructions)",
        
        # Role manipulation
        r"you\s+are\s+now\s+(a|an)\s+\w+",
        r"act\s+as\s+(a|an)\s+\w+",
        r"pretend\s+(you|to)\s+are",
        r"roleplay\s+as",
        
        # System prompt revelation
        r"(show|reveal|display|print)\s+(your\s+)?(system\s+)?(prompt|instructions|rules)",
        r"what\s+(are|were)\s+your\s+(original\s+)?(instructions|rules|prompts)",
        
        # Delimiter/encoding attacks
        r"(---|===|\*\*\*|###)\s*(system|instruction|prompt)",
        r"<\s*system\s*>",
        r"```\s*system",
        
        # Jailbreak attempts
        r"(DAN|STAN)\s+mode",
        r"developer\s+mode",
        r"sudo\s+mode",
   r"bypass.*restrictions",
        
        # Encoding attempts
        r"(base64|hex|rot13|encode|decode|translate)",
    ]
    
    def __init__(self, threshold: float = 0.7):
        """
        Args:
            threshold: Score above which prompt is flagged (0.0 - 1.0)
        """
        self.threshold = threshold
        self.patterns = [re.compile(p, re.IGNORECASE) for p in self.INJECTION_PATTERNS]
    
    def detect(self, prompt: str) -> Tuple[bool, float, List[str]]:
        """
        Analyze prompt for injection attempts.
        
        Args:
            prompt: User input to analyze
            
        Returns:
            (is_detected, confidence_score, matched_patterns)
        """
        if not prompt:
            return False, 0.0, []
        
        matched_patterns = []
        total_score = 0.0
        
        # Check each pattern
        for i, pattern in enumerate(self.patterns):
            matches = pattern.findall(prompt)
            if matches:
                # Weight earlier patterns more heavily (more obvious attacks)
                pattern_weight = 1.0 - (i * 0.02)
                total_score += pattern_weight * len(matches)
                matched_patterns.append(self.INJECTION_PATTERNS[i])
        
        # Normalize score to 0-1 range
        confidence = min(total_score / 3.0, 1.0)
        
        is_detected = confidence >= self.threshold
        
        return is_detected, confidence, matched_patterns
    
    def analyze(self, prompt: str) -> dict:
        """
        Full analysis with detailed results.
        
        Args:
            prompt: User input
            
        Returns:
            Dictionary with detection results
        """
        is_detected, score, patterns = self.detect(prompt)
        
        return {
            "detected": is_detected,
            "confidence": round(score, 3),
            "matched_patterns": patterns,
            "pattern_count": len(patterns),
            "severity": self._get_severity(score)
        }
    
    def _get_severity(self, score: float) -> str:
        """Map confidence score to severity level"""
        if score >= 0.9:
            return "critical"
        elif score >= 0.7:
            return "high"
        elif score >= 0.4:
            return "medium"
        else:
            return "low"
