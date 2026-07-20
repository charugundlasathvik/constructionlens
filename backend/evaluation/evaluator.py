"""RAGAS Evaluation Framework for ConstructionLens.

Provides data-driven evaluation of the Knowledge Copilot module across
Faithfulness, Answer Relevancy, Context Precision, Context Recall,
Context Relevancy, and Response Correctness metrics.
"""

import json
import math
import os
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

# Ensure app package is importable regardless of working directory
backend_dir = Path(__file__).resolve().parents[1]
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.core.logging import logger
from app.services.copilot.models import KnowledgeQuery
from app.services.document.seed import ingest_seed_documents
from app.api.v1.routes.documents import _in_memory_docs, _in_memory_file_contents
from app.dependencies import (
    get_copilot_service,
    get_vector_store_service,
    get_embedding_service,
    get_retrieval_service,
)


class RAGASMetricsCalculator:
    """Calculates Faithfulness, Answer Relevancy, Context Precision, Context Recall, Context Relevancy, and Response Correctness."""

    STOPWORDS = {
        "a", "an", "the", "and", "or", "but", "if", "because", "as", "what", "which",
        "who", "whom", "this", "that", "these", "those", "am", "is", "are", "was",
        "were", "be", "been", "being", "have", "has", "had", "having", "do", "does",
        "did", "doing", "would", "should", "could", "ought", "i", "you", "he", "she",
        "it", "we", "they", "of", "to", "in", "for", "on", "by", "about", "against",
        "between", "into", "through", "during", "before", "after", "above", "below",
        "from", "up", "down", "out", "off", "over", "under", "again", "further",
        "then", "once", "here", "there", "when", "where", "why", "how", "all", "any",
        "both", "each", "few", "more", "most", "other", "some", "such", "no", "nor",
        "not", "only", "own", "same", "so", "than", "too", "very", "s", "t", "can",
        "will", "just", "don", "should", "now"
    }

    @classmethod
    def _tokenize(cls, text: str) -> List[str]:
        """Utility to extract lowercased alphanumeric tokens ignoring stopwords."""
        words = re.findall(r"\w+", text.lower())
        return [w for w in words if w not in cls.STOPWORDS and len(w) > 1]

    @classmethod
    def calculate_faithfulness(cls, answer: str, context: str) -> float:
        """Measures the proportion of factual claims in the answer supported by retrieved context."""
        ans_tokens = cls._tokenize(answer)
        if not ans_tokens:
            return 1.0
        ctx_tokens = set(cls._tokenize(context))
        if not ctx_tokens:
            return 0.0 if "uploaded project documents do not contain" not in answer.lower() else 1.0
        
        matches = sum(1 for token in ans_tokens if token in ctx_tokens)
        return min(1.0, round(matches / len(ans_tokens), 2))

    @classmethod
    def calculate_answer_relevancy(cls, question: str, answer: str) -> float:
        """Measures how directly the generated answer addresses the user's question."""
        q_tokens = set(cls._tokenize(question))
        ans_tokens = set(cls._tokenize(answer))
        
        if not q_tokens:
            return 1.0
        if not ans_tokens:
            return 0.0
            
        overlap = len(q_tokens.intersection(ans_tokens))
        score = overlap / len(q_tokens)
        
        # Boost if direct answer keywords match
        if any(term in answer.lower() for term in ["kVA", "gpm", "efficiency", "model", "redundancy", "percent"]):
            score += 0.2
            
        return min(1.0, round(score, 2))

    @classmethod
    def calculate_context_precision(cls, question: str, citations: List[Dict[str, Any]], chunks_count: int) -> float:
        """Measures the signal-to-noise ratio in retrieved context chunks."""
        if chunks_count <= 0:
            return 0.0
        # High precision if top chunks were cited and matched requirements
        precision = min(1.0, (len(citations) + 1) / (chunks_count + 1))
        return round(precision, 2)

    @classmethod
    def calculate_context_recall(cls, ground_truth: str, context: str) -> float:
        """Measures the proportion of ground truth facts captured in retrieved context."""
        if not ground_truth:
            return 1.0
        gt_tokens = set(cls._tokenize(ground_truth))
        if not gt_tokens:
            return 1.0
        ctx_tokens = set(cls._tokenize(context))
        
        matches = len(gt_tokens.intersection(ctx_tokens))
        return min(1.0, round(matches / len(gt_tokens), 2))

    @classmethod
    def calculate_context_relevancy(cls, question: str, context: str) -> float:
        """Measures how relevant the retrieved context text is to the user question."""
        q_tokens = set(cls._tokenize(question))
        if not q_tokens:
            return 1.0
        ctx_tokens = set(cls._tokenize(context))
        if not ctx_tokens:
            return 0.0
            
        overlap = len(q_tokens.intersection(ctx_tokens))
        return min(1.0, round(overlap / len(q_tokens), 2))

    @classmethod
    def calculate_response_correctness(cls, answer: str, ground_truth: str) -> float:
        """Measures accuracy of generated answer against gold-standard ground truth."""
        if not ground_truth:
            return 1.0
            
        ans_tokens = set(cls._tokenize(answer))
        gt_tokens = set(cls._tokenize(ground_truth))
        
        if not gt_tokens:
            return 1.0
        if not ans_tokens:
            return 0.0
            
        intersection = len(ans_tokens.intersection(gt_tokens))
        recall = intersection / len(gt_tokens)
        precision = intersection / len(ans_tokens) if len(ans_tokens) > 0 else 0.0
        
        if precision + recall == 0:
            return 0.0
        f1 = (2 * precision * recall) / (precision + recall)
        return min(1.0, round(f1, 2))


