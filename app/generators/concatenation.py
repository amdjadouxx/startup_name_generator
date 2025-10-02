"""
Générateur de noms par concaténation de mots-clés et suffixes
"""
import random
from typing import List
from .base import BaseNameGenerator
from ..models import BusinessName, GenerationRequest
from ..core.config import Config

class ConcatenationGenerator(BaseNameGenerator):
    """Générateur basé sur la concaténation de mots-clés avec des suffixes"""
    
    def __init__(self):
        super().__init__("Concatenation")
    
    def generate(self, request: GenerationRequest) -> List[BusinessName]:
        """Génère des noms par concaténation"""
        names = []
        suffixes = Config.get_suffixes_for_style(request.style.value)
        
        # Génère des noms basés sur chaque mot-clé
        for keyword in request.mots_cles:
            # Avec suffixe
            for suffix in suffixes[:3]:  # Limite à 3 suffixes par mot-clé
                name = self._clean_name(keyword + suffix)
                score = self._calculate_relevance_score(name, request)
                names.append(BusinessName(
                    nom=name,
                    score_pertinence=score,
                    generateur_utilise=self.name
                ))
        
        # Génère des combinaisons de mots-clés
        if len(request.mots_cles) >= 2:
            for i, keyword1 in enumerate(request.mots_cles):
                for j, keyword2 in enumerate(request.mots_cles[i+1:], i+1):
                    # Combinaison simple
                    combined = self._clean_name(f"{keyword1} {keyword2}")
                    score = self._calculate_relevance_score(combined, request)
                    names.append(BusinessName(
                        nom=combined,
                        score_pertinence=score,
                        generateur_utilise=self.name
                    ))
                    
                    # Combinaison avec le secteur
                    if request.secteur:
                        secteur_combined = self._clean_name(f"{keyword1} {request.secteur}")
                        score = self._calculate_relevance_score(secteur_combined, request)
                        names.append(BusinessName(
                            nom=secteur_combined,
                            score_pertinence=score,
                            generateur_utilise=self.name
                        ))
        
        # Retourne les meilleurs noms
        names.sort(key=lambda x: x.score_pertinence or 0, reverse=True)
        return names[:request.nombre_noms * 2]  # Plus de noms pour avoir du choix