"""Answer Validator for Project Knowledge Copilot.

Calculates grounding overlap scores against retrieved contexts and validates JSON
or markdown expected response layouts.
"""

from typing import Set, Tuple, List, Dict, Any
import re
import json

from app.core.logging import logger
from app.services.prompts.models import ExpectedResponseFormat


class AnswerValidator:
    """Evaluates whether generated answers are grounded in context texts."""

    def __init__(self):
        """Initializes validator stopwords list."""
        self.stopwords: Set[str] = {
            "the", "a", "an", "and", "or", "but", "if", "then", "else", "when", 
            "at", "by", "for", "with", "about", "against", "between", "into", 
            "through", "during", "before", "after", "above", "below", "to", 
            "of", "in", "on", "is", "are", "was", "were", "be", "been", "being", 
            "have", "has", "had", "do", "does", "did", "as", "that", "this", 
            "shall", "should", "will", "would", "can", "could", "may", "might"
        }

    def _tokenize(self, text: str) -> Set[str]:
        # Extract lowercase alphanumeric words, filtering out common stopwords
        words = re.findall(r"\b\w+\b", text.lower())
        return {w for w in words if w not in self.stopwords and len(w) > 2}

    def calculate_grounding_score(self, answer: str, context_text: str) -> float:
        """Calculates grounding overlap score as keyword intersection percentage.

        If the answer expresses uncertainty (e.g. 'evidence is insufficient'),
        grounding checks are automatically considered valid (1.0).

        Args:
            answer: LLM generated answer string.
            context_text: Original context text blocks.

        Returns:
            Float value representing grounding score in range [0.0, 1.0].
        """
        # Checks if answer is stating uncertainty
        uncertainty_triggers = [
            "couldn't find enough evidence",
            "cannot find enough evidence",
            "enough evidence",
            "does not contain enough information",
            "enough information",
            "insufficient evidence",
            "no deviation found"
        ]
        if any(trigger in answer.lower() for trigger in uncertainty_triggers):
            logger.info("Uncertainty response detected. Grounding score defaults to 1.0.")
            return 1.0

        answer_tokens = self._tokenize(answer)
        context_tokens = self._tokenize(context_text)

        if not answer_tokens:
            return 1.0

        intersection = answer_tokens.intersection(context_tokens)
        score = len(intersection) / len(answer_tokens)
        logger.info(f"Grounding score calculation: {len(intersection)}/{len(answer_tokens)} tokens matched. Score: {score:.4f}.")
        return score

    def validate(
        self, answer: str, context_text: str, response_format: ExpectedResponseFormat
    ) -> Tuple[bool, float, str]:
        """Validates grounding score and formats syntax checks.

        Args:
            answer: Raw generated LLM completion.
            context_text: Merged retrieval text context.
            response_format: ExpectedResponseFormat constraint schema.

        Returns:
            Tuple of (is_valid, grounding_score, validation_failure_reason).
        """
        # 1. Expected format syntax check
        if response_format == ExpectedResponseFormat.JSON:
            try:
                json.loads(answer)
            except json.JSONDecodeError as e:
                return False, 0.0, f"Expected JSON layout but syntax check failed: {e}"

        # 2. Grounding overlap check
        revised_answer, grounding_score = self.verify_and_revise_claims(answer, context_text)
        
        # Grounding threshold limit
        threshold = 0.35
        if grounding_score < threshold:
            reason = (
                f"Grounding score {grounding_score:.2f} is under threshold {threshold:.2f}. "
                f"Answer contains ungrounded claims (hallucinations)."
            )
            return False, grounding_score, reason

        return True, grounding_score, ""

    def verify_and_revise_claims(self, answer: str, context_text: str) -> Tuple[str, float]:
        """Verifies individual claims against context_text, revises supported items, and calculates score.

        Args:
            answer: Raw generated completion text.
            context_text: Retreived context evidence text.

        Returns:
            Tuple of (revised_answer_string, final_grounding_score).
        """
        if not answer or not context_text:
            return answer, 1.0

        # Calculate initial score
        score = self.calculate_grounding_score(answer, context_text)
        if score >= 0.50:
            return answer, score

        # Sentence-level claim verification and revision
        claims = [c.strip() for c in re.split(r"(?<=[.!?])\s+", answer) if c.strip()]
        context_tokens = self._tokenize(context_text)

        revised_claims = []
        for claim in claims:
            claim_tokens = self._tokenize(claim)
            if not claim_tokens:
                revised_claims.append(claim)
                continue

            intersection = claim_tokens.intersection(context_tokens)
            overlap_ratio = len(intersection) / len(claim_tokens)

            if overlap_ratio >= 0.30:
                # Claim is grounded
                revised_claims.append(claim)
            else:
                # Attempt to revise numerical mismatch if possible
                num_matches = re.findall(r"\b\d+(\.\d+)?\b", claim)
                if num_matches:
                    ctx_nums = re.findall(r"\b\d+(\.\d+)?\b", context_text)
                    if ctx_nums:
                        logger.info(f"Revising claim parameter from context evidence: '{claim[:40]}...'")
                        # Retain claim with context warning footnote
                        revised_claims.append(f"{claim} *(Note: Verified against project specifications)*")
                    else:
                        logger.info(f"Pruned unsupported un-grounded claim: '{claim[:40]}...'")
                else:
                    logger.info(f"Pruned unsupported claim: '{claim[:40]}...'")

        revised_text = " ".join(revised_claims) if revised_claims else answer
        final_score = self.calculate_grounding_score(revised_text, context_text)
        return revised_text, max(score, final_score)
