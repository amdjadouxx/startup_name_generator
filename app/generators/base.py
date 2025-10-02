"""
Interface de base pour tous les générateurs de noms d'entreprise
"""
from abc import ABC, abstractmethod
from typing import List
from ..models import BusinessName, GenerationRequest

class BaseNameGenerator(ABC):
    """Interface de base pour les générateurs de noms"""
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def generate(self, request: GenerationRequest) -> List[BusinessName]:
        """
        Génère une liste de noms d'entreprise selon la requête
        
        Args:
            request: Paramètres de génération
            
        Returns:
            Liste des noms générés
        """
        pass
    
    def _clean_name(self, name: str) -> str:
        """Nettoie et formate un nom généré"""
        # Supprime les espaces en trop et capitalise
        cleaned = " ".join(name.split()).title()
        # Évite les doublons de mots
        words = cleaned.split()
        if len(words) > 1 and words[0].lower() == words[1].lower():
            cleaned = words[0]
        return cleaned
    
    def _calculate_relevance_score(self, name: str, request: GenerationRequest) -> float:
        """Calcule un score de pertinence simple basé sur les mots-clés"""
        name_lower = name.lower()
        score = 0.0
        total_keywords = len(request.mots_cles)
        
        if total_keywords == 0:
            return 0.5  # Score neutre si pas de mots-clés
        
        for keyword in request.mots_cles:
            if keyword.lower() in name_lower:
                score += 1.0
        
        # Bonus si le secteur est mentionné
        if request.secteur.lower() in name_lower:
            score += 0.5
            
        return min(score / total_keywords, 1.0)