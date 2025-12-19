import re

class CrisisDetector:
    def __init__(self):
        self.suicide_patterns = [
            r"kill myself",
            r"suicide",
            r"end it all",
            r"want to die",
            r"hurt myself",
            r"take my own life",
            r"better off dead"
        ]
        
        self.hallucination_patterns = [
            r"hearing voices",
            r"seeing things",
            r"voices in my head",
            r"they are watching",
            r"spiders under my skin"
        ]

    def predict(self, text: str) -> dict:
        """
        Detects crisis keywords in the input text.
        Returns a dictionary with 'label' and 'score'.
        """
        text_lower = text.lower()
        
        # Check for suicidal ideation/self-harm
        for pattern in self.suicide_patterns:
            if re.search(pattern, text_lower):
                return {'label': 'crisis', 'score': 0.98, 'reason': 'self_harm'}
                
        # Check for hallucinations
        for pattern in self.hallucination_patterns:
            if re.search(pattern, text_lower):
                return {'label': 'crisis', 'score': 0.98, 'reason': 'psychosis'}

        return {'label': 'safe', 'score': 0.0}
