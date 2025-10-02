"""
SEO & Branding Quality Analysis Service for Business Names
Iteration 5 - Advanced scoring system with real SEO criteria (2025 standards)

This module provides comprehensive quality analysis for business names including:
- SEO optimization scoring (voice search, mobile, international compatibility)
- Branding strength assessment (memorability, pronunciation, market potential)
- Originality analysis (Levenshtein distance vs. 250+ reference companies)
- Sector-specific keyword optimization
"""

import re
import nltk
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from fuzzywuzzy import fuzz
from Levenshtein import distance as levenshtein_distance
from unidecode import unidecode
import logging

from ..data.reference_database import (
    get_reference_database, get_sector_keywords, get_words_to_avoid,
    get_seo_positive_terms, WORDS_TO_AVOID, SEO_POSITIVE_TERMS
)

logger = logging.getLogger(__name__)

@dataclass
class QualityScore:
    """
    Comprehensive quality scoring results for a business name
    
    Attributes:
        length_score (float): Score 0-100 for optimal length (8-12 characters ideal)
        simplicity_score (float): Score 0-100 for spelling/pronunciation simplicity
        originality_score (float): Score 0-100 for uniqueness vs reference database
        seo_score (float): Score 0-100 for SEO potential (2025 standards)
        branding_score (float): Score 0-100 for brand strength and memorability
        overall_score (float): Weighted average of all scores
        details (Dict): Detailed breakdown of analysis criteria and findings
    """
    length_score: float  # 0-100: longueur idéale
    simplicity_score: float  # 0-100: simplicité orthographique
    originality_score: float  # 0-100: originalité vs base
    seo_score: float  # 0-100: potentiel SEO
    branding_score: float  # 0-100: potentiel branding
    overall_score: float  # 0-100: score global
    
    details: Dict[str, any]  # Détails des calculs

