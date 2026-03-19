"""Retrieval-Augmented Generation (RAG) conceptual skeleton."""

import logging

import httpx

from app.core.config import LLM_METADATA, settings

logger = logging.getLogger(__name__)


async def embed_text(text: str) -> list[float]:
    """Convert a text string into a vector embedding.

    TODO: Implement your chosen embedding model here (e.g. Google, OpenAI, HuggingFace).
    Returns a dummy vector for the skeleton.
    """
    logger.debug("Generating embedding for text: %s...", text[:20])
    return [0.0] * 1536  # Standard size (e.g. text-embedding-ada-002)


async def search_knowledge(query: str, top_k: int | None = None) -> list[dict]:
    """Search Qdrant for documents similar to the query using its REST API.

    Requires the Qdrant container to be running and a collection to be created.
    """
    rag_config = LLM_METADATA.get("rag", {})
    if not rag_config.get("enabled", False):
        return []

    limit = top_k or rag_config.get("top_k", 3)
    collection = rag_config.get("collection_name", "knowledge")

    vector = await embed_text(query)
    search_url = f"{settings.qdrant_url}/collections/{collection}/points/search"
    payload = {
        "vector": vector,
        "limit": limit,
        "with_payload": True,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(search_url, json=payload)

        if response.is_success:
            return response.json().get("result", [])
        if response.status_code == 404:
            logger.warning("RAG collection '%s' not found.", collection)
        else:
            logger.error("Qdrant search failed: %s", response.text)
    except Exception as e:
        logger.exception("Failed to connect to Qdrant for RAG search.")

    return []
