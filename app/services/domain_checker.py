from abc import ABC, abstractmethod
from typing import Dict, Optional
import httpx
import re
import time
import asyncio
from enum import Enum


class DomainStatus(Enum):
    AVAILABLE = "available"
    TAKEN = "taken"
    ERROR = "error"


class DomainCheckResult:
    def __init__(self, domain: str, status: DomainStatus, details: Optional[str] = None):
        self.domain = domain
        self.status = status
        self.details = details

    def to_dict(self) -> Dict:
        return {
            "domain": self.domain,
            "status": self.status.value,
            "available": self.status == DomainStatus.AVAILABLE,
            "details": self.details
        }


class BaseDomainChecker(ABC):
    """Classe de base pour les vérificateurs de domaines"""
    
    @abstractmethod
    async def check_domain(self, domain: str) -> DomainCheckResult:
        pass


class RDAPChecker(BaseDomainChecker):
    """Vérificateur utilisant RDAP (Registry Data Access Protocol)"""
    
    RDAP_SERVERS = {
        "com": "https://rdap.verisign.com/com/v1/domain/",
        "fr": "https://rdap.nic.fr/domain/"
    }
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def check_domain(self, domain: str) -> DomainCheckResult:
        try:
            # Extraire l'extension
            parts = domain.split('.')
            if len(parts) < 2:
                return DomainCheckResult(domain, DomainStatus.ERROR, "Format de domaine invalide")
            
            tld = parts[-1].lower()
            if tld not in self.RDAP_SERVERS:
                return DomainCheckResult(domain, DomainStatus.ERROR, f"Extension {tld} non supportée")
            
            url = self.RDAP_SERVERS[tld] + domain.lower()
            response = await self.client.get(url)
            
            if response.status_code == 200:
                # Le domaine existe dans RDAP, donc il est pris
                return DomainCheckResult(domain, DomainStatus.TAKEN, "Domaine enregistré")
            elif response.status_code == 404:
                # Le domaine n'existe pas dans RDAP, il pourrait être disponible
                return DomainCheckResult(domain, DomainStatus.AVAILABLE, "Domaine potentiellement disponible")
            else:
                return DomainCheckResult(domain, DomainStatus.ERROR, f"Erreur RDAP: {response.status_code}")
                
        except Exception as e:
            return DomainCheckResult(domain, DomainStatus.ERROR, f"Erreur de requête: {str(e)}")
    
    async def close(self):
        await self.client.aclose()


class OVHChecker(BaseDomainChecker):
    """Vérificateur par scraping OVH (fallback)"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=15.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        )
    
    async def check_domain(self, domain: str) -> DomainCheckResult:
        try:
            # URL de recherche OVH
            url = f"https://www.ovh.com/fr/domaines/verifier-nom-domaine/?domain={domain}"
            
            response = await self.client.get(url)
            
            if response.status_code != 200:
                return DomainCheckResult(domain, DomainStatus.ERROR, f"Erreur OVH: {response.status_code}")
            
            content = response.text.lower()
            
            # Patterns pour détecter la disponibilité
            if "disponible" in content or "available" in content:
                return DomainCheckResult(domain, DomainStatus.AVAILABLE, "Disponible selon OVH")
            elif "indisponible" in content or "unavailable" in content or "pris" in content:
                return DomainCheckResult(domain, DomainStatus.TAKEN, "Pris selon OVH")
            else:
                return DomainCheckResult(domain, DomainStatus.ERROR, "Impossible de déterminer le statut")
                
        except Exception as e:
            return DomainCheckResult(domain, DomainStatus.ERROR, f"Erreur scraping OVH: {str(e)}")
    
    async def close(self):
        await self.client.aclose()


class DomainChecker:
    """Service principal de vérification de domaines"""
    
    def __init__(self):
        self.rdap_checker = RDAPChecker()
        self.ovh_checker = OVHChecker()
    
    def _clean_domain_name(self, name: str) -> str:
        """Nettoie le nom pour en faire un nom de domaine valide"""
        # Supprime les espaces, caractères spéciaux, met en minuscules
        cleaned = re.sub(r'[^a-zA-Z0-9-]', '', name.lower())
        # Supprime les tirets en début/fin
        cleaned = cleaned.strip('-')
        # Limite la longueur
        if len(cleaned) > 63:
            cleaned = cleaned[:63]
        return cleaned
    
    async def check_single_domain(self, domain: str) -> DomainCheckResult:
        """Vérifie un seul domaine avec RDAP puis OVH en fallback"""
        
        # Essai avec RDAP d'abord
        result = await self.rdap_checker.check_domain(domain)
        
        # Si RDAP échoue, essayer OVH
        if result.status == DomainStatus.ERROR:
            await asyncio.sleep(1)  # Délai pour éviter le rate limiting
            result = await self.ovh_checker.check_domain(domain)
        
        return result
    
    async def check_business_name(self, business_name: str) -> Dict[str, DomainCheckResult]:
        """Vérifie la disponibilité d'un nom d'entreprise pour .com et .fr"""
        
        clean_name = self._clean_domain_name(business_name)
        
        if not clean_name:
            error_result = DomainCheckResult("", DomainStatus.ERROR, "Nom invalide")
            return {
                "com": error_result,
                "fr": error_result
            }
        
        results = {}
        
        # Vérifier .com et .fr
        for tld in ["com", "fr"]:
            domain = f"{clean_name}.{tld}"
            results[tld] = await self.check_single_domain(domain)
            
            # Petit délai entre les requêtes
            await asyncio.sleep(0.5)
        
        return results
    
    async def close(self):
        """Ferme les clients HTTP"""
        await self.rdap_checker.close()
        await self.ovh_checker.close()