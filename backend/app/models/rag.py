"""Schémas Pydantic pour la recherche vectorielle RAG."""

from pydantic import BaseModel


class Chunk(BaseModel):
    text: str
    opening_name: str


class VectorSearchResponse(BaseModel):
    query: str
    results: list[Chunk]
