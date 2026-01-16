"""
Compliance agent that uses LLM for reasoning.
Uses Ollama (free, local LLM) instead of OpenAI API.
"""
import json
import os
from typing import Dict, Any, Optional
import ollama
from app.models.schemas import ComplianceReport, Violation
from app.compliance.rules import get_rules_dict, get_required_rules
from app.compliance.prompts import build_compliance_prompt, build_system_prompt
from app.utils.logger import logger


class ComplianceAgent:
    """Agent that analyzes transcripts for compliance violations."""
    
    def __init__(self, model: str = "llama3.2:1b", ollama_base_url: Optional[str] = None):
        """
        Initialize the compliance agent.
        
        Args:
            model: Ollama model to use (default: llama3.2, alternatives: mistral, llama2, etc.)
            ollama_base_url: Optional Ollama server URL (default: http://localhost:11434)
        """
        self.model = model
        self.ollama_base_url = ollama_base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        
        # Set Ollama host if custom URL provided
        if ollama_base_url:
            os.environ["OLLAMA_HOST"] = ollama_base_url.replace("http://", "").replace("https://", "")
        
        logger.info(f"Compliance agent initialized | Model: {model} | Ollama URL: {self.ollama_base_url}")
    
    def analyze(self, transcript_text: str, call_id: str, segments: Optional[list] = None) -> ComplianceReport:
        """
        Analyze transcript for compliance violations.
        
        Args:
            transcript_text: Full transcript text
            call_id: Unique identifier for the call
            segments: Optional list of transcript segments with timestamps
        
        Returns:
            ComplianceReport object
        """
        logger.info(f"Analyzing compliance for call: {call_id}")
        
        # Get rules
        rules = get_rules_dict()
        required_rule_ids = set(get_required_rules())
        
        # Build prompt (combine system and user prompt for Ollama)
        system_prompt = build_system_prompt()
        user_prompt = build_compliance_prompt(transcript_text, rules)
        full_prompt = f"{system_prompt}\n\n{user_prompt}"
        
        try:
            # Call Ollama API (free, local)
            # First check if Ollama is running
            try:
                response = ollama.generate(
                    model=self.model,
                    prompt=full_prompt,
                    options={
                        "temperature": 0.1,  # Low temperature for deterministic output
                    }
                )
                
                # Extract response
                response_text = response["response"].strip()
            except Exception as ollama_error:
                # Check if it's a connection error (Ollama not running)
                if "connection" in str(ollama_error).lower() or "refused" in str(ollama_error).lower():
                    raise ConnectionError(
                        f"Ollama is not running. Please start Ollama first:\n"
                        f"1. Install Ollama from https://ollama.ai\n"
                        f"2. Run: ollama pull {self.model}\n"
                        f"3. Make sure Ollama is running on {self.ollama_base_url}"
                    )
                raise
            
            # Parse JSON (handle markdown code blocks if present)
            response_text = self._clean_json_response(response_text)
            result = json.loads(response_text)
            
            # Validate and convert to ComplianceReport
            compliance_status = result.get("compliance_status", "FAIL").upper()
            violations_data = result.get("violations", [])
            confidence = float(result.get("confidence", 0.5))
            notes = result.get("notes", "")
            
            # Convert violations
            violations = []
            for v in violations_data:
                # Try to find timestamp from segments if not provided
                timestamp = v.get("timestamp", "N/A")
                if timestamp == "N/A" and segments:
                    timestamp = self._find_timestamp_for_text(
                        v.get("evidence", ""),
                        segments
                    )
                
                violations.append(
                    Violation(
                        rule_id=v.get("rule_id", ""),
                        description=v.get("description", ""),
                        evidence=v.get("evidence", ""),
                        timestamp=timestamp
                    )
                )
            
            # Validate compliance status
            # If any required rule is violated, status must be FAIL
            violated_rule_ids = {v.rule_id for v in violations}
            if violated_rule_ids & required_rule_ids:
                compliance_status = "FAIL"
            
            # If no violations, ensure status is PASS
            if not violations:
                compliance_status = "PASS"
            
            logger.info(
                f"Compliance analysis completed | Status: {compliance_status} | "
                f"Violations: {len(violations)} | Confidence: {confidence}"
            )
            
            return ComplianceReport(
                call_id=call_id,
                compliance_status=compliance_status,
                violations=violations,
                confidence=confidence,
                notes=notes
            )
        
        except json.JSONDecodeError as e:
            logger.error("Failed to parse JSON response from LLM", error=e)
            # Return fail-safe report
            return ComplianceReport(
                call_id=call_id,
                compliance_status="FAIL",
                violations=[],
                confidence=0.0,
                notes=f"Error parsing LLM response: {str(e)}"
            )
        
        except Exception as e:
            logger.error("Compliance analysis failed", error=e)
            raise
    
    def _clean_json_response(self, text: str) -> str:
        """
        Clean JSON response by removing markdown code blocks if present.
        
        Args:
            text: Raw response text
        
        Returns:
            Cleaned JSON string
        """
        text = text.strip()
        
        # Remove markdown code blocks
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        
        if text.endswith("```"):
            text = text[:-3]
        
        return text.strip()
    
    def _find_timestamp_for_text(self, evidence_text: str, segments: list) -> str:
        """
        Find timestamp range for evidence text by searching segments.
        
        Args:
            evidence_text: Text to find
            segments: List of transcript segments (dicts or objects)
        
        Returns:
            Timestamp string (e.g., "00:00-00:15") or "N/A"
        """
        evidence_lower = evidence_text.lower()
        
        for seg in segments:
            # Handle both dict and object formats
            if isinstance(seg, dict):
                seg_text = seg.get("text", "")
                seg_start = seg.get("start", 0.0)
                seg_end = seg.get("end", 0.0)
            else:
                seg_text = seg.text
                seg_start = seg.start
                seg_end = seg.end
            
            if evidence_lower in seg_text.lower():
                start_time = self._format_timestamp(seg_start)
                end_time = self._format_timestamp(seg_end)
                return f"{start_time}-{end_time}"
        
        return "N/A"
    
    def _format_timestamp(self, seconds: float) -> str:
        """Format seconds to MM:SS format."""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

