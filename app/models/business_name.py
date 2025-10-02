"""
Modèles de données pour le générateur de noms d'entreprise
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class StyleEnum(str, Enum):
    """Styles disponibles pour la génération"""
    MODERNE = "moderne"
    TECH = "tech"
    SERIEUX = "sérieux"
    FUN = "fun"
    CREATIF = "créatif"
    PROFESSIONNEL = "professionnel"
    INNOVANT = "innovant"
    DYNAMIQUE = "dynamique"

class GenerationRequest(BaseModel):
    """Requête de génération de noms d'entreprise"""
    secteur: str = Field(..., description="Secteur d'activité de l'entreprise")
    style: StyleEnum = Field(..., description="Style souhaité pour les noms")
    mots_cles: List[str] = Field(..., description="Mots-clés liés à l'entreprise")
    nombre_noms: int = Field(default=7, ge=3, le=15, description="Nombre de noms à générer")

class BusinessName(BaseModel):
    """Représentation d'un nom d'entreprise généré"""
    nom: str = Field(..., description="Le nom généré")
    score_pertinence: Optional[float] = Field(None, ge=0, le=1, description="Score de pertinence (0-1)")
    generateur_utilise: str = Field(..., description="Nom du générateur ayant créé ce nom")

class GenerationResponse(BaseModel):
    """Réponse contenant les noms générés"""
    noms: List[BusinessName] = Field(..., description="Liste des noms générés")
    parametres: GenerationRequest = Field(..., description="Paramètres utilisés pour la génération")
    temps_generation: float = Field(..., description="Temps de génération en secondes")