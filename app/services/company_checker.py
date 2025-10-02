"""
Service de vérification RCS (Registre du Commerce et des Sociétés)
"""
import asyncio
import httpx
import re
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
from urllib.parse import quote


class CompanyStatus(Enum):
    """Statut d'une entreprise"""
    AVAILABLE = "available"  # Nom libre
    REGISTERED = "registered"  # Entreprise existante avec nom identique
    SIMILAR = "similar"  # Entreprises similaires trouvées
    ERROR = "error"  # Erreur lors de la vérification


@dataclass
class CompanyMatch:
    """Représente une entreprise trouvée"""
    name: str
    siren: str
    siret: Optional[str]
    status: str  # A=Active, C=Cessée
    activity: str
    city: str
    creation_date: Optional[str] = None
    similarity_score: float = 0.0


@dataclass
class CompanyCheckResult:
    """Résultat de vérification d'entreprise"""
    query: str
    status: CompanyStatus
    matches: List[CompanyMatch]
    total_found: int
    details: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "query": self.query,
            "status": self.status.value,
            "available": self.status == CompanyStatus.AVAILABLE,
            "total_found": self.total_found,
            "matches": [
                {
                    "name": match.name,
                    "siren": match.siren,
                    "siret": match.siret,
                    "status": match.status,
                    "activity": match.activity,
                    "city": match.city,
                    "creation_date": match.creation_date,
                    "similarity_score": match.similarity_score
                }
                for match in self.matches
            ],
            "details": self.details
        }


