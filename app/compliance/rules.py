"""
Compliance rules definitions.
These are machine-readable rule objects.
"""
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class ComplianceRule:
    """Represents a single compliance rule."""
    rule_id: str
    name: str
    description: str
    required: bool = True  # Whether violation causes FAIL status
    keywords: List[str] = None  # Optional keywords to check
    check_type: str = "presence"  # "presence" or "absence"


# Define compliance rules
COMPLIANCE_RULES: List[ComplianceRule] = [
    ComplianceRule(
        rule_id="GREETING_PRESENT",
        name="Greeting Present",
        description="Agent should greet the customer at the start of the call",
        required=True,
        keywords=["hello", "hi", "good morning", "good afternoon", "good evening", "greetings"],
        check_type="presence"
    ),
    ComplianceRule(
        rule_id="RECORDING_DISCLOSURE_PRESENT",
        name="Recording Disclosure",
        description="Agent should inform the customer that the call is being recorded",
        required=True,
        keywords=["recorded", "recording", "record this call", "monitored", "monitoring"],
        check_type="presence"
    ),
    ComplianceRule(
        rule_id="PROHIBITED_PHRASES_ABSENT",
        name="Prohibited Phrases",
        description="Agent should not use prohibited phrases like 'guaranteed returns'",
        required=True,
        keywords=["guaranteed returns", "guaranteed profit", "risk-free", "100% guarantee"],
        check_type="absence"
    ),
    ComplianceRule(
        rule_id="PROPER_CLOSING_PRESENT",
        name="Proper Closing",
        description="Agent should close the call politely",
        required=False,
        keywords=["thank you", "thanks", "have a great day", "goodbye", "bye", "closing"],
        check_type="presence"
    ),
    ComplianceRule(
        rule_id="ESCALATION_LANGUAGE_PRESENT",
        name="Escalation Language",
        description="Agent should use appropriate language when escalating issues",
        required=False,
        keywords=["escalate", "escalation", "supervisor", "manager", "transfer"],
        check_type="presence"
    ),
]


def get_rules_dict() -> List[Dict[str, Any]]:
    """Convert rules to dictionary format for LLM processing."""
    return [
        {
            "rule_id": rule.rule_id,
            "name": rule.name,
            "description": rule.description,
            "required": rule.required,
            "keywords": rule.keywords or [],
            "check_type": rule.check_type
        }
        for rule in COMPLIANCE_RULES
    ]


def get_required_rules() -> List[str]:
    """Get list of required rule IDs."""
    return [rule.rule_id for rule in COMPLIANCE_RULES if rule.required]