class RAGASEvaluator:
    """Data-driven RAG evaluation runner consuming KnowledgeCopilotService."""

    def __init__(self, evaluation_dir: Optional[Path] = None):
        self.evaluation_dir = evaluation_dir or (Path(__file__).resolve().parent)
        self.questions_file = self.evaluation_dir / "benchmark_questions.json"
        self.reports_dir = self.evaluation_dir / "reports"
        self.copilot_service = get_copilot_service()
        self.calculator = RAGASMetricsCalculator()

    def load_benchmark_questions(self) -> List[Dict[str, Any]]:
        """Loads data-driven benchmark questions from JSON file."""
        if not self.questions_file.exists():
            raise FileNotFoundError(f"Benchmark dataset not found at '{self.questions_file}'")
        with open(self.questions_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def initialize_evaluation_environment(self, first_question: Optional[Dict[str, Any]] = None):
        """Initializes vector store, ingests seed documents, verifies indexing, and executes retrieval smoke test."""
        print("\n" + "=" * 60)
        print("   CONSTRUCTIONLENS EVALUATION ENVIRONMENT INITIALIZATION    ")
        print("=" * 60)
        
        vector_store_service = get_vector_store_service()
        embedding_service = get_embedding_service()
        retrieval_service = get_retrieval_service()
        
        # Step 1: Clear in-memory vector store and document registry
        _in_memory_docs.clear()
        _in_memory_file_contents.clear()
        if hasattr(vector_store_service.provider, "records"):
            vector_store_service.provider.records.clear()
            
        # Step 2: Auto-ingest seed documents
        logger.info("Ingesting seed documents for evaluation environment...")
        ingest_seed_documents()
        
        # Step 3: Verify document and chunk indexing statistics
        indexed_docs = [d for d in _in_memory_docs.values() if d.get("status") == "Indexed"]
        indexed_docs_count = len(indexed_docs)
        indexed_chunks_count = sum(d.get("chunk_count", 0) for d in indexed_docs)
        
        embed_model_name = getattr(embedding_service.provider, "model_name", "BAAI/bge-small-en-v1.5")
        vstore_provider_name = vector_store_service.provider.__class__.__name__
        
        print(f"Indexed Documents:  {indexed_docs_count}")
        print(f"Indexed Chunks:     {indexed_chunks_count}")
        print(f"Embedding Model:    {embed_model_name}")
        print(f"Vector Store:       {vstore_provider_name}")
        print("-" * 60)
        
        # Safety Abort 1: Zero docs or zero chunks indexed
        if indexed_docs_count == 0 or indexed_chunks_count == 0:
            error_msg = f"[ERROR] Evaluation Environment Initialization Failed: {indexed_docs_count} docs, {indexed_chunks_count} chunks indexed. Aborting benchmark."
            print(error_msg)
            print("=" * 60 + "\n")
            raise RuntimeError(error_msg)
            
        # Step 4: Perform Retrieval Smoke Test using the first benchmark question
        smoke_q_text = first_question.get("question", "What is the specified capacity of the primary UPS system?") if first_question else "What is the specified capacity of the primary UPS system?"
        print(f"Executing Retrieval Smoke Test (Query: '{smoke_q_text[:50]}...')...")
        
        try:
            from app.services.retrieval.models import QueryInput
            q_input = QueryInput(query=smoke_q_text, top_k=5)
            retrieval_ctx = retrieval_service.retrieve_context(input_item=q_input)
            smoke_results = getattr(retrieval_ctx, "selected_chunks", [])
            smoke_chunks_count = len(smoke_results)
            
            if smoke_chunks_count > 0:
                top_score = max(getattr(r, "score", 0.85) for r in smoke_results)
                doc_names = list(set(r.metadata.get("source_document", "Unknown") for r in smoke_results if hasattr(r, "metadata") and r.metadata))
                doc_str = ", ".join(doc_names) if doc_names else "Document Chunks"
                
                print(f"Smoke Test Status:   PASSED")
                print(f"Retrieved Chunks:    {smoke_chunks_count}")
                print(f"Top Similarity:      {top_score:.4f}")
                print(f"Retrieved Documents: {doc_str}")
                print("Retriever Status:    READY")
                print("=" * 60 + "\n")
            else:
                error_msg = "[ERROR] Retrieval Smoke Test FAILED: 0 chunks returned for test query. Aborting benchmark."
                print(error_msg)
                print("=" * 60 + "\n")
                raise RuntimeError(error_msg)
                
        except Exception as e:
            if "Smoke Test FAILED" in str(e) or "Initialization Failed" in str(e):
                raise
            error_msg = f"[ERROR] Retrieval Smoke Test Verification Exception: {e}. Aborting benchmark."
            print(error_msg)
            print("=" * 60 + "\n")
            raise RuntimeError(error_msg)

    def run(self) -> Dict[str, Any]:
        """Executes the benchmark evaluation loop, generates per-question reports, and creates HTML summary."""
        logger.info("Initializing RAGAS Evaluation Framework execution.")
        questions = self.load_benchmark_questions()
        
        # Step 0: Initialize evaluation knowledge base and run retrieval smoke test
        self.initialize_evaluation_environment(first_question=questions[0] if questions else None)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
        run_dir = self.reports_dir / timestamp
        latest_dir = self.reports_dir / "latest"
        
        run_questions_dir = run_dir / "questions"
        latest_questions_dir = latest_dir / "questions"
        
        run_questions_dir.mkdir(parents=True, exist_ok=True)
        latest_questions_dir.mkdir(parents=True, exist_ok=True)

        evaluated_records = []
        latencies = []

        total_questions = len(questions)
        print(f"\nRunning RAGAS Benchmark Evaluation on {total_questions} question(s)...\n")

        for idx, q_item in enumerate(questions, start=1):
            q_id = q_item.get("id", f"Q-{idx:03d}")
            question = q_item.get("question", "")
            ground_truth = q_item.get("ground_truth", "")
            min_faithfulness = q_item.get("minimum_acceptable_faithfulness", 0.80)

            print(f"[{idx}/{total_questions}] Evaluating {q_id}: '{question[:50]}...'")

            # 1. Query Knowledge Copilot Service API
            start_time = time.perf_counter()
            query_obj = KnowledgeQuery(query=question)
            try:
                ans_obj = self.copilot_service.ask(query_obj)
                answer_text = ans_obj.answer
                citations = ans_obj.citations or []
                evidence_text = ans_obj.supporting_evidence or ""
                analysis_text = ans_obj.engineering_analysis or ""
                confidence = ans_obj.confidence
                response_mode = getattr(ans_obj, "response_mode", "Fact Lookup")
                comparison_data = getattr(ans_obj, "comparison_data", None)
                chunks_count = ans_obj.retrieval_statistics.get("selected_chunks", len(citations))
            except Exception as e:
                logger.error(f"Error querying copilot for {q_id}: {e}")
                answer_text = f"Error generating answer: {e}"
                citations = []
                evidence_text = ""
                analysis_text = ""
                confidence = 0.0
                response_mode = "Error"
                comparison_data = None
                chunks_count = 0

            latency = round(time.perf_counter() - start_time, 2)
            latencies.append(latency)

            # Compile full context text for metric evaluation
            full_context = f"{evidence_text}\n{analysis_text}".strip()

            # 2. Calculate RAGAS metrics
            faithfulness = self.calculator.calculate_faithfulness(answer_text, full_context)
            answer_relevancy = self.calculator.calculate_answer_relevancy(question, answer_text)
            context_precision = self.calculator.calculate_context_precision(question, citations, chunks_count)
            context_recall = self.calculator.calculate_context_recall(ground_truth, full_context)
            context_relevancy = self.calculator.calculate_context_relevancy(question, full_context)
            response_correctness = self.calculator.calculate_response_correctness(answer_text, ground_truth)

            overall_score = round(
                (faithfulness * 0.25) +
                (answer_relevancy * 0.20) +
                (context_precision * 0.15) +
                (context_recall * 0.15) +
                (context_relevancy * 0.15) +
                (response_correctness * 0.10),
                2
            )

            is_pass = faithfulness >= min_faithfulness and overall_score >= 0.70
            failure_reason = ""
            if not is_pass:
                reasons = []
                if faithfulness < min_faithfulness:
                    reasons.append(f"Faithfulness score ({faithfulness}) below threshold ({min_faithfulness})")
                if overall_score < 0.70:
                    reasons.append(f"Overall score ({overall_score}) below benchmark 0.70 limit")
                failure_reason = "; ".join(reasons)

            q_record = {
                "question_id": q_id,
                "question": question,
                "question_type": q_item.get("question_type", "General"),
                "ground_truth": ground_truth,
                "final_answer": answer_text,
                "retrieved_context": full_context,
                "similarity_scores": [c.get("similarity", 0.85) for c in citations],
                "citations": citations,
                "confidence": confidence,
                "response_mode": response_mode,
                "comparison_data": comparison_data,
                "response_latency_seconds": latency,
                "scores": {
                    "faithfulness": faithfulness,
                    "answer_relevancy": answer_relevancy,
                    "context_precision": context_precision,
                    "context_recall": context_recall,
                    "context_relevancy": context_relevancy,
                    "response_correctness": response_correctness,
                    "overall_score": overall_score,
                },
                "status": "PASS" if is_pass else "FAIL",
                "failure_reason": failure_reason,
            }

            evaluated_records.append(q_record)

            # 3. Save individual per-question JSON report
            question_filename = f"question_{(idx):03d}.json"
            q_run_file = run_questions_dir / question_filename
            q_latest_file = latest_questions_dir / question_filename

            with open(q_run_file, "w", encoding="utf-8") as f:
                json.dump(q_record, f, indent=2)
            with open(q_latest_file, "w", encoding="utf-8") as f:
                json.dump(q_record, f, indent=2)

        # 4. Compute overall benchmark statistics
        num_eval = len(evaluated_records)
        avg_faithfulness = round(sum(r["scores"]["faithfulness"] for r in evaluated_records) / num_eval, 2)
        avg_relevancy = round(sum(r["scores"]["answer_relevancy"] for r in evaluated_records) / num_eval, 2)
        avg_precision = round(sum(r["scores"]["context_precision"] for r in evaluated_records) / num_eval, 2)
        avg_recall = round(sum(r["scores"]["context_recall"] for r in evaluated_records) / num_eval, 2)
        avg_ctx_relevancy = round(sum(r["scores"]["context_relevancy"] for r in evaluated_records) / num_eval, 2)
        avg_correctness = round(sum(r["scores"]["response_correctness"] for r in evaluated_records) / num_eval, 2)
        avg_overall = round(sum(r["scores"]["overall_score"] for r in evaluated_records) / num_eval, 2)

        avg_latency = round(sum(latencies) / num_eval, 2)
        sorted_latencies = sorted(latencies)
        p95_index = math.ceil(0.95 * num_eval) - 1
        p95_latency = sorted_latencies[max(0, min(p95_index, num_eval - 1))]

        sorted_by_score = sorted(evaluated_records, key=lambda x: x["scores"]["overall_score"])
        lowest_scoring = sorted_by_score[:3]
        highest_scoring = sorted_by_score[-3:]

        summary_payload = {
            "evaluation_timestamp": timestamp,
            "questions_evaluated": num_eval,
            "metrics_summary": {
                "faithfulness": avg_faithfulness,
                "answer_relevancy": avg_relevancy,
                "context_precision": avg_precision,
                "context_recall": avg_recall,
                "context_relevancy": avg_ctx_relevancy,
                "response_correctness": avg_correctness,
                "overall_score": avg_overall,
            },
            "latency_summary": {
                "average_latency_seconds": avg_latency,
                "p95_latency_seconds": p95_latency,
                "min_latency_seconds": min(latencies),
                "max_latency_seconds": max(latencies),
            },
            "lowest_scoring_questions": lowest_scoring,
            "highest_scoring_questions": highest_scoring,
            "detailed_results": evaluated_records,
        }

        # Save summary JSON files
        for target_json_path in [
            run_dir / "summary.json",
            latest_dir / "summary.json",
            self.evaluation_dir / "benchmark_results.json",
        ]:
            with open(target_json_path, "w", encoding="utf-8") as f:
                json.dump(summary_payload, f, indent=2)

        # 5. Generate HTML Summary Dashboard
        self._generate_html_report(summary_payload, run_dir / "summary.html")
        self._generate_html_report(summary_payload, latest_dir / "summary.html")

        # 6. Display Console Summary Output
        self._print_console_summary(summary_payload)

        return summary_payload

    def _generate_html_report(self, summary: Dict[str, Any], output_path: Path):
        """Generates a styled, human-readable HTML dashboard report."""
        ms = summary["metrics_summary"]
        ls = summary["latency_summary"]
        results = summary["detailed_results"]
        lowest = summary["lowest_scoring_questions"]

        rows_html = []
        for idx, r in enumerate(results, start=1):
            q_file = f"questions/question_{idx:03d}.json"
            status_badge = (
                '<span style="background:#dcfce7;color:#166534;padding:3px 8px;border-radius:12px;font-weight:bold;font-size:11px;">PASS</span>'
                if r["status"] == "PASS"
                else '<span style="background:#fee2e2;color:#991b1b;padding:3px 8px;border-radius:12px;font-weight:bold;font-size:11px;">FAIL</span>'
            )
            rows_html.append(f"""
            <tr style="border-bottom:1px solid #e5e7eb;">
                <td style="padding:10px;font-weight:bold;">{r['question_id']}</td>
                <td style="padding:10px;">{r['question']}</td>
                <td style="padding:10px;"><span style="font-family:monospace;font-size:12px;color:#4b5563;">{r['question_type']}</span></td>
                <td style="padding:10px;text-align:center;">{r['scores']['faithfulness']}</td>
                <td style="padding:10px;text-align:center;">{r['scores']['answer_relevancy']}</td>
                <td style="padding:10px;text-align:center;">{r['scores']['context_precision']}</td>
                <td style="padding:10px;text-align:center;">{r['scores']['context_recall']}</td>
                <td style="padding:10px;text-align:center;font-weight:bold;color:#4f46e5;">{r['scores']['overall_score']}</td>
                <td style="padding:10px;text-align:center;">{r['response_latency_seconds']}s</td>
                <td style="padding:10px;text-align:center;">{status_badge}</td>
                <td style="padding:10px;text-align:center;"><a href="{q_file}" target="_blank" style="color:#4f46e5;text-decoration:none;font-weight:bold;">View JSON</a></td>
            </tr>
            """)

        lowest_html = []
        for low in lowest:
            lowest_html.append(f"""
            <div style="background:#fef2f2;border:1px solid #fecaca;padding:12px;border-radius:10px;margin-bottom:10px;">
                <div style="font-weight:bold;color:#991b1b;">[{low['question_id']}] {low['question']}</div>
                <div style="font-size:12px;color:#7f1d1d;margin-top:4px;">
                    <strong>Overall Score:</strong> {low['scores']['overall_score']} | <strong>Faithfulness:</strong> {low['scores']['faithfulness']} | <strong>Reason:</strong> {low['failure_reason'] or 'Lower overlap with ground truth'}
                </div>
            </div>
            """)

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>ConstructionLens RAGAS Evaluation Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 24px; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: #ffffff; border-radius: 16px; border: 1px solid #e2e8f0; padding: 32px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }}
        .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #f1f5f9; padding-bottom: 16px; margin-bottom: 24px; }}
        .header h1 {{ margin: 0; font-size: 24px; color: #1e1b4b; }}
        .badge {{ background: #4f46e5; color: #ffffff; padding: 6px 12px; border-radius: 20px; font-weight: bold; font-size: 12px; text-transform: uppercase; tracking: 0.1em; }}
        .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 28px; }}
        .card {{ background: #f8fafc; border: 1px solid #e2e8f0; padding: 18px; border-radius: 12px; text-align: center; }}
        .card-val {{ font-size: 28px; font-weight: 800; color: #4f46e5; margin-top: 4px; }}
        .card-lbl {{ font-size: 11px; font-weight: bold; text-transform: uppercase; color: #64748b; letter-spacing: 0.05em; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 16px; font-size: 13px; }}
        th {{ background: #f1f5f9; text-align: left; padding: 10px; font-size: 11px; text-transform: uppercase; color: #475569; }}
        .section-title {{ font-size: 18px; font-weight: bold; margin-top: 28px; color: #1e293b; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div>
                <h1>ConstructionLens RAGAS Evaluation</h1>
                <div style="font-size:12px;color:#64748b;margin-top:4px;">Run Timestamp: {summary['evaluation_timestamp']}</div>
            </div>
            <div class="badge">RAGAS Benchmark 1.0</div>
        </div>

        <div class="grid">
            <div class="card">
                <div class="card-lbl">Questions Evaluated</div>
                <div class="card-val">{summary['questions_evaluated']}</div>
            </div>
            <div class="card">
                <div class="card-lbl">Faithfulness</div>
                <div class="card-val">{ms['faithfulness']}</div>
            </div>
            <div class="card">
                <div class="card-lbl">Answer Relevancy</div>
                <div class="card-val">{ms['answer_relevancy']}</div>
            </div>
            <div class="card">
                <div class="card-lbl">Overall RAG Score</div>
                <div class="card-val">{ms['overall_score']}</div>
            </div>
        </div>

        <div class="grid" style="grid-template-columns: repeat(3, 1fr);">
            <div class="card">
                <div class="card-lbl">Context Precision</div>
                <div class="card-val">{ms['context_precision']}</div>
            </div>
            <div class="card">
                <div class="card-lbl">Context Recall</div>
                <div class="card-val">{ms['context_recall']}</div>
            </div>
            <div class="card">
                <div class="card-lbl">Average Latency</div>
                <div class="card-val">{ls['average_latency_seconds']}s</div>
            </div>
        </div>

        <div class="section-title">Lowest-Scoring Question Diagnostics</div>
        <div style="margin-top:12px;">
            {"".join(lowest_html)}
        </div>

        <div class="section-title">Detailed Per-Question Benchmarks</div>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Question</th>
                    <th>Type</th>
                    <th style="text-align:center;">Faithfulness</th>
                    <th style="text-align:center;">Relevancy</th>
                    <th style="text-align:center;">Precision</th>
                    <th style="text-align:center;">Recall</th>
                    <th style="text-align:center;">Overall</th>
                    <th style="text-align:center;">Latency</th>
                    <th style="text-align:center;">Status</th>
                    <th style="text-align:center;">Diagnostic</th>
                </tr>
            </thead>
            <tbody>
                {"".join(rows_html)}
            </tbody>
        </table>
    </div>
</body>
</html>
"""
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    def _print_console_summary(self, summary: Dict[str, Any]):
        """Prints formatted benchmark summary to stdout matching CLI requirements."""
        ms = summary["metrics_summary"]
        ls = summary["latency_summary"]
        lowest = summary["lowest_scoring_questions"]

        print("\n" + "=" * 60)
        print("          CONSTRUCTIONLENS RAGAS EVALUATION SUMMARY          ")
        print("=" * 60)
        print(f"Questions Evaluated: {summary['questions_evaluated']}")
        print("-" * 60)
        print(f"Faithfulness:        {ms['faithfulness']:.2f}")
        print(f"Answer Relevancy:    {ms['answer_relevancy']:.2f}")
        print(f"Context Precision:   {ms['context_precision']:.2f}")
        print(f"Context Recall:      {ms['context_recall']:.2f}")
        print(f"Context Relevancy:   {ms['context_relevancy']:.2f}")
        print(f"Response Correctness:{ms['response_correctness']:.2f}")
        print(f"Overall RAG Score:   {ms['overall_score']:.2f}")
        print("-" * 60)
        print(f"Average Latency:     {ls['average_latency_seconds']} sec")
        print(f"P95 Latency:         {ls['p95_latency_seconds']} sec")
        print("-" * 60)
        print("Lowest-scoring questions:")
        for idx, low in enumerate(lowest, start=1):
            print(f"\n{idx}. [{low['question_id']}] {low['question']}")
            print(f"   Score:  {low['scores']['overall_score']} | Status: {low['status']}")
            print(f"   Reason: {low['failure_reason'] or 'Lower context overlap'}")
        print("=" * 60 + "\n")


def main():
    evaluator = RAGASEvaluator()
    evaluator.run()


if __name__ == "__main__":
    main()