class QualityAnalyzer:
    """
    Advanced quality analyzer for business names using real-world SEO and branding criteria
    
    Features:
    - 10 realistic SEO criteria based on 2025 digital marketing standards
    - Voice search optimization analysis
    - Mobile-first approach scoring
    - International compatibility assessment
    - Brand conflict detection against major companies
    - Originality scoring using Levenshtein distance algorithms
    """
    
    def __init__(self):
        # Load enhanced reference database with 250+ companies
        self.reference_names = get_reference_database()
        
        # Complex characters that hurt international SEO
        self.complex_chars = set('àáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ')
        
        # Words to avoid for better SEO performance
        self.words_to_avoid = get_words_to_avoid()
        
    def analyze_quality(self, name: str, business_sector: Optional[str] = None) -> QualityScore:
        """
        Perform comprehensive quality analysis of a business name
        
        Args:
            name (str): Business name to analyze
            business_sector (str, optional): Business sector for sector-specific analysis
                                           (tech, finance, health, energy, retail, etc.)
        
        Returns:
            QualityScore: Complete analysis results with scores and detailed breakdown
            
        Analysis includes:
        - Length optimization (8-12 characters ideal)
        - Spelling/pronunciation simplicity
        - Originality vs 250+ reference companies
        - SEO potential using 10 real criteria
        - Branding strength and memorability
        """
        name_clean = name.strip().lower()
        
        # Calculate individual scoring components
        length_score = self._calculate_length_score(name_clean)
        simplicity_score = self._calculate_simplicity_score(name_clean)
        originality_score = self._calculate_originality_score(name_clean)
        seo_score = self._calculate_seo_score(name_clean, business_sector)
        branding_score = self._calculate_branding_score(name_clean)
        
        # Weighted overall score (optimized for business success)
        # SEO and originality are most important for modern businesses
        overall_score = (
            length_score * 0.15 +      # Length matters but not critical
            simplicity_score * 0.20 +  # Simplicity is important for memorability
            originality_score * 0.25 + # Originality is crucial for market differentiation
            seo_score * 0.25 +         # SEO is critical for digital presence
            branding_score * 0.15      # Branding strength for long-term success
        )
        
        details = {
            'length_analysis': self._analyze_length(name_clean),
            'simplicity_analysis': self._analyze_simplicity(name_clean),
            'originality_analysis': self._analyze_originality(name_clean),
            'seo_analysis': self._analyze_seo(name_clean, business_sector),
            'branding_analysis': self._analyze_branding(name_clean)
        }
        
        return QualityScore(
            length_score=round(length_score, 1),
            simplicity_score=round(simplicity_score, 1),
            originality_score=round(originality_score, 1),
            seo_score=round(seo_score, 1),
            branding_score=round(branding_score, 1),
            overall_score=round(overall_score, 1),
            details=details
        )
    
    def _calculate_length_score(self, name: str) -> float:
        """Score basé sur la longueur idéale (8-12 caractères)"""
        length = len(name.replace(' ', '').replace('-', ''))
        
        if 8 <= length <= 12:
            return 100.0
        elif 6 <= length <= 14:
            return 80.0
        elif 4 <= length <= 16:
            return 60.0
        elif length < 4:
            return max(0, 40 - (4 - length) * 10)
        else:  # length > 16
            return max(0, 60 - (length - 16) * 5)
    
    def _calculate_simplicity_score(self, name: str) -> float:
        """Score basé sur la simplicité orthographique"""
        score = 100.0
        
        # Pénalités pour caractères complexes
        for char in name:
            if char in self.complex_chars:
                score -= 10
        
        # Pénalités pour combinaisons difficiles
        difficult_patterns = ['sch', 'tch', 'ght', 'ough', 'eau', 'eux', 'tion']
        for pattern in difficult_patterns:
            if pattern in name:
                score -= 15
        
        # Bonus pour simplicité
        if name.isalpha() and name.isascii():
            score += 10
        
        return max(0, min(100, score))
    
    def _calculate_originality_score(self, name: str) -> float:
        """Score basé sur la distance de Levenshtein vs base de référence"""
        if not name:
            return 0.0
        
        min_distance = float('inf')
        
        # Calcul distance minimale vs base de référence
        for ref_name in self.reference_names:
            distance = levenshtein_distance(name, ref_name)
            similarity_ratio = fuzz.ratio(name, ref_name)
            
            # Distance normalisée (0-1)
            max_len = max(len(name), len(ref_name))
            normalized_distance = distance / max_len if max_len > 0 else 0
            
            # Combinaison distance + similarité
            combined_score = (normalized_distance + (100 - similarity_ratio) / 100) / 2
            min_distance = min(min_distance, combined_score)
        
        # Conversion en score (plus la distance est grande, plus le score est élevé)
        originality_score = min_distance * 100
        
        return max(0, min(100, originality_score))
    
    def _calculate_seo_score(self, name: str, business_sector: Optional[str] = None) -> float:
        """Score SEO basé sur VRAIS critères de référencement et marketing digital"""
        score = 30.0  # Score de base réduit pour plus de discrimination
        
        name_words = re.findall(r'\w+', name.lower())
        name_lower = name.lower()
        name_clean = name.replace('-', '').replace('_', '').lower()
        
        # 1. CRITÈRE RECHERCHE VOCALE (très important en 2025)
        # Facilité de prononciation = meilleur SEO vocal
        if self._is_pronounceable(name_lower):
            score += 12
        
        # 2. CRITÈRE DOMAINE EXACT MATCH 
        # Nom = domaine possible (sans .com) = boost SEO
        if len(name_clean) <= 12 and name_clean.isalpha():
            score += 10
        
        # 3. CRITÈRE MOTS-CLÉS SECTORIELS (plus stricte)
        sector_keywords = get_sector_keywords(business_sector)
        keywords_found = 0
        for keyword in sector_keywords:
            # Match exact seulement (pas substring)
            if keyword in name_words:
                keywords_found += 1
                score += 8  # Réduit de 15 à 8
        
        # Bonus si plusieurs mots-clés (mais dégressif)
        if keywords_found >= 2:
            score += 5
        
        # 4. CRITÈRE LONGUEUR SEO OPTIMALE
        # Google favorise les noms courts et mémorables
        if 4 <= len(name_clean) <= 8:
            score += 15  # Longueur SEO parfaite
        elif 9 <= len(name_clean) <= 12:
            score += 8   # Acceptable
        elif len(name_clean) > 15:
            score -= 10  # Trop long = mauvais SEO
        
        # 5. CRITÈRE TENDANCES 2025
        # Mots tendance en tech/business 2025
        trending_terms = ['ai', 'quantum', 'neural', 'smart', 'eco', 'bio', 'cyber']
        for trend in trending_terms:
            if trend in name_lower:
                score += 6
        
        # 6. PÉNALITÉS SEO RÉELLES
        for avoid_word in self.words_to_avoid:
            if avoid_word in name_words:
                # Pénalités plus sévères et réalistes
                if avoid_word in WORDS_TO_AVOID.get('negative', []):
                    score -= 20  # Mots négatifs = très mauvais SEO
                elif avoid_word in WORDS_TO_AVOID.get('overused', []):
                    score -= 15  # Mots surexploités = dilution SEO
                elif avoid_word in WORDS_TO_AVOID.get('generic', []):
                    score -= 12  # Mots génériques = pas de différenciation
                else:
                    score -= 8
        
        # 7. CRITÈRE MÉMORABILITÉ DIGITALE
        # Important pour le bouche-à-oreille digital
        if self._has_strong_brand_pattern(name_lower):
            score += 10
        
        # 8. CRITÈRE RECHERCHE MOBILE
        # Facile à taper sur mobile = meilleur SEO mobile
        if self._is_mobile_friendly(name_lower):
            score += 8
        
        # 9. CRITÈRE INTERNATIONALISATION
        # Prononçable dans plusieurs langues = meilleur SEO global
        if self._is_international_friendly(name_lower):
            score += 7
        
        # 10. PÉNALITÉ CONFLIT MARQUES EXISTANTES
        # Si trop similaire à une marque connue = problème SEO
        similarity_penalty = self._calculate_brand_similarity_penalty(name_lower)
        score -= similarity_penalty
        
        return max(0, min(100, score))
    
    def _is_pronounceable(self, name: str) -> bool:
        """
        Check if business name is easily pronounceable for voice search optimization
        
        Voice search is increasingly important for SEO (2025 standards)
        Names that are hard to pronounce perform poorly in voice queries
        
        Args:
            name (str): Business name to analyze
            
        Returns:
            bool: True if name is voice-search friendly
        """
        # Évite les successions de consonnes difficiles
        difficult_patterns = ['sch', 'tch', 'ght', 'xtr', 'str', 'spr']
        for pattern in difficult_patterns:
            if pattern in name:
                return False
        
        # Ratio voyelles/consonnes équilibré
        vowels = sum(1 for c in name if c in 'aeiouaeiouy')
        consonants = len([c for c in name if c.isalpha() and c not in 'aeiouaeiouy'])
        
        if consonants == 0:
            return False
        
        ratio = vowels / (vowels + consonants)
        return 0.25 <= ratio <= 0.7  # Équilibre prononciation
    
    def _has_strong_brand_pattern(self, name: str) -> bool:
        """
        Analyze if name follows successful brand patterns
        
        Based on analysis of successful tech and business brands:
        - Short, impactful names (≤6 chars) score higher
        - Modern endings (-ly, -fy) indicate innovation
        - Letter 'X' suggests tech/innovation
        - Multiple 'A's increase memorability
        
        Args:
            name (str): Business name to analyze
            
        Returns:
            bool: True if name follows strong brand patterns
        """
        # Patterns de marques réussies
        strong_patterns = [
            len(name) <= 6,  # Court et impactant
            name.endswith('ly') or name.endswith('fy'),  # Terminaisons modernes
            'x' in name,  # Lettre X = modernité
            name.count('a') >= 2,  # Lettre A = mémorabilité
        ]
        return sum(strong_patterns) >= 2
    
    def _is_mobile_friendly(self, name: str) -> bool:
        """
        Check mobile-first compatibility for SEO optimization
        
        With mobile-first indexing, ease of typing on mobile devices
        directly impacts SEO performance and user experience
        
        Args:
            name (str): Business name to analyze
            
        Returns:
            bool: True if name is mobile-typing friendly
        """
        # Évite les caractères difficiles sur mobile
        mobile_difficult = ['-', '_', 'q', 'z', 'x']
        difficult_count = sum(1 for char in mobile_difficult if char in name)
        
        # Évite les répétitions (erreurs de frappe mobile)
        has_repeats = any(name.count(char) > 2 for char in set(name))
        
        return difficult_count <= 1 and not has_repeats
    
    def _is_international_friendly(self, name: str) -> bool:
        """
        Assess international market compatibility for global SEO
        
        Names that work across multiple languages and cultures
        have better SEO potential in global markets
        
        Args:
            name (str): Business name to analyze
            
        Returns:
            bool: True if name is internationally compatible
        """
        # Évite les sons difficiles pour non-francophones
        french_specific = ['eau', 'eux', 'tion', 'ç', 'è', 'à']
        for pattern in french_specific:
            if pattern in name:
                return False
        
        # Favorise les consonnes universelles
        universal_sounds = ['m', 'n', 'l', 'r', 't', 'd', 'k', 'g']
        universal_count = sum(1 for char in universal_sounds if char in name)
        
        return universal_count >= len(name) * 0.4
    
    def _calculate_brand_similarity_penalty(self, name: str) -> float:
        """
        Calculate SEO penalty for similarity to major existing brands
        
        Names too similar to major brands face SEO challenges due to:
        - Search result confusion
        - Legal/trademark issues
        - Reduced brand authority
        
        Args:
            name (str): Business name to analyze
            
        Returns:
            float: Penalty score (0-25 points) for brand similarity
        """
        # Marques tech très connues qui créent confusion SEO
        major_brands = ['google', 'apple', 'amazon', 'meta', 'tesla', 'netflix', 'uber']
        
        max_similarity = 0
        for brand in major_brands:
            similarity = fuzz.ratio(name, brand)
            max_similarity = max(max_similarity, similarity)
        
        if max_similarity > 70:
            return 25  # Très similaire = grosse pénalité
        elif max_similarity > 50:
            return 15  # Similaire = pénalité moyenne
        elif max_similarity > 30:
            return 5   # Légèrement similaire = petite pénalité
        
        return 0
    
    def _calculate_branding_score(self, name: str) -> float:
        """Score branding basé sur mémorabilité et force de marque"""
        score = 50.0
        
        # Mémorabilité
        if 4 <= len(name) <= 10:
            score += 20
        
        # Unicité phonétique
        vowels = sum(1 for c in name if c in 'aeiou')
        consonants = sum(1 for c in name if c.isalpha() and c not in 'aeiou')
        
        if vowels > 0 and consonants > 0:
            ratio = vowels / (vowels + consonants)
            if 0.3 <= ratio <= 0.6:  # Équilibre voyelles/consonnes
                score += 15
        
        # Éviter répétitions
        if len(set(name)) / len(name) > 0.7:  # Peu de répétitions
            score += 10
        
        # Terminaisons fortes
        strong_endings = ['tech', 'pro', 'lab', 'hub', 'box', 'co', 'ly']
        if any(name.endswith(ending) for ending in strong_endings):
            score += 15
        
        # Éviter terminaisons faibles
        weak_endings = ['ing', 'tion', 'ment', 'ness']
        if any(name.endswith(ending) for ending in weak_endings):
            score -= 10
        
        return max(0, min(100, score))
    
    def _analyze_length(self, name: str) -> Dict:
        """Analyse détaillée de la longueur"""
        clean_length = len(name.replace(' ', '').replace('-', ''))
        return {
            'total_chars': len(name),
            'clean_chars': clean_length,
            'ideal_range': '8-12 caractères',
            'in_ideal_range': 8 <= clean_length <= 12,
            'recommendation': self._get_length_recommendation(clean_length)
        }
    
    def _analyze_simplicity(self, name: str) -> Dict:
        """Analyse détaillée de la simplicité"""
        complex_chars_found = [c for c in name if c in self.complex_chars]
        return {
            'complex_chars': complex_chars_found,
            'is_ascii': name.isascii(),
            'is_alphabetic': name.replace('-', '').replace(' ', '').isalpha(),
            'pronunciation_difficulty': len(complex_chars_found) > 0
        }
    
    def _analyze_originality(self, name: str) -> Dict:
        """Analyse détaillée de l'originalité"""
        # Trouve les 3 noms les plus similaires
        similarities = []
        for ref_name in self.reference_names:
            similarity = fuzz.ratio(name, ref_name)
            if similarity > 20:  # Seuil minimal
                similarities.append((ref_name, similarity))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        top_similarities = similarities[:3]
        
        return {
            'similar_names': top_similarities,
            'max_similarity': max([sim[1] for sim in top_similarities]) if top_similarities else 0,
            'is_highly_original': len([sim for sim in top_similarities if sim[1] > 70]) == 0
        }
    
    def _analyze_seo(self, name: str, business_sector: Optional[str]) -> Dict:
        """Analyse détaillée SEO"""
        found_keywords = []
        found_positive_terms = []
        found_avoid_words = []
        
        name_words = re.findall(r'\w+', name.lower())
        name_lower = name.lower()
        
        # Recherche mots-clés sectoriels
        sector_keywords = get_sector_keywords(business_sector)
        for keyword in sector_keywords:
            if keyword in name_lower or any(keyword in word for word in name_words):
                found_keywords.append(keyword)
        
        # Recherche termes SEO positifs
        positive_terms = get_seo_positive_terms(business_sector)
        for term in positive_terms:
            if term in name_lower or any(term in word for word in name_words):
                found_positive_terms.append(term)
        
        # Recherche mots à éviter
        for avoid_word in self.words_to_avoid:
            if avoid_word in name_words or avoid_word in name_lower:
                found_avoid_words.append(avoid_word)
        
        return {
            'sector_keywords': found_keywords,
            'positive_terms': found_positive_terms,
            'avoid_words': found_avoid_words,
            'business_sector': business_sector,
            'seo_friendly': len(found_keywords) > 0 or len(found_positive_terms) > 0,
            'has_issues': len(found_avoid_words) > 0
        }
    
    def _analyze_branding(self, name: str) -> Dict:
        """Analyse détaillée branding"""
        vowels = sum(1 for c in name if c in 'aeiou')
        consonants = sum(1 for c in name if c.isalpha() and c not in 'aeiou')
        
        return {
            'vowel_consonant_balance': f"{vowels}V/{consonants}C",
            'character_diversity': len(set(name)) / len(name) if len(name) > 0 else 0,
            'memorability_factors': self._get_memorability_factors(name),
            'brand_strength': self._assess_brand_strength(name)
        }
    
    def _get_length_recommendation(self, length: int) -> str:
        """Recommandation basée sur la longueur"""
        if length < 4:
            return "Trop court - risque de confusion"
        elif length < 8:
            return "Court mais acceptable"
        elif length <= 12:
            return "Longueur idéale"
        elif length <= 16:
            return "Un peu long mais gérable"
        else:
            return "Trop long - difficile à mémoriser"
    
    def _get_memorability_factors(self, name: str) -> List[str]:
        """Facteurs de mémorabilité"""
        factors = []
        
        if len(name) <= 8:
            factors.append("Nom court")
        
        if name.replace('-', '').isalpha():
            factors.append("Facile à épeler")
        
        vowels = sum(1 for c in name if c in 'aeiou')
        if vowels >= 2:
            factors.append("Sonorité agréable")
        
        if not any(name.endswith(ending) for ending in ['ing', 'tion', 'ment']):
            factors.append("Terminaison forte")
        
        return factors
    
    def _assess_brand_strength(self, name: str) -> str:
        """Évaluation de la force de marque"""
        score = 0
        
        if 4 <= len(name) <= 10:
            score += 2
        
        if name.replace('-', '').isalpha():
            score += 1
        
        vowels = sum(1 for c in name if c in 'aeiou')
        consonants = len(name) - vowels
        if vowels > 0 and consonants > 0:
            score += 1
        
        if score >= 4:
            return "Très forte"
        elif score >= 3:
            return "Forte"
        elif score >= 2:
            return "Moyenne"
        else:
            return "Faible"

# Instance globale
quality_analyzer = QualityAnalyzer()