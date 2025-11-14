"""
Prior Art Search Module - Semantic and keyword-based patent search.
"""

import json
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime
from bs4 import BeautifulSoup
import logging

try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    logging.warning("sentence-transformers not available. Semantic search will be limited.")

from models import PriorArt, InventionProfile
from config import Config

logger = logging.getLogger(__name__)


class PriorArtSearcher:
    """Searches for prior art using multiple strategies."""

    def __init__(self):
        """Initialize prior art searcher."""
        self.google_api_key = Config.GOOGLE_SEARCH_API_KEY
        self.search_engine_id = Config.GOOGLE_SEARCH_ENGINE_ID

        # Initialize semantic search model if available
        self.embedding_model = None
        if EMBEDDINGS_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
                logger.info("Loaded semantic embedding model")
            except Exception as e:
                logger.warning(f"Could not load embedding model: {e}")

    def generate_search_queries(self, invention: InventionProfile) -> List[str]:
        """
        Generate multiple search queries from invention profile.

        Args:
            invention: InventionProfile to search for

        Returns:
            List of search query strings
        """
        queries = []

        # Query 1: Title-based
        queries.append(invention.title)

        # Query 2: Problem-solution based
        problem_keywords = self._extract_keywords(invention.technical_problem)
        solution_keywords = self._extract_keywords(invention.proposed_solution)
        queries.append(f"{' '.join(problem_keywords[:5])} {' '.join(solution_keywords[:5])}")

        # Query 3: Key innovations
        if invention.key_innovations:
            innovation_text = " ".join(invention.key_innovations)
            queries.append(innovation_text[:200])

        # Query 4: Hardware-specific
        if invention.hardware_components:
            hw_terms = [comp.name for comp in invention.hardware_components]
            queries.append(f"{invention.title} {' '.join(hw_terms)}")

        # Query 5: Technical field specific
        queries.append(f"{invention.technical_field.value} {invention.title}")

        # Deduplicate and clean
        queries = list(set([q.strip() for q in queries if q]))

        logger.info(f"Generated {len(queries)} search queries")
        return queries

    def _extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """
        Extract keywords from text.

        Args:
            text: Input text
            max_keywords: Maximum number of keywords

        Returns:
            List of keywords
        """
        # Simple keyword extraction (can be improved with NLP)
        # Remove common words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'it', 'its'
        }

        words = text.lower().split()
        keywords = [w.strip('.,;:!?()[]{}') for w in words if w.lower() not in stop_words]
        keywords = [k for k in keywords if len(k) > 3]

        return keywords[:max_keywords]

    async def search_google_patents(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Search Google Patents using Custom Search API.

        Args:
            query: Search query
            max_results: Maximum number of results

        Returns:
            List of patent search results
        """
        if not self.google_api_key or not self.search_engine_id:
            logger.warning("Google API credentials not configured")
            return []

        results = []

        try:
            # Google Custom Search API
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': self.search_engine_id,
                'q': f"{query} patent",
                'num': min(max_results, 10),  # API limit
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()

            if 'items' in data:
                for item in data['items']:
                    results.append({
                        'title': item.get('title', ''),
                        'link': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'source': 'google_patents'
                    })

            logger.info(f"Found {len(results)} results for query: {query[:50]}")

        except Exception as e:
            logger.error(f"Error searching Google Patents: {e}")

        return results

    async def search_with_semantic_similarity(
        self,
        invention: InventionProfile,
        candidate_patents: List[Dict[str, Any]]
    ) -> List[PriorArt]:
        """
        Rank patents by semantic similarity.

        Args:
            invention: InventionProfile
            candidate_patents: List of candidate patents from keyword search

        Returns:
            Ranked list of PriorArt
        """
        if not self.embedding_model or not candidate_patents:
            logger.warning("Semantic search not available or no candidates")
            return []

        try:
            # Create invention embedding
            invention_text = f"{invention.title}. {invention.technical_problem}. {invention.proposed_solution}"
            invention_embedding = self.embedding_model.encode([invention_text])[0]

            # Create patent embeddings
            patent_texts = [
                f"{p.get('title', '')}. {p.get('snippet', '')}"
                for p in candidate_patents
            ]
            patent_embeddings = self.embedding_model.encode(patent_texts)

            # Calculate cosine similarity
            from numpy.linalg import norm

            similarities = []
            for i, patent_emb in enumerate(patent_embeddings):
                similarity = np.dot(invention_embedding, patent_emb) / (
                    norm(invention_embedding) * norm(patent_emb)
                )
                similarities.append({
                    'patent': candidate_patents[i],
                    'similarity': float(similarity)
                })

            # Sort by similarity
            similarities.sort(key=lambda x: x['similarity'], reverse=True)

            # Convert to PriorArt objects
            prior_art_list = []
            for item in similarities[:20]:  # Top 20
                patent = item['patent']
                prior_art = PriorArt(
                    title=patent.get('title', 'Unknown'),
                    abstract=patent.get('snippet', ''),
                    publication_number=self._extract_patent_number(patent.get('link', '')),
                    similarity_score=item['similarity'],
                    relevance_reason=f"Semantic similarity: {item['similarity']:.3f}",
                    key_differences=[]  # To be filled by analysis
                )
                prior_art_list.append(prior_art)

            logger.info(f"Ranked {len(prior_art_list)} patents by semantic similarity")
            return prior_art_list

        except Exception as e:
            logger.error(f"Error in semantic similarity ranking: {e}")
            return []

    def _extract_patent_number(self, url: str) -> Optional[str]:
        """Extract patent number from URL."""
        # Simple extraction from Google Patents URL
        if 'patents.google.com/patent/' in url:
            parts = url.split('/patent/')
            if len(parts) > 1:
                return parts[1].split('/')[0].split('?')[0]
        return None

    async def search(
        self,
        invention: InventionProfile,
        max_results: int = 20
    ) -> List[PriorArt]:
        """
        Comprehensive prior art search combining keyword and semantic methods.

        Args:
            invention: InventionProfile to search for
            max_results: Maximum number of results

        Returns:
            Ranked list of PriorArt
        """
        logger.info(f"Starting prior art search for: {invention.title}")

        # Step 1: Generate search queries
        queries = self.generate_search_queries(invention)

        # Step 2: Keyword-based search
        all_candidates = []
        for query in queries[:3]:  # Use top 3 queries
            results = await self.search_google_patents(query, max_results=10)
            all_candidates.extend(results)

        # Deduplicate by link
        seen_links = set()
        unique_candidates = []
        for candidate in all_candidates:
            link = candidate.get('link', '')
            if link and link not in seen_links:
                seen_links.add(link)
                unique_candidates.append(candidate)

        logger.info(f"Found {len(unique_candidates)} unique candidate patents")

        # Step 3: Semantic ranking
        if self.embedding_model:
            prior_art = await self.search_with_semantic_similarity(invention, unique_candidates)
        else:
            # Fallback: convert to PriorArt without semantic ranking
            prior_art = []
            for candidate in unique_candidates[:max_results]:
                prior_art.append(PriorArt(
                    title=candidate.get('title', 'Unknown'),
                    abstract=candidate.get('snippet', ''),
                    publication_number=self._extract_patent_number(candidate.get('link', '')),
                    similarity_score=0.5,  # Default score
                    relevance_reason="Keyword match",
                    key_differences=[]
                ))

        return prior_art[:max_results]

    async def analyze_differences(
        self,
        invention: InventionProfile,
        prior_art: PriorArt,
        llm_client: Any
    ) -> List[str]:
        """
        Use LLM to analyze key differences between invention and prior art.

        Args:
            invention: Our invention
            prior_art: Prior art reference
            llm_client: LLM client for analysis

        Returns:
            List of key differences
        """
        prompt = f"""Compare this invention with prior art and identify key differences:

Our Invention:
Title: {invention.title}
Problem: {invention.technical_problem}
Solution: {invention.proposed_solution}
Key Innovations: {', '.join(invention.key_innovations)}

Prior Art:
Title: {prior_art.title}
Abstract: {prior_art.abstract}

List 3-5 key technical differences that make our invention novel and non-obvious.
Focus on:
- Different technical approach
- Novel hardware requirements
- Improved performance/efficiency
- Different problem being solved
- Inventive concepts not present in prior art

Return as JSON array of strings."""

        try:
            response = llm_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2000,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}]
            )

            response_text = response.content[0].text

            # Parse JSON
            if "```json" in response_text:
                json_text = response_text.split("```json")[1].split("```")[0].strip()
            else:
                json_text = response_text.strip()

            differences = json.loads(json_text)
            return differences if isinstance(differences, list) else [differences]

        except Exception as e:
            logger.error(f"Error analyzing differences: {e}")
            return ["Analysis pending"]