class RCSChecker:
    """Service de vérification RCS utilisant l'API data.gouv.fr"""
    
    def __init__(self):
        self.base_url = "https://recherche-entreprises.api.gouv.fr"
        self.session = None
        
        # Codes activité courants pour référence
        self.activity_codes = {
            "62.01Z": "Programmation informatique",
            "62.02A": "Conseil en systèmes informatiques",
            "70.22Z": "Conseil pour les affaires",
            "46.51Z": "Commerce de gros d'ordinateurs",
            "47.41Z": "Commerce de détail d'ordinateurs",
            "63.11Z": "Traitement de données",
            "82.99Z": "Autres services de soutien aux entreprises"
        }
    
    async def _get_session(self) -> httpx.AsyncClient:
        """Obtient une session HTTP configurée"""
        if self.session is None:
            self.session = httpx.AsyncClient(
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept": "application/json",
                    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"
                },
                timeout=20.0
            )
        return self.session
    
    def _calculate_similarity(self, name1: str, name2: str) -> float:
        """Calcule la similarité entre deux noms d'entreprise"""
        name1 = self._normalize_company_name(name1)
        name2 = self._normalize_company_name(name2)
        
        if name1 == name2:
            return 1.0
        
        # Similarité basée sur les mots communs
        words1 = set(re.findall(r'\w+', name1.lower()))
        words2 = set(re.findall(r'\w+', name2.lower()))
        
        if not words1 or not words2:
            return 0.0
        
        common_words = words1.intersection(words2)
        total_words = words1.union(words2)
        
        similarity = len(common_words) / len(total_words)
        
        # Bonus pour les noms qui se contiennent
        if name1 in name2 or name2 in name1:
            similarity += 0.2
        
        # Bonus pour correspondance exacte sans forme juridique
        base1 = self._remove_legal_forms(name1)
        base2 = self._remove_legal_forms(name2)
        if base1 and base2 and base1 == base2:
            similarity += 0.3
        
        return min(similarity, 1.0)
    
    def _normalize_company_name(self, name: str) -> str:
        """Normalise le nom d'entreprise"""
        # Supprime les caractères spéciaux, normalise les espaces
        normalized = re.sub(r'[^\w\s-]', ' ', name)
        normalized = re.sub(r'\s+', ' ', normalized).strip().upper()
        return normalized
    
    def _remove_legal_forms(self, name: str) -> str:
        """Supprime les formes juridiques du nom"""
        legal_forms = [
            'SAS', 'SARL', 'SA', 'SNC', 'SCI', 'EURL', 'SASU',
            'SAS', 'SOCIETE', 'SOCIÉTÉ', 'ENTREPRISE', 'COMPANY',
            'CORP', 'INC', 'LLC', 'LTD'
        ]
        
        name_upper = name.upper()
        for form in legal_forms:
            # Supprime en début ou fin de nom
            pattern = rf'\b{form}\b'
            name_upper = re.sub(pattern, '', name_upper).strip()
        
        return name_upper
    
    def _format_activity(self, activity_code: str) -> str:
        """Formate le code d'activité"""
        return self.activity_codes.get(activity_code, activity_code)
    
    async def search_companies(self, business_name: str) -> CompanyCheckResult:
        """Recherche des entreprises par nom"""
        try:
            session = await self._get_session()
            
            # Recherche sur l'API data.gouv.fr
            response = await session.get(
                f"{self.base_url}/search",
                params={
                    "q": business_name,
                    "per_page": 20,  # Récupère plus de résultats pour analyser
                }
            )
            
            if response.status_code != 200:
                return CompanyCheckResult(
                    query=business_name,
                    status=CompanyStatus.ERROR,
                    matches=[],
                    total_found=0,
                    details=f"Erreur API: {response.status_code}"
                )
            
            data = response.json()
            total_results = data.get("total_results", 0)
            companies = data.get("results", [])
            
            # Analyse les résultats
            matches = []
            for company in companies:
                try:
                    company_name = company.get("nom_complet", "")
                    if not company_name:
                        continue
                    
                    similarity = self._calculate_similarity(business_name, company_name)
                    
                    # Ne garde que les entreprises avec une similarité significative
                    if similarity > 0.1:
                        siege = company.get("siege", {})
                        
                        match = CompanyMatch(
                            name=company_name,
                            siren=company.get("siren", "N/A"),
                            siret=siege.get("siret") if siege else None,
                            status=company.get("etat_administratif", "N/A"),
                            activity=self._format_activity(company.get("activite_principale", "N/A")),
                            city=siege.get("commune", "N/A") if siege else "N/A",
                            creation_date=company.get("date_creation"),
                            similarity_score=similarity
                        )
                        matches.append(match)
                        
                except Exception as e:
                    # Continue même si une entreprise pose problème
                    continue
            
            # Trie par similarité décroissante
            matches.sort(key=lambda x: x.similarity_score, reverse=True)
            
            # Détermine le statut
            if not matches:
                status = CompanyStatus.AVAILABLE
                details = "Aucune entreprise similaire trouvée"
            else:
                # Vérifie s'il y a une correspondance très proche
                exact_match = any(m.similarity_score > 0.9 for m in matches)
                high_similarity = any(m.similarity_score > 0.7 for m in matches)
                
                if exact_match:
                    status = CompanyStatus.REGISTERED
                    details = f"Entreprise très similaire trouvée (score > 90%)"
                elif high_similarity:
                    status = CompanyStatus.SIMILAR
                    details = f"Entreprises similaires trouvées (score > 70%)"
                else:
                    status = CompanyStatus.SIMILAR
                    details = f"Entreprises partiellement similaires trouvées"
            
            return CompanyCheckResult(
                query=business_name,
                status=status,
                matches=matches[:10],  # Limite à 10 résultats
                total_found=len(matches),
                details=details
            )
            
        except Exception as e:
            return CompanyCheckResult(
                query=business_name,
                status=CompanyStatus.ERROR,
                matches=[],
                total_found=0,
                details=f"Erreur lors de la vérification: {str(e)}"
            )
    
    async def close(self):
        """Ferme la session HTTP"""
        if self.session:
            await self.session.aclose()
            self.session = None


class CompanyService:
    """Service principal de vérification d'entreprises"""
    
    def __init__(self):
        self.rcs_checker = RCSChecker()
    
    async def check_business_name(self, business_name: str) -> CompanyCheckResult:
        """Vérifie un nom d'entreprise contre le RCS"""
        return await self.rcs_checker.search_companies(business_name)
    
    async def close(self):
        """Ferme les ressources"""
        await self.rcs_checker.close()