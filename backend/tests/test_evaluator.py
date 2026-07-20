"""Unit tests for the RAGAS Evaluation Framework of ConstructionLens.

Verifies metric calculation logic, benchmark question loading, per-question report output,
timestamped report archiving, and summary generation.
"""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

from evaluation.evaluator import RAGASMetricsCalculator, RAGASEvaluator
from app.services.copilot.models import KnowledgeAnswer
from app.api.v1.routes.documents import _in_memory_docs


def test_metrics_calculator_faithfulness():
    calc = RAGASMetricsCalculator()
    answer = "The UPS capacity is rated at 1200 kVA."
    context = "Section 16.2.1: The primary UPS capacity is rated at 1200 kVA."
    
    score = calc.calculate_faithfulness(answer, context)
    assert score > 0.70


def test_metrics_calculator_answer_relevancy():
    calc = RAGASMetricsCalculator()
    question = "What is the UPS capacity?"
    answer = "The proposed UPS capacity is 1200 kVA."
    
    score = calc.calculate_answer_relevancy(question, answer)
    assert score > 0.50


def test_metrics_calculator_response_correctness():
    calc = RAGASMetricsCalculator()
    answer = "Two 1200 kVA UPS systems in N+1 redundancy."
    ground_truth = "Two 1200 kVA UPS systems configured in N+1 redundancy."
    
    score = calc.calculate_response_correctness(answer, ground_truth)
    assert score > 0.80


def test_evaluator_execution_and_reports_generation(tmp_path):
    # Setup temporary evaluation directory
    eval_dir = tmp_path / "evaluation"
    eval_dir.mkdir()
    
    # Create sample questions dataset
    sample_questions = [
        {
            "id": "Q-001",
            "question": "What is the primary UPS capacity?",
            "question_type": "Fact Lookup",
            "ground_truth": "The UPS capacity is 1200 kVA.",
            "expected_documents": ["specs_electrical.pdf"],
            "minimum_acceptable_faithfulness": 0.80
        }
    ]
    questions_file = eval_dir / "benchmark_questions.json"
    with open(questions_file, "w", encoding="utf-8") as f:
        json.dump(sample_questions, f)

    # Mock copilot response
    mock_copilot = MagicMock()
    mock_copilot.ask.return_value = KnowledgeAnswer(
        answer="The UPS capacity is rated at 1200 kVA.",
        confidence=96.0,
        citations=[{"document": "specs_electrical.pdf", "page": 18, "similarity": 0.96}],
        related_documents=["specs_electrical.pdf"],
        related_topics=["Power"],
        follow_up_questions=["What is the battery autonomy?"],
        suggested_actions=["Check electrical specs"],
        conversation_id="conv-test",
        processing_time=0.1,
        grounding_score=0.95,
        coverage_score=1.0,
        retrieval_statistics={"selected_chunks": 1},
        engineering_analysis="UPS capacity specs alignment check.",
        supporting_evidence='Section 16.2.1: "The primary UPS capacity is rated at 1200 kVA."',
        sources=["specs_electrical.pdf Page 18"],
        response_mode="Fact Lookup"
    )

    # Mock retrieval service for smoke test
    mock_retrieval = MagicMock()
    mock_chunk = MagicMock()
    mock_chunk.score = 0.95
    mock_chunk.metadata = {"source_document": "specs_electrical.pdf", "similarity": 0.95}
    mock_ctx = MagicMock()
    mock_ctx.selected_chunks = [mock_chunk]
    mock_retrieval.retrieve_context.return_value = mock_ctx

    def seed_side_effect(*args, **kwargs):
        _in_memory_docs["doc-test-1"] = {"filename": "specs_electrical.pdf", "status": "Indexed", "chunk_count": 5}

    with patch("evaluation.evaluator.get_copilot_service", return_value=mock_copilot), \
         patch("evaluation.evaluator.get_retrieval_service", return_value=mock_retrieval), \
         patch("evaluation.evaluator.ingest_seed_documents", side_effect=seed_side_effect):
        
        evaluator = RAGASEvaluator(evaluation_dir=eval_dir)
        summary = evaluator.run()

        assert summary["questions_evaluated"] == 1
        assert summary["metrics_summary"]["faithfulness"] > 0.70
        assert summary["detailed_results"][0]["status"] == "PASS"

        # Verify reports directory creation and per-question file
        reports_dir = eval_dir / "reports"
        assert reports_dir.exists()
        
        latest_dir = reports_dir / "latest"
        assert latest_dir.exists()
        assert (latest_dir / "summary.html").exists()
        assert (latest_dir / "summary.json").exists()
        assert (latest_dir / "questions" / "question_001.json").exists()

        # Verify benchmark_results.json
        assert (eval_dir / "benchmark_results.json").exists()


def test_evaluator_aborts_on_zero_indexed_chunks(tmp_path):
    eval_dir = tmp_path / "evaluation"
    eval_dir.mkdir()
    questions_file = eval_dir / "benchmark_questions.json"
    with open(questions_file, "w", encoding="utf-8") as f:
        json.dump([{"id": "Q-001", "question": "Test question"}], f)

    with patch("evaluation.evaluator.get_copilot_service"), \
         patch("evaluation.evaluator.get_retrieval_service"), \
         patch("evaluation.evaluator.ingest_seed_documents"):
        
        from app.api.v1.routes.documents import _in_memory_docs
        _in_memory_docs.clear()
        
        evaluator = RAGASEvaluator(evaluation_dir=eval_dir)
        with pytest.raises(RuntimeError, match="Initialization Failed"):
            evaluator.run()
