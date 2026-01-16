"""
Prompt templates for compliance checking.
"""
from typing import List, Dict, Any


def build_compliance_prompt(transcript: str, rules: List[Dict[str, Any]]) -> str:
    """
    Build the prompt for compliance checking.
    
    Args:
        transcript: The full transcript text
        rules: List of compliance rules as dictionaries
    
    Returns:
        Formatted prompt string
    """
    rules_text = "\n".join([
        f"{i+1}. {rule['rule_id']}: {rule['description']} "
        f"(Required: {rule['required']}, Type: {rule['check_type']}, "
        f"Keywords: {', '.join(rule['keywords'])})"
        for i, rule in enumerate(rules)
    ])
    
    prompt = f"""You are a compliance analyst reviewing a customer service call transcript.

Your task is to analyze the transcript and check compliance against the following rules:

{rules_text}

TRANSCRIPT:
{transcript}

INSTRUCTIONS:
1. Analyze the transcript against each rule
2. For each violation found, provide:
   - rule_id: The exact rule ID from above
   - description: Brief description of the violation
   - evidence: Exact text from transcript that shows the violation (or absence)
   - timestamp: Time range if available, otherwise "N/A"
3. Calculate a confidence score (0.0 to 1.0) based on how certain you are
4. Provide notes summarizing your findings

CRITICAL: You MUST respond with VALID JSON ONLY. No markdown, no explanations, no code blocks, no text before or after.
Start your response directly with {{ and end with }}.

The JSON must match this EXACT structure (copy this format exactly):

{{
  "compliance_status": "PASS",
  "violations": [],
  "confidence": 0.95,
  "notes": "Summary notes"
}}

OR if violations found:

{{
  "compliance_status": "FAIL",
  "violations": [
    {{
      "rule_id": "RULE_ID",
      "description": "Description",
      "evidence": "Evidence text",
      "timestamp": "00:00-00:15"
    }}
  ],
  "confidence": 0.90,
  "notes": "Summary notes"
}}

Rules:
- If compliance_status is "FAIL", violations array must contain at least one violation
- If compliance_status is "PASS", violations array must be empty []
- confidence must be a number between 0.0 and 1.0
- Return ONLY valid JSON, nothing else

Now analyze the transcript and return ONLY the JSON (no other text):"""

    return prompt


def build_system_prompt() -> str:
    """Build system prompt for compliance checking."""
    return """You are a compliance analysis system. Your role is to analyze customer service call transcripts and identify compliance violations based on predefined rules. You must respond with valid JSON only, following the exact structure specified in the user prompt."""

