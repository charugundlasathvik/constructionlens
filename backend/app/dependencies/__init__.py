"""FastAPI Dependency Injection Providers for ConstructionLens Backend.

Instantiates and exposes singleton references to processing, embedding, database,
retrieval, generation, and agent services.
"""

from typing import Optional

from app.services.document.service import DocumentProcessingService
from app.services.embedding.service import EmbeddingService
from app.services.embedding.providers.sentence_transformer import SentenceTransformerEmbeddingProvider
from app.services.embedding.cache import InMemoryEmbeddingCache
from app.services.vectorstore.service import VectorStoreService
from app.services.vectorstore.providers.supabase_pgvector import SupabasePgVectorProvider
from app.services.retrieval.service import RetrievalService
from app.services.retrieval.encoder import EmbeddingServiceQueryEncoder
from app.services.prompts.composer import KnowledgePromptComposer, CompliancePromptComposer
from app.services.prompts.templates.knowledge import KnowledgePromptTemplate
from app.services.prompts.templates.compliance import CompliancePromptTemplate
from app.services.generation.service import GenerationService
from app.services.generation.providers.groq import GroqProvider
from app.services.copilot.service import KnowledgeCopilotService
from app.services.compliance.service import ComplianceService
from app.services.schedule.predictor import ScheduleRiskPredictor
from app.services.schedule.service import ScheduleRiskService
from app.services.supply_chain.risk_engine import SupplyChainRiskEngine
from app.services.supply_chain.alternative_supplier import AlternativeSupplierEngine
from app.services.supply_chain.service import SupplyChainVisibilityService
from app.services.commissioning.service import CommissioningService
from app.services.photos.service import PhotoManagementService


# 1. Document Processing Service
_document_service = DocumentProcessingService()

def get_document_service() -> DocumentProcessingService:
    return _document_service


# 2. Embedding Service
_embedding_provider = SentenceTransformerEmbeddingProvider()
_embedding_cache = InMemoryEmbeddingCache()
_embedding_service = EmbeddingService(provider=_embedding_provider, cache=_embedding_cache)

def get_embedding_service() -> EmbeddingService:
    return _embedding_service


from app.services.vectorstore.providers.in_memory import InMemoryVectorStoreProvider

# 3. Vector Store Service
_vector_store_provider = InMemoryVectorStoreProvider()
_vector_store_service = VectorStoreService(provider=_vector_store_provider)

def get_vector_store_service() -> VectorStoreService:
    return _vector_store_service


# 4. Retrieval Service
_query_encoder = EmbeddingServiceQueryEncoder(embedding_service=_embedding_service)
_retrieval_service = RetrievalService(vector_store=_vector_store_service, query_encoder=_query_encoder)

def get_retrieval_service() -> RetrievalService:
    return _retrieval_service


# 5. Generation Service (shared by Copilot and Compliance)
_groq_provider = GroqProvider()
_generation_service = GenerationService(provider=_groq_provider)

def get_generation_service() -> GenerationService:
    return _generation_service


# 6. Project Knowledge Copilot Service
_knowledge_composer = KnowledgePromptComposer(template=KnowledgePromptTemplate())
_copilot_service = KnowledgeCopilotService(
    retrieval_service=_retrieval_service,
    prompt_composer=_knowledge_composer,
    generation_service=_generation_service
)

def get_copilot_service() -> KnowledgeCopilotService:
    return _copilot_service


# 7. Compliance Service
_compliance_composer = CompliancePromptComposer(template=CompliancePromptTemplate())
_compliance_service = ComplianceService(
    retrieval_service=_retrieval_service,
    prompt_composer=_compliance_composer,
    generation_service=_generation_service
)

def get_compliance_service() -> ComplianceService:
    return _compliance_service


# 8. Schedule Risk Service
_schedule_predictor = ScheduleRiskPredictor(
    retrieval_service=_retrieval_service,
    compliance_service=_compliance_service
)
_schedule_service = ScheduleRiskService(predictor=_schedule_predictor)

def get_schedule_service() -> ScheduleRiskService:
    return _schedule_service


# 9. Supply Chain Service
_supply_chain_risk_engine = SupplyChainRiskEngine(
    retrieval_service=_retrieval_service,
    compliance_service=_compliance_service
)
_alternative_supplier_engine = AlternativeSupplierEngine()
_supply_chain_service = SupplyChainVisibilityService(
    schedule_service=_schedule_service,
    risk_engine=_supply_chain_risk_engine,
    alternative_engine=_alternative_supplier_engine
)

def get_supply_chain_service() -> SupplyChainVisibilityService:
    return _supply_chain_service


# 10. Commissioning Service
_commissioning_service = CommissioningService(
    schedule_service=_schedule_service,
    supply_chain_service=_supply_chain_service
)

def get_commissioning_service() -> CommissioningService:
    return _commissioning_service


# 11. Photo Management Service
_photo_service = PhotoManagementService()

def get_photo_service() -> PhotoManagementService:
    return _photo_service

