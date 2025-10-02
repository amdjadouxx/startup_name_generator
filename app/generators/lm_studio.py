"""
Générateur de noms utilisant LM Studio (API locale compatible OpenAI)
"""
import httpx
import json
import asyncio
from typing import List, Optional
from .base import BaseNameGenerator
from ..models import BusinessName, GenerationRequest
from ..core.config import Config

class LMStudioGenerator(BaseNameGenerator):
    """Générateur utilisant l'API LM Studio locale"""
    
    def __init__(self):
        super().__init__("LM Studio")
        self.base_url = Config.LM_STUDIO_BASE_URL
        self.model_name = Config.LM_STUDIO_MODEL
        self.timeout = 30.0
    
    def _create_prompt(self, request: GenerationRequest) -> str:
        """Crée un prompt optimisé pour la génération de noms"""
        mots_cles_str = ", ".join(request.mots_cles)
        
        prompt = f"""Tu es un expert en branding et création de noms d'entreprise. 
        
Génère exactement {request.nombre_noms} noms d'entreprise originaux et accrocheurs pour:
- Secteur: {request.secteur}
- Style: {request.style.value}
- Mots-clés: {mots_cles_str}

Critères:
- Les noms doivent être courts (2-15 caractères)
- Mémorables et prononçables
- Refléter le style "{request.style.value}"
- Intégrer subtilement les mots-clés
- Éviter les noms trop génériques

Format de réponse: une liste numérotée uniquement avec les noms, sans explication.

Exemple:
1. TechFlow
2. InnovLab
3. DataVibe

Tes {request.nombre_noms} suggestions:"""

        return prompt
    
    async def _call_lm_studio_async(self, prompt: str) -> Optional[str]:
        """Appelle l'API LM Studio de manière asynchrone"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/v1/chat/completions",
                    json={
                        "model": self.model_name,
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        "temperature": 0.8,
                        "max_tokens": 200,
                        "stream": False
                    },
                    headers={
                        "Content-Type": "application/json"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("choices", [{}])[0].get("message", {}).get("content", "")
                else:
                    print(f"Erreur LM Studio: {response.status_code} - {response.text}")
                    return None
                    
        except Exception as e:
            print(f"Erreur de connexion à LM Studio: {e}")
            return None
    
    def _call_lm_studio(self, prompt: str) -> Optional[str]:
        """Wrapper synchrone pour l'appel async"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self._call_lm_studio_async(prompt))
    
    def _parse_response(self, response: str, request: GenerationRequest) -> List[BusinessName]:
        """Parse la réponse de LM Studio et extrait les noms"""
        names = []
        
        if not response:
            return names
        
        # Extrait les noms de la réponse (format numéroté)
        lines = response.strip().split('\n')
        for line in lines:
            line = line.strip()
            # Recherche les lignes numérotées (1. NomEntreprise, 1) NomEntreprise, etc.)
            if line and (line[0].isdigit() or line.startswith('-')):
                # Supprime la numérotation
                name = line
                for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.', 
                              '11.', '12.', '13.', '14.', '15.', '1)', '2)', '3)', '4)', '5)',
                              '6)', '7)', '8)', '9)', '10)', '11)', '12)', '13)', '14)', '15)',
                              '-', '•', '*']:
                    if name.startswith(prefix):
                        name = name[len(prefix):].strip()
                        break
                
                # Nettoie le nom
                cleaned_name = self._clean_name(name)
                
                if cleaned_name and len(cleaned_name) >= 2:
                    score = self._calculate_relevance_score(cleaned_name, request)
                    names.append(BusinessName(
                        nom=cleaned_name,
                        score_pertinence=score,
                        generateur_utilise=self.name
                    ))
        
        return names
    
    def generate(self, request: GenerationRequest) -> List[BusinessName]:
        """Génère des noms en utilisant LM Studio"""
        prompt = self._create_prompt(request)
        response = self._call_lm_studio(prompt)
        
        if response:
            names = self._parse_response(response, request)
            # Si on n'a pas assez de noms, on peut faire un second appel
            if len(names) < request.nombre_noms // 2:
                # Prompt alternatif plus direct
                simple_prompt = f"Génère {request.nombre_noms} noms courts et créatifs pour une entreprise dans le secteur '{request.secteur}' avec un style '{request.style.value}'. Mots-clés: {', '.join(request.mots_cles)}. Format: liste numérotée simple."
                response2 = self._call_lm_studio(simple_prompt)
                if response2:
                    names.extend(self._parse_response(response2, request))
            
            return names[:request.nombre_noms]
        
        # Si LM Studio n'est pas disponible, retourne une liste vide
        return []