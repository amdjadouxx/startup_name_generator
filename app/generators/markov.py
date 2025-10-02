"""
Générateur de noms utilisant les chaînes de Markov
"""
import random
import re
from typing import List, Dict
from collections import defaultdict
from .base import BaseNameGenerator
from ..models import BusinessName, GenerationRequest

class MarkovGenerator(BaseNameGenerator):
    """Générateur basé sur les chaînes de Markov"""
    
    def __init__(self):
        super().__init__("Markov")
        # Corpus de noms d'entreprises existantes pour entraîner le modèle
        self.company_names = [
            "Google", "Facebook", "Microsoft", "Apple", "Amazon", "Tesla", "Netflix",
            "Spotify", "Airbnb", "Uber", "Linkedin", "Twitter", "Instagram", "TikTok",
            "Snapchat", "Pinterest", "Reddit", "Discord", "Zoom", "Slack", "Dropbox",
            "Adobe", "Oracle", "Salesforce", "Shopify", "Square", "PayPal", "Stripe",
            "Twilio", "Zendesk", "HubSpot", "Mailchimp", "Canva", "Figma", "Notion",
            "Trello", "Asana", "Monday", "Atlassian", "GitLab", "GitHub"
        ]
        self.chain = self._build_markov_chain()
    
    def _build_markov_chain(self, order: int = 2) -> Dict:
        """Construit une chaîne de Markov d'ordre 2 à partir du corpus"""
        chain = defaultdict(list)
        
        for name in self.company_names:
            # Ajoute des marqueurs de début et fin
            padded_name = "^" * order + name.lower() + "$" * order
            
            # Crée les transitions
            for i in range(len(padded_name) - order):
                key = padded_name[i:i + order]
                next_char = padded_name[i + order]
                chain[key].append(next_char)
        
        return dict(chain)
    
    def _generate_markov_name(self, max_length: int = 12) -> str:
        """Génère un nom en utilisant la chaîne de Markov"""
        if not self.chain:
            return ""
        
        # Commence par un état initial
        current_state = "^" * 2
        result = ""
        
        for _ in range(max_length):
            if current_state not in self.chain:
                break
                
            next_chars = self.chain[current_state]
            if not next_chars:
                break
                
            next_char = random.choice(next_chars)
            
            if next_char == "$":  # Fin du mot
                break
                
            if next_char != "^":  # Pas un marqueur de début
                result += next_char
                
            # Met à jour l'état
            current_state = current_state[1:] + next_char
        
        return result.capitalize()
    
    def _inject_keywords(self, base_name: str, request: GenerationRequest) -> str:
        """Injecte des mots-clés dans le nom généré"""
        if not request.mots_cles:
            return base_name
            
        keyword = random.choice(request.mots_cles)
        
        # Différentes stratégies d'injection
        strategies = [
            lambda: keyword.capitalize() + base_name,  # Préfixe
            lambda: base_name + keyword.capitalize(),  # Suffixe
            lambda: f"{keyword.capitalize()}{base_name}",  # Fusion
        ]
        
        strategy = random.choice(strategies)
        return strategy()
    
    def generate(self, request: GenerationRequest) -> List[BusinessName]:
        """Génère des noms en utilisant les chaînes de Markov"""
        names = []
        
        # Génère plus de noms que demandé pour avoir du choix
        for _ in range(request.nombre_noms * 3):
            base_name = self._generate_markov_name()
            
            if base_name and len(base_name) > 2:  # Filtre les noms trop courts
                # Parfois injecte des mots-clés
                if random.random() < 0.7:  # 70% de chance
                    name = self._inject_keywords(base_name, request)
                else:
                    name = base_name
                
                cleaned_name = self._clean_name(name)
                if cleaned_name and len(cleaned_name) <= 20:  # Filtre les noms trop longs
                    score = self._calculate_relevance_score(cleaned_name, request)
                    names.append(BusinessName(
                        nom=cleaned_name,
                        score_pertinence=score,
                        generateur_utilise=self.name
                    ))
        
        # Supprime les doublons et trie par score
        unique_names = {}
        for name in names:
            if name.nom not in unique_names:
                unique_names[name.nom] = name
        
        sorted_names = sorted(unique_names.values(), 
                            key=lambda x: x.score_pertinence or 0, 
                            reverse=True)
        
        return sorted_names[:request.nombre_noms * 2]