"""
Medical knowledge base utilities
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from loguru import logger


class MedicalKnowledgeBase:
    """Load and query medical knowledge base"""

    def __init__(self, data_path: Optional[Path] = None):
        """
        Initialize medical knowledge base

        Args:
            data_path: Path to medical conditions JSON file
        """
        if data_path is None:
            data_path = (
                Path(__file__).parent.parent.parent
                / "data"
                / "sample"
                / "medical_conditions.json"
            )

        self.data_path = data_path
        self.conditions = self._load_conditions()
        logger.info(f"Loaded {len(self.conditions)} medical conditions")

    def _load_conditions(self) -> List[Dict[str, Any]]:
        """Load medical conditions from JSON file"""
        try:
            with open(self.data_path, "r") as f:
                data = json.load(f)
                # Ensure we return a list
                if isinstance(data, list):
                    return data
                else:
                    logger.error("JSON file does not contain a list")
                    return []
        except Exception as e:
            logger.error(f"Failed to load medical data: {e}")
            return []

    def search_by_symptoms(self, symptoms: List[str]) -> List[Dict[str, Any]]:
        """
        Search for conditions matching given symptoms

        Args:
            symptoms: List of symptoms to search for

        Returns:
            List of matching conditions with relevance scores
        """
        matches = []

        for condition in self.conditions:
            condition_symptoms = [s.lower() for s in condition["symptoms"]]
            query_symptoms = [s.lower() for s in symptoms]

            # Calculate overlap
            overlap = len(set(condition_symptoms) & set(query_symptoms))

            if overlap > 0:
                matches.append(
                    {
                        **condition,
                        "symptom_matches": overlap,
                        "total_symptoms": len(condition_symptoms),
                        "match_percentage": (overlap / len(condition_symptoms)) * 100,
                    }
                )

        # Sort by relevance
        matches.sort(key=lambda x: x["match_percentage"], reverse=True)

        return matches

    def get_condition_info(self, condition_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific condition"""
        for condition in self.conditions:
            if condition["condition"].lower() == condition_name.lower():
                return condition
        return None


# Example usage
if __name__ == "__main__":
    kb = MedicalKnowledgeBase()

    # Test search
    results = kb.search_by_symptoms(["fever", "cough"])
    print(f"Found {len(results)} matching conditions:")
    for result in results:
        print(f"  - {result['condition']}: {result['match_percentage']:.0f}% match")
