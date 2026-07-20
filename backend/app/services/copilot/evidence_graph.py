"""Evidence Graph Builder Module for ConstructionLens AI Engineering Copilot.

Constructs an in-memory entity-relationship knowledge graph from retrieved candidate chunks
(Entities -> Parameters -> Documents -> Vendors -> Statuses) to enable cross-document reasoning.
"""

import re
from typing import List, Dict, Any
from app.core.logging import logger
from app.services.retrieval.models import RetrievalCandidate


class EvidenceGraphBuilder:
    """Builds relational entity-parameter triples from retrieved candidate context."""

    def build_graph(self, chunks: List[RetrievalCandidate]) -> Dict[str, Any]:
        """Extracts entities, parameters, standards, and vendor tags to build a relational graph.

        Args:
            chunks: Collection of retrieved candidate chunks.

        Returns:
            Dictionary containing nodes, edges, and a formatted graph summary string.
        """
        if not chunks:
            return {"nodes": [], "edges": [], "summary": ""}

        logger.info(f"Building post-retrieval evidence graph from {len(chunks)} candidate chunks.")
        nodes = []
        edges = []

        for chunk in chunks:
            doc_name = chunk.metadata.get("source_document") or chunk.document_id
            page = chunk.metadata.get("page_number") or "N/A"
            text = chunk.text

            # Extract equipment & vendor entities
            equipments = re.findall(r"\b(UPS|Chiller|Cooling Tower|CRAH|Transformer|Switchgear|Battery)\b", text, re.IGNORECASE)
            vendors = re.findall(r"\b(Vertiv|BAC|Trane|Schneider|ABB|PowerSystems|Cummins)\b", text, re.IGNORECASE)
            params = re.findall(r"\b\d+(\.\d+)?\s*(kVA|kW|gpm|GPM|%|MVA|MW|V|A|Hz|minutes)\b", text, re.IGNORECASE)
            statuses = re.findall(r"\b(non-conformance|non-conforming|compliant|deviation|delay)\b", text, re.IGNORECASE)

            doc_node = f"Doc:{doc_name}:P{page}"
            nodes.append(doc_node)

            for eq in set(equipments):
                eq_node = f"Equipment:{eq.upper()}"
                nodes.append(eq_node)
                edges.append({"source": doc_node, "relation": "DESCRIBES", "target": eq_node})

            for p in set(match[0] if isinstance(match, tuple) else match for match in params):
                param_node = f"Parameter:{p}"
                nodes.append(param_node)
                edges.append({"source": doc_node, "relation": "SPECIFIES", "target": param_node})

            for v in set(vendors):
                v_node = f"Vendor:{v.capitalize()}"
                nodes.append(v_node)
                edges.append({"source": doc_node, "relation": "PROPOSES", "target": v_node})

            for s in set(statuses):
                s_node = f"Status:{s.capitalize()}"
                nodes.append(s_node)
                edges.append({"source": doc_node, "relation": "HAS_STATUS", "target": s_node})

        # Compile human-readable graph summary for prompt injection
        unique_edges = list({f"{e['source']} --({e['relation']})--> {e['target']}" for e in edges})
        graph_summary = "### Post-Retrieval Knowledge Graph Triples:\n" + "\n".join(unique_edges[:15])

        logger.info(f"Evidence graph built: {len(set(nodes))} unique nodes, {len(unique_edges)} edges.")
        return {
            "nodes": list(set(nodes)),
            "edges": edges,
            "summary": graph_summary,
        }
