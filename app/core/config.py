"""
Configuration de l'application SEO Name Generator
"""
import os
from typing import Dict, Any

class Config:
    """Configuration centralisée de l'application"""
    
    # LM Studio Configuration
    LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_URL", "http://127.0.0.1:1234")
    LM_STUDIO_MODEL = os.getenv("LM_STUDIO_MODEL", "qwen3-4b-2507")
    
    # API Configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    
    # Generation Configuration
    DEFAULT_NAME_COUNT = 7
    MAX_NAME_COUNT = 15
    MIN_NAME_COUNT = 3
    
    # Styles disponibles
    AVAILABLE_STYLES = [
        "moderne", "tech", "sérieux", "fun", "créatif", 
        "professionnel", "innovant", "dynamique"
    ]
    
    # Suffixes pour la génération par concaténation
    MODERN_SUFFIXES = ["-io", "-ify", "-up", "-tech", "-lab", "-hub", "-co"]
    TECH_SUFFIXES = ["-tech", "-soft", "-sys", "-dev", "-code", "-app", "-net"]
    FUN_SUFFIXES = ["-up", "-go", "-pop", "-buzz", "-fun", "-joy", "-play"]
    CREATIVE_SUFFIXES = ["-art", "-create", "-studio", "-craft", "-design", "-make"]
    
    @classmethod
    def get_suffixes_for_style(cls, style: str) -> list:
        """Retourne les suffixes appropriés pour un style donné"""
        style_mapping = {
            "moderne": cls.MODERN_SUFFIXES,
            "tech": cls.TECH_SUFFIXES,
            "fun": cls.FUN_SUFFIXES,
            "créatif": cls.CREATIVE_SUFFIXES,
            "innovant": cls.MODERN_SUFFIXES + cls.TECH_SUFFIXES,
        }
        return style_mapping.get(style, cls.MODERN_SUFFIXES)