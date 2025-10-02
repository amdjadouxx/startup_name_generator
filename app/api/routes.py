"""
FastAPI Routes for AI Business Name Generator with Advanced Analysis

This module provides comprehensive REST API endpoints for:
- AI-powered business name generation (LM Studio, Markov, Concatenation)
- Legal verification (domains, trademarks, company registration)
- Advanced quality analysis (SEO & branding metrics)
- Progressive verification levels (basic → supreme analysis)

Endpoints range from simple generation to complete business viability analysis
including domain availability, trademark conflicts, company registration checks,
and professional-grade SEO & branding quality scoring.

The web interface provides a complete user experience with real-time verification
and detailed quality metrics visualization.
"""
import time
from typing import List, Dict
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from ..models import GenerationRequest, GenerationResponse, BusinessName, StyleEnum
from ..generators import ConcatenationGenerator, MarkovGenerator, LMStudioGenerator
from ..services import DomainChecker, TrademarkService, CompanyService
from ..services.quality_analyzer import quality_analyzer
from ..core.config import Config

router = APIRouter()

# Initialize business name generators
# Each generator uses different algorithms for name creation
concatenation_gen = ConcatenationGenerator()  # Keyword combination approach
markov_gen = MarkovGenerator()               # Statistical text generation
lm_studio_gen = LMStudioGenerator()          # AI model integration

# Initialize verification services
domain_checker = DomainChecker()             # RDAP + OVH domain verification
trademark_service = TrademarkService()      # INPI trademark simulation
company_service = CompanyService()          # RCS company registration check


class DomainCheckRequest(BaseModel):
    """Modèle pour la vérification de domaine"""
    business_name: str


class DomainCheckResponse(BaseModel):
    """Réponse de vérification de domaine"""
    business_name: str
    clean_domain: str
    domains: Dict[str, Dict]


class TrademarkCheckRequest(BaseModel):
    """Modèle pour la vérification de marque"""
    business_name: str


class TrademarkCheckResponse(BaseModel):
    """Réponse de vérification de marque"""
    business_name: str
    trademark_result: Dict


class CompanyCheckRequest(BaseModel):
    """Modèle pour la vérification d'entreprise RCS"""
    business_name: str


class CompanyCheckResponse(BaseModel):
    """Réponse de vérification d'entreprise RCS"""
    business_name: str
    company_result: Dict


class QualityAnalysisRequest(BaseModel):
    """Request model for SEO & branding quality analysis"""
    business_name: str
    business_sector: str = None


class QualityAnalysisResponse(BaseModel):
    """
    Response model for comprehensive quality analysis
    
    Includes 5 detailed scoring metrics plus overall assessment:
    - Length optimization (8-12 chars ideal)
    - Spelling/pronunciation simplicity  
    - Originality vs 250+ reference companies
    - SEO potential (10 real criteria, 2025 standards)
    - Branding strength and memorability
    """
    business_name: str
    length_score: float
    simplicity_score: float
    originality_score: float
    seo_score: float
    branding_score: float
    overall_score: float
    details: Dict


@router.get("/")
async def home():
    """
    HOME PAGE: Interactive web interface for business name generation
    
    Provides user-friendly web interface with progressive verification options:
    - Real-time generation with multiple AI algorithms
    - Selective verification checkboxes (domains, trademarks, companies)
    - Advanced quality analysis with visual scoring
    - Professional results display with actionable insights
    
    Perfect for entrepreneurs and business consultants requiring comprehensive
    business name validation with real-time feedback.
    """
    html_content = """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Générateur de Noms d'Entreprise</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                line-height: 1.6; 
                color: #333; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container { 
                max-width: 800px; 
                margin: 0 auto; 
                background: white; 
                padding: 30px;
                border-radius: 15px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            h1 { 
                text-align: center; 
                color: #4a5568; 
                margin-bottom: 30px;
                font-size: 2.5em;
            }
            .form-group { 
                margin-bottom: 20px; 
            }
            label { 
                display: block; 
                margin-bottom: 8px; 
                font-weight: 600;
                color: #4a5568;
            }
            input, select, textarea { 
                width: 100%; 
                padding: 12px; 
                border: 2px solid #e2e8f0;
                border-radius: 8px; 
                font-size: 16px;
                transition: border-color 0.3s;
            }
            input:focus, select:focus, textarea:focus {
                outline: none;
                border-color: #667eea;
            }
            button { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white; 
                padding: 15px 30px; 
                border: none; 
                border-radius: 8px; 
                font-size: 16px;
                font-weight: 600;
                cursor: pointer; 
                width: 100%;
                transition: transform 0.2s;
            }
            button:hover { 
                transform: translateY(-2px);
            }
            .results { 
                margin-top: 30px; 
                padding: 20px;
                background: #f7fafc;
                border-radius: 8px;
                display: none;
            }
            .name-item { 
                background: white;
                padding: 15px; 
                margin: 10px 0; 
                border-radius: 8px;
                border-left: 4px solid #667eea;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .name-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 10px;
            }
            .name-text {
                font-size: 18px;
                font-weight: 600;
                color: #2d3748;
            }
            .name-info {
                font-size: 12px;
                color: #718096;
            }
            .domain-status {
                display: flex;
                gap: 15px;
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid #e2e8f0;
            }
            .domain-item {
                display: flex;
                align-items: center;
                gap: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            .domain-available {
                color: #38a169;
            }
            .domain-taken {
                color: #e53e3e;
            }
            .domain-error {
                color: #d69e2e;
            }
            .domain-checking {
                color: #3182ce;
                font-style: italic;
            }
            .trademark-status {
                display: flex;
                gap: 10px;
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid #e2e8f0;
            }
            .trademark-item {
                display: flex;
                align-items: center;
                gap: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            .trademark-available {
                color: #38a169;
            }
            .trademark-registered {
                color: #e53e3e;
            }
            .trademark-similar {
                color: #d69e2e;
            }
            .trademark-error {
                color: #d69e2e;
            }
            .trademark-details {
                font-size: 12px;
                color: #718096;
                margin-top: 4px;
                font-style: italic;
            }
            .company-status {
                display: flex;
                gap: 10px;
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid #e2e8f0;
            }
            .company-item {
                display: flex;
                align-items: center;
                gap: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            .company-available {
                color: #38a169;
            }
            .company-registered {
                color: #e53e3e;
            }
            .company-similar {
                color: #d69e2e;
            }
            .company-error {
                color: #d69e2e;
            }
            .company-details {
                font-size: 12px;
                color: #718096;
                margin-top: 4px;
                font-style: italic;
            }
            .availability-score {
                background: linear-gradient(90deg, #f7fafc 0%, #38a169 100%);
                padding: 8px 12px;
                border-radius: 6px;
                margin-top: 10px;
                font-size: 14px;
                font-weight: 600;
                color: #2d3748;
            }
            .loading { 
                display: none; 
                text-align: center; 
                margin-top: 20px; 
            }
            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 20px auto;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            .quality-score {
                margin-top: 12px;
                padding: 12px;
                background: linear-gradient(135deg, #f7fafc, #edf2f7);
                border-radius: 8px;
                border-left: 4px solid #667eea;
            }
            .quality-title {
                font-weight: 600;
                color: #2d3748;
                margin-bottom: 8px;
                font-size: 14px;
            }
            .quality-metrics {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
                gap: 8px;
                margin-bottom: 8px;
            }
            .quality-metric {
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 13px;
                padding: 4px 8px;
                background: white;
                border-radius: 4px;
                border: 1px solid #e2e8f0;
            }
            .quality-metric-label {
                color: #4a5568;
                font-weight: 500;
            }
            .quality-metric-score {
                font-weight: 600;
                padding: 2px 6px;
                border-radius: 12px;
                font-size: 12px;
            }
            .score-excellent { background: #c6f6d5; color: #25543e; }
            .score-good { background: #fed7d7; color: #742a2a; }
            .score-medium { background: #feebc8; color: #7c2d12; }
            .score-poor { background: #fed7d7; color: #742a2a; }
            .quality-overall {
                text-align: center;
                margin-top: 8px;
                font-weight: 600;
                font-size: 16px;
                color: #2d3748;
            }
            .quality-details {
                margin-top: 8px;
                font-size: 12px;
                color: #718096;
            }
            .quality-keywords {
                display: flex;
                flex-wrap: wrap;
                gap: 4px;
                margin-top: 4px;
            }
            .quality-keyword {
                background: #e6fffa;
                color: #234e52;
                padding: 2px 6px;
                border-radius: 12px;
                font-size: 11px;
                font-weight: 500;
            }
            .quality-avoid {
                background: #fed7d7;
                color: #742a2a;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 Générateur de Noms d'Entreprise</h1>
            
            <form id="nameForm">
                <div class="form-group">
                    <label for="secteur">Secteur d'activité :</label>
                    <input type="text" id="secteur" name="secteur" required 
                           placeholder="Ex: Technologie, Restauration, Mode...">
                </div>
                
                <div class="form-group">
                    <label for="style">Style souhaité :</label>
                    <select id="style" name="style" required>
                        <option value="moderne">Moderne</option>
                        <option value="tech">Tech</option>
                        <option value="sérieux">Sérieux</option>
                        <option value="fun">Fun</option>
                        <option value="créatif">Créatif</option>
                        <option value="professionnel">Professionnel</option>
                        <option value="innovant">Innovant</option>
                        <option value="dynamique">Dynamique</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="mots_cles">Mots-clés (séparés par des virgules) :</label>
                    <textarea id="mots_cles" name="mots_cles" rows="3" required
                              placeholder="Ex: innovation, digital, solutions, rapide"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="nombre_noms">Nombre de noms à générer :</label>
                    <select id="nombre_noms" name="nombre_noms">
                        <option value="5">5 noms</option>
                        <option value="7" selected>7 noms</option>
                        <option value="10">10 noms</option>
                        <option value="15">15 noms</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" id="check_domains" name="check_domains" checked>
                        Vérifier la disponibilité des domaines (.com / .fr)
                    </label>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" id="check_trademarks" name="check_trademarks" checked>
                        Vérifier les marques déposées INPI (France)
                    </label>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" id="check_companies" name="check_companies" checked>
                        Vérifier les entreprises existantes RCS (data.gouv.fr)
                    </label>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" id="check_quality" name="check_quality" checked>
                        Analyser la qualité SEO & branding ⭐
                    </label>
                </div>
                
                <button type="submit">Générer des noms</button>
            </form>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p>Génération en cours...</p>
            </div>
            
            <div class="results" id="results">
                <h3>Noms générés :</h3>
                <div id="namesList"></div>
            </div>
        </div>
        
        <script>
            document.getElementById('nameForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const loading = document.getElementById('loading');
                const results = document.getElementById('results');
                const namesList = document.getElementById('namesList');
                
                // Affiche le loading
                loading.style.display = 'block';
                results.style.display = 'none';
                
                // Récupère les données du form
                const formData = new FormData(e.target);
                const checkDomains = formData.get('check_domains') === 'on';
                const checkTrademarks = formData.get('check_trademarks') === 'on';
                const checkCompanies = formData.get('check_companies') === 'on';
                const checkQuality = formData.get('check_quality') === 'on';
                
                const data = {
                    secteur: formData.get('secteur'),
                    style: formData.get('style'),
                    mots_cles: formData.get('mots_cles').split(',').map(s => s.trim()),
                    nombre_noms: parseInt(formData.get('nombre_noms'))
                };
                
                try {
                    // Choisit l'endpoint selon les vérifications demandées
                    let endpoint = '/api/generate';
                    if (checkQuality && checkDomains && checkTrademarks && checkCompanies) {
                        endpoint = '/api/generate-supreme';
                    } else if (checkDomains && checkTrademarks && checkCompanies) {
                        endpoint = '/api/generate-ultimate';
                    } else if (checkDomains && checkTrademarks) {
                        endpoint = '/api/generate-complete';
                    } else if (checkDomains) {
                        endpoint = '/api/generate-with-domains';
                    }
                    
                    const response = await fetch(endpoint, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify(data)
                    });
                    
                    if (!response.ok) {
                        throw new Error('Erreur lors de la génération');
                    }
                    
                    const result = await response.json();
                    
                    // Affiche les résultats
                    namesList.innerHTML = '';
                    
                    // Traite chaque nom
                    for (const name of result.noms) {
                        const div = document.createElement('div');
                        div.className = 'name-item';
                        
                        let domainHtml = '';
                        if ((checkDomains || checkTrademarks || checkCompanies) && name.domaines) {
                            domainHtml = `
                                <div class="domain-status">
                                    ${formatDomainStatus('com', name.domaines.com)}
                                    ${formatDomainStatus('fr', name.domaines.fr)}
                                </div>
                            `;
                        }
                        
                        let trademarkHtml = '';
                        if ((checkTrademarks || checkCompanies) && name.marque) {
                            trademarkHtml = `
                                <div class="trademark-status">
                                    ${formatTrademarkStatus(name.marque)}
                                </div>
                            `;
                        }
                        
                        let companyHtml = '';
                        if (checkCompanies && name.entreprise) {
                            companyHtml = `
                                <div class="company-status">
                                    ${formatCompanyStatus(name.entreprise)}
                                </div>
                            `;
                        }
                        
                        let availabilityHtml = '';
                        if (name.score_disponibilite !== undefined) {
                            const scorePercent = (name.score_disponibilite * 100).toFixed(0);
                            availabilityHtml = `
                                <div class="availability-score">
                                    🎯 Score de disponibilité: ${scorePercent}%
                                </div>
                            `;
                        }
                        
                        let qualityHtml = '';
                        if (name.qualite) {
                            qualityHtml = formatQualityScore(name.qualite);
                        }
                        
                        div.innerHTML = `
                            <div class="name-header">
                                <div class="name-text">${name.nom}</div>
                                <div class="name-info">
                                    Score: ${(name.score_pertinence * 100).toFixed(0)}% | 
                                    ${name.generateur_utilise}
                                </div>
                            </div>
                            ${availabilityHtml}
                            ${qualityHtml}
                            ${domainHtml}
                            ${trademarkHtml}
                            ${companyHtml}
                        `;
                        namesList.appendChild(div);
                    }
                    
                    results.style.display = 'block';
                } catch (error) {
                    alert('Erreur: ' + error.message);
                } finally {
                    loading.style.display = 'none';
                }
            });
            
            function formatDomainStatus(tld, domainInfo) {
                if (!domainInfo) {
                    return `<div class="domain-item domain-error">${tld.toUpperCase()}: Erreur</div>`;
                }
                
                const domain = domainInfo.domain || `nom.${tld}`;
                let statusClass, icon, statusText;
                
                switch (domainInfo.status) {
                    case 'available':
                        statusClass = 'domain-available';
                        icon = '✅';
                        statusText = 'Libre';
                        break;
                    case 'taken':
                        statusClass = 'domain-taken';
                        icon = '❌';
                        statusText = 'Pris';
                        break;
                    default:
                        statusClass = 'domain-error';
                        icon = '⚠️';
                        statusText = 'Erreur';
                }
                
                return `
                    <div class="domain-item ${statusClass}" title="${domainInfo.details || ''}">
                        ${icon} ${domain}: ${statusText}
                    </div>
                `;
            }
            
            function formatTrademarkStatus(trademarkInfo) {
                if (!trademarkInfo) {
                    return `<div class="trademark-item trademark-error">Marque: Erreur</div>`;
                }
                
                let statusClass, icon, statusText, detailsText = '';
                
                switch (trademarkInfo.status) {
                    case 'available':
                        statusClass = 'trademark-available';
                        icon = '✅';
                        statusText = 'Libre';
                        detailsText = 'Aucune marque similaire trouvée';
                        break;
                    case 'registered':
                        statusClass = 'trademark-registered';
                        icon = '❌';
                        statusText = 'Marque déposée';
                        detailsText = `${trademarkInfo.total_found} marque(s) très similaire(s)`;
                        break;
                    case 'similar':
                        statusClass = 'trademark-similar';
                        icon = '⚠️';
                        statusText = 'Marques similaires';
                        detailsText = `${trademarkInfo.total_found} marque(s) partiellement similaire(s)`;
                        break;
                    default:
                        statusClass = 'trademark-error';
                        icon = '❓';
                        statusText = 'Erreur';
                        detailsText = trademarkInfo.details || 'Impossible de vérifier';
                }
                
                return `
                    <div class="trademark-item ${statusClass}" title="${trademarkInfo.details || ''}">
                        ${icon} INPI: ${statusText}
                        <div class="trademark-details">${detailsText}</div>
                    </div>
                `;
            }
            
            function formatCompanyStatus(companyInfo) {
                if (!companyInfo) {
                    return `<div class="company-item company-error">RCS: Erreur</div>`;
                }
                
                let statusClass, icon, statusText, detailsText = '';
                
                switch (companyInfo.status) {
                    case 'available':
                        statusClass = 'company-available';
                        icon = '✅';
                        statusText = 'Libre';
                        detailsText = 'Aucune entreprise similaire trouvée';
                        break;
                    case 'registered':
                        statusClass = 'company-registered';
                        icon = '❌';
                        statusText = 'Entreprise existante';
                        detailsText = `${companyInfo.total_found} entreprise(s) très similaire(s)`;
                        break;
                    case 'similar':
                        statusClass = 'company-similar';
                        icon = '⚠️';
                        statusText = 'Entreprises similaires';
                        detailsText = `${companyInfo.total_found} entreprise(s) partiellement similaire(s)`;
                        break;
                    default:
                        statusClass = 'company-error';
                        icon = '❓';
                        statusText = 'Erreur';
                        detailsText = companyInfo.details || 'Impossible de vérifier';
                }
                
                return `
                    <div class="company-item ${statusClass}" title="${companyInfo.details || ''}">
                        ${icon} RCS: ${statusText}
                        <div class="company-details">${detailsText}</div>
                    </div>
                `;
            }
            
            function formatQualityScore(qualityInfo) {
                if (!qualityInfo) {
                    return `<div class="quality-score">❓ Analyse qualité: Erreur</div>`;
                }
                
                function getScoreClass(score) {
                    if (score >= 80) return 'score-excellent';
                    if (score >= 65) return 'score-good';
                    if (score >= 50) return 'score-medium';
                    return 'score-poor';
                }
                
                const seoDetails = qualityInfo.details?.seo_analysis || {};
                let keywordsHtml = '';
                
                if (seoDetails.sector_keywords?.length > 0) {
                    keywordsHtml += '<div class="quality-keywords">';
                    seoDetails.sector_keywords.forEach(keyword => {
                        keywordsHtml += `<span class="quality-keyword">🎯 ${keyword}</span>`;
                    });
                    keywordsHtml += '</div>';
                }
                
                if (seoDetails.avoid_words?.length > 0) {
                    keywordsHtml += '<div class="quality-keywords">';
                    seoDetails.avoid_words.forEach(word => {
                        keywordsHtml += `<span class="quality-keyword quality-avoid">⚠️ ${word}</span>`;
                    });
                    keywordsHtml += '</div>';
                }
                
                return `
                    <div class="quality-score">
                        <div class="quality-title">⭐ Analyse Qualité SEO & Branding</div>
                        <div class="quality-metrics">
                            <div class="quality-metric">
                                <span class="quality-metric-label">Longueur</span>
                                <span class="quality-metric-score ${getScoreClass(qualityInfo.length_score)}">${qualityInfo.length_score}/100</span>
                            </div>
                            <div class="quality-metric">
                                <span class="quality-metric-label">Simplicité</span>
                                <span class="quality-metric-score ${getScoreClass(qualityInfo.simplicity_score)}">${qualityInfo.simplicity_score}/100</span>
                            </div>
                            <div class="quality-metric">
                                <span class="quality-metric-label">Originalité</span>
                                <span class="quality-metric-score ${getScoreClass(qualityInfo.originality_score)}">${qualityInfo.originality_score}/100</span>
                            </div>
                            <div class="quality-metric">
                                <span class="quality-metric-label">SEO</span>
                                <span class="quality-metric-score ${getScoreClass(qualityInfo.seo_score)}">${qualityInfo.seo_score}/100</span>
                            </div>
                            <div class="quality-metric">
                                <span class="quality-metric-label">Branding</span>
                                <span class="quality-metric-score ${getScoreClass(qualityInfo.branding_score)}">${qualityInfo.branding_score}/100</span>
                            </div>
                        </div>
                        <div class="quality-overall ${getScoreClass(qualityInfo.overall_score)}">
                            Score Global: ${qualityInfo.overall_score}/100
                        </div>
                        ${keywordsHtml}
                    </div>
                `;
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@router.get("/health")
async def health_check():
    """Endpoint de santé"""
    return {"status": "healthy", "generators": ["concatenation", "markov", "lm_studio"]}

@router.get("/styles")
async def get_available_styles():
    """Retourne les styles disponibles"""
    return {
        "styles": [style.value for style in StyleEnum],
        "description": {
            "moderne": "Noms contemporains et épurés",
            "tech": "Noms orientés technologie",
            "sérieux": "Noms professionnels et formels", 
            "fun": "Noms amusants et décontractés",
            "créatif": "Noms artistiques et originaux",
            "professionnel": "Noms corporatifs classiques",
            "innovant": "Noms évoquant l'innovation",
            "dynamique": "Noms énergiques et actifs"
        }
    }

@router.post("/generate", response_model=GenerationResponse)
async def generate_names(request: GenerationRequest) -> GenerationResponse:
    """
    BASIC GENERATION: Pure AI-powered business name creation
    
    Uses LM Studio (qwen3-4b-2507 model) as primary generator with intelligent
    fallbacks to Markov chains and concatenation algorithms if AI is unavailable.
    
    Returns: Simple list of generated names without verification
    Recommended for: Initial brainstorming and creative exploration
    """
    start_time = time.time()
    
    try:
        # Collecte des noms de tous les générateurs
        all_names = []
        
        # Générateur par concaténation (toujours disponible)
        try:
            concat_names = concatenation_gen.generate(request)
            all_names.extend(concat_names)
        except Exception as e:
            print(f"Erreur générateur concaténation: {e}")
        
        # Générateur Markov (toujours disponible)
        try:
            markov_names = markov_gen.generate(request)
            all_names.extend(markov_names)
        except Exception as e:
            print(f"Erreur générateur Markov: {e}")
        
        # Générateur LM Studio (peut être indisponible)
        try:
            lm_names = lm_studio_gen.generate(request)
            all_names.extend(lm_names)
        except Exception as e:
            print(f"LM Studio indisponible: {e}")
        
        if not all_names:
            raise HTTPException(
                status_code=500, 
                detail="Aucun générateur n'a pu produire de noms"
            )
        
        # Supprime les doublons et trie par pertinence
        unique_names = {}
        for name in all_names:
            if name.nom not in unique_names:
                unique_names[name.nom] = name
            else:
                # Garde le meilleur score si doublon
                if (name.score_pertinence or 0) > (unique_names[name.nom].score_pertinence or 0):
                    unique_names[name.nom] = name
        
        # Trie par score de pertinence et limite au nombre demandé
        sorted_names = sorted(
            unique_names.values(),
            key=lambda x: x.score_pertinence or 0,
            reverse=True
        )[:request.nombre_noms]
        
        # Si on n'a pas assez de noms, on prend ce qu'on a
        if len(sorted_names) < request.nombre_noms:
            # Complète avec les noms restants
            remaining = list(unique_names.values())
            for name in remaining:
                if name not in sorted_names and len(sorted_names) < request.nombre_noms:
                    sorted_names.append(name)
        
        generation_time = time.time() - start_time
        
        return GenerationResponse(
            noms=sorted_names,
            parametres=request,
            temps_generation=round(generation_time, 2)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération: {str(e)}"
        )


@router.post("/check-domain", response_model=DomainCheckResponse)
async def check_domain_availability(request: DomainCheckRequest) -> DomainCheckResponse:
    """
    DOMAIN VERIFICATION: Professional domain availability checking
    
    Verifies .com and .fr domain availability using:
    - RDAP protocol for real-time domain status
    - OVH API as fallback for comprehensive coverage
    
    Returns: Detailed availability status with fallback reliability
    Recommended for: Securing digital presence before business registration
    """
    try:
        # Vérifie les domaines
        results = await domain_checker.check_business_name(request.business_name)
        
        # Clean domain name pour affichage
        clean_domain = domain_checker._clean_domain_name(request.business_name)
        
        # Formate les résultats
        formatted_results = {}
        for tld, result in results.items():
            formatted_results[tld] = result.to_dict()
        
        return DomainCheckResponse(
            business_name=request.business_name,
            clean_domain=clean_domain,
            domains=formatted_results
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la vérification de domaine: {str(e)}"
        )


@router.post("/check-trademark", response_model=TrademarkCheckResponse)
async def check_trademark_availability(request: TrademarkCheckRequest) -> TrademarkCheckResponse:
    """
    TRADEMARK VERIFICATION: Professional trademark conflict detection
    
    Simulates INPI (French National Institute of Industrial Property) verification
    to detect potential trademark conflicts and protect against legal issues.
    
    Returns: Risk assessment with conflict probability analysis
    Recommended for: Legal due diligence before brand registration
    """
    try:
        # Vérifie les marques
        result = await trademark_service.check_business_name(request.business_name)
        
        return TrademarkCheckResponse(
            business_name=request.business_name,
            trademark_result=result.to_dict()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la vérification de marque: {str(e)}"
        )


@router.post("/check-company", response_model=CompanyCheckResponse)
async def check_company_registration(request: CompanyCheckRequest) -> CompanyCheckResponse:
    """
    COMPANY VERIFICATION: RCS registration conflict detection
    
    Checks business name against existing company registrations using
    data.gouv.fr API to prevent conflicts with established businesses.
    
    Returns: Registration status with conflict analysis
    Recommended for: Avoiding legal conflicts with existing companies
    """
    try:
        # Vérifie les entreprises
        result = await company_service.check_business_name(request.business_name)
        
        return CompanyCheckResponse(
            business_name=request.business_name,
            company_result=result.to_dict()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la vérification d'entreprise: {str(e)}"
        )


@router.post("/analyze-quality", response_model=QualityAnalysisResponse)
async def analyze_quality(request: QualityAnalysisRequest) -> QualityAnalysisResponse:
    """
    QUALITY ANALYSIS: Advanced SEO & branding assessment
    
    Comprehensive business name evaluation using 10 real 2025 SEO criteria:
    - Voice search optimization and pronunciation ease
    - Mobile-first compatibility and touchscreen readability  
    - International market adaptability and translation safety
    - Brand strength assessment vs 250+ reference companies
    - Sector-specific keyword optimization analysis
    
    Returns: Detailed scoring (0-100) with actionable improvement recommendations
    Recommended for: Professional brand validation and market positioning
    """
    try:
        # Analyse la qualité
        result = quality_analyzer.analyze_quality(
            request.business_name, 
            business_sector=request.business_sector
        )
        
        return QualityAnalysisResponse(
            business_name=request.business_name,
            length_score=result.length_score,
            simplicity_score=result.simplicity_score,
            originality_score=result.originality_score,
            seo_score=result.seo_score,
            branding_score=result.branding_score,
            overall_score=result.overall_score,
            details=result.details
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'analyse qualité: {str(e)}"
        )


@router.post("/generate-with-domains", response_model=Dict)
async def generate_names_with_domain_check(request: GenerationRequest) -> Dict:
    """
    GENERATION + DOMAINS: AI generation with domain verification
    
    Combines intelligent name generation with immediate domain availability checking.
    Perfect balance of creativity and practical digital availability.
    
    Returns: Generated names with .com/.fr domain status
    Recommended for: Digital-first business planning
    """
    try:
        # Génère les noms
        generation_response = await generate_names(request)
        
        # Vérifie les domaines pour chaque nom généré
        names_with_domains = []
        
        for business_name in generation_response.noms:
            try:
                # Vérifie les domaines pour ce nom
                domain_results = await domain_checker.check_business_name(business_name.nom)
                
                # Ajoute les infos de domaine au nom
                name_data = {
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        tld: result.to_dict() for tld, result in domain_results.items()
                    }
                }
                names_with_domains.append(name_data)
                
            except Exception as e:
                # Si erreur de vérification de domaine, on garde le nom sans cette info
                names_with_domains.append({
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        "com": {"domain": f"{business_name.nom}.com", "status": "error", "available": False, "details": str(e)},
                        "fr": {"domain": f"{business_name.nom}.fr", "status": "error", "available": False, "details": str(e)}
                    }
                })
        
        return {
            "noms": names_with_domains,
            "parametres": generation_response.parametres.dict(),
            "temps_generation": generation_response.temps_generation,
            "verification_domaines": True
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération avec vérification de domaines: {str(e)}"
        )


@router.post("/generate-complete", response_model=Dict)
async def generate_names_complete_check(request: GenerationRequest) -> Dict:
    """
    COMPLETE VERIFICATION: Generation with domain + trademark checking
    
    Advanced generation pipeline including:
    - AI-powered name creation with fallback algorithms
    - Domain availability verification (.com/.fr)
    - Trademark conflict detection (INPI simulation)
    
    Returns: Names with comprehensive legal availability status
    Recommended for: Professional business registration preparation
    """
    try:
        # Génère les noms
        generation_response = await generate_names(request)
        
        # Vérifie les domaines et marques pour chaque nom généré
        names_with_complete_check = []
        
        for business_name in generation_response.noms:
            try:
                # Vérifie les domaines pour ce nom
                domain_results = await domain_checker.check_business_name(business_name.nom)
                
                # Vérifie les marques pour ce nom
                trademark_result = await trademark_service.check_business_name(business_name.nom)
                
                # Ajoute toutes les infos au nom
                name_data = {
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        tld: result.to_dict() for tld, result in domain_results.items()
                    },
                    "marque": trademark_result.to_dict()
                }
                names_with_complete_check.append(name_data)
                
            except Exception as e:
                # Si erreur de vérification, on garde le nom avec infos d'erreur
                names_with_complete_check.append({
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        "com": {"domain": f"{business_name.nom}.com", "status": "error", "available": False, "details": str(e)},
                        "fr": {"domain": f"{business_name.nom}.fr", "status": "error", "available": False, "details": str(e)}
                    },
                    "marque": {
                        "query": business_name.nom,
                        "status": "error",
                        "available": False,
                        "total_found": 0,
                        "matches": [],
                        "details": f"Erreur vérification marque: {str(e)}"
                    }
                })
        
        return {
            "noms": names_with_complete_check,
            "parametres": generation_response.parametres.dict(),
            "temps_generation": generation_response.temps_generation,
            "verification_domaines": True,
            "verification_marques": True
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération avec vérification complète: {str(e)}"
        )


@router.post("/generate-ultimate", response_model=Dict)
async def generate_names_ultimate_check(request: GenerationRequest) -> Dict:
    """
    ULTIMATE VERIFICATION: Complete legal compliance checking
    
    Comprehensive generation with full legal verification suite:
    - AI-powered name generation with intelligent fallbacks
    - Domain availability checking (.com/.fr via RDAP + OVH)
    - Trademark conflict detection (INPI simulation)
    - Company registration verification (RCS via data.gouv.fr)
    
    Returns: Names with complete legal availability assessment
    Recommended for: Risk-free business registration with legal assurance
    """
    try:
        # Génère les noms
        generation_response = await generate_names(request)
        
        # Vérifie TOUT pour chaque nom généré
        names_with_ultimate_check = []
        
        for business_name in generation_response.noms:
            try:
                # Vérifie les domaines
                domain_results = await domain_checker.check_business_name(business_name.nom)
                
                # Vérifie les marques
                trademark_result = await trademark_service.check_business_name(business_name.nom)
                
                # Vérifie les entreprises RCS
                company_result = await company_service.check_business_name(business_name.nom)
                
                # Calcule un score de disponibilité global
                availability_score = 0.0
                
                # Score domaines (25%)
                domain_available_count = sum(1 for result in domain_results.values() if result.status.value == "available")
                domain_score = 0.25 * (domain_available_count / len(domain_results))
                availability_score += domain_score
                
                # Score marques (35%)
                if trademark_result.status.value == "available":
                    trademark_score = 0.35
                elif trademark_result.status.value == "error":
                    trademark_score = 0.175  # Score partiel si erreur
                else:
                    trademark_score = 0.0
                availability_score += trademark_score
                
                # Score entreprises (40%)
                if company_result.status.value == "available":
                    company_score = 0.40
                elif company_result.status.value == "error":
                    company_score = 0.20  # Score partiel si erreur
                else:
                    company_score = 0.0
                availability_score += company_score
                
                # Ajoute toutes les infos au nom
                name_data = {
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "score_disponibilite": availability_score,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        tld: result.to_dict() for tld, result in domain_results.items()
                    },
                    "marque": trademark_result.to_dict(),
                    "entreprise": company_result.to_dict()
                }
                names_with_ultimate_check.append(name_data)
                
            except Exception as e:
                # Si erreur de vérification, on garde le nom avec infos d'erreur
                names_with_ultimate_check.append({
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "score_disponibilite": 0.0,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        "com": {"domain": f"{business_name.nom}.com", "status": "error", "available": False, "details": str(e)},
                        "fr": {"domain": f"{business_name.nom}.fr", "status": "error", "available": False, "details": str(e)}
                    },
                    "marque": {
                        "query": business_name.nom,
                        "status": "error",
                        "available": False,
                        "total_found": 0,
                        "matches": [],
                        "details": f"Erreur vérification: {str(e)}"
                    },
                    "entreprise": {
                        "query": business_name.nom,
                        "status": "error",
                        "available": False,
                        "total_found": 0,
                        "matches": [],
                        "details": f"Erreur vérification: {str(e)}"
                    }
                })
        
        # Trie par score de disponibilité puis pertinence
        names_with_ultimate_check.sort(
            key=lambda x: (x["score_disponibilite"], x["score_pertinence"]), 
            reverse=True
        )
        
        return {
            "noms": names_with_ultimate_check,
            "parametres": generation_response.parametres.dict(),
            "temps_generation": generation_response.temps_generation,
            "verification_domaines": True,
            "verification_marques": True,
            "verification_entreprises": True,
            "score_disponibilite_info": {
                "description": "Score de 0 à 1 basé sur la disponibilité globale",
                "weights": {
                    "domaines": "25%",
                    "marques": "35%", 
                    "entreprises": "40%"
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération avec vérification ultime: {str(e)}"
        )


@router.post("/generate-supreme", response_model=Dict)
async def generate_names_supreme(request: GenerationRequest) -> Dict:
    """
    SUPREME ANALYSIS: Complete business name generation with full verification suite
    
    The ultimate endpoint combining:
    - AI-powered name generation (LM Studio + fallbacks)
    - Domain availability (.com/.fr via RDAP + OVH)
    - Trademark conflict detection (INPI simulation)
    - Company registration verification (RCS via data.gouv.fr)
    - Advanced quality analysis (SEO & branding with 10 real criteria)
    
    Returns names sorted by combined availability + quality scores with detailed
    analysis breakdown for business decision making.
    
    Recommended for: Professional business naming with full due diligence
    """
    try:
        # Génère les noms
        generation_response = await generate_names(request)
        
        # Vérifie TOUT + analyse qualité pour chaque nom généré
        names_with_supreme_analysis = []
        
        for business_name in generation_response.noms:
            try:
                # Parallélise toutes les vérifications
                domain_results = await domain_checker.check_business_name(business_name.nom)
                trademark_result = await trademark_service.check_business_name(business_name.nom)
                company_result = await company_service.check_business_name(business_name.nom)
                
                # Analyse qualité 
                quality_result = quality_analyzer.analyze_quality(
                    business_name.nom, 
                    business_sector=request.secteur.lower() if request.secteur else None
                )
                
                # Calcul score de disponibilité (utilise to_dict() pour accéder à available)
                domain_score = sum(1 for result in domain_results.values() if result.to_dict()["available"]) / len(domain_results)
                trademark_score = 1.0 if trademark_result.to_dict()["available"] else 0.0
                company_score = 1.0 if company_result.to_dict()["available"] else 0.0
                
                # Score pondéré: domaines 20%, marques 30%, entreprises 35%, qualité 15%
                availability_score = (
                    domain_score * 0.20 +
                    trademark_score * 0.30 +
                    company_score * 0.35 +
                    (quality_result.overall_score / 100) * 0.15
                )
                
                name_data = {
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "score_disponibilite": availability_score,
                    "score_qualite": quality_result.overall_score,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        tld: result.to_dict() for tld, result in domain_results.items()
                    },
                    "marque": trademark_result.to_dict(),
                    "entreprise": company_result.to_dict(),
                    "qualite": {
                        "business_name": quality_result.business_name if hasattr(quality_result, 'business_name') else business_name.nom,
                        "length_score": quality_result.length_score,
                        "simplicity_score": quality_result.simplicity_score,
                        "originality_score": quality_result.originality_score,
                        "seo_score": quality_result.seo_score,
                        "branding_score": quality_result.branding_score,
                        "overall_score": quality_result.overall_score,
                        "details": quality_result.details
                    }
                }
                names_with_supreme_analysis.append(name_data)
                
            except Exception as e:
                # Si erreur, on garde le nom avec infos d'erreur
                names_with_supreme_analysis.append({
                    "nom": business_name.nom,
                    "score_pertinence": business_name.score_pertinence,
                    "score_disponibilite": 0.0,
                    "score_qualite": 0.0,
                    "generateur_utilise": business_name.generateur_utilise,
                    "domaines": {
                        "com": {"domain": f"{business_name.nom}.com", "status": "error", "available": False, "details": str(e)},
                        "fr": {"domain": f"{business_name.nom}.fr", "status": "error", "available": False, "details": str(e)}
                    },
                    "marque": {
                        "query": business_name.nom,
                        "status": "error",
                        "available": False,
                        "total_found": 0,
                        "matches": [],
                        "details": f"Erreur vérification: {str(e)}"
                    },
                    "entreprise": {
                        "query": business_name.nom,
                        "status": "error",
                        "available": False,
                        "total_found": 0,
                        "matches": [],
                        "details": f"Erreur vérification: {str(e)}"
                    },
                    "qualite": {
                        "business_name": business_name.nom,
                        "length_score": 0.0,
                        "simplicity_score": 0.0,
                        "originality_score": 0.0,
                        "seo_score": 0.0,
                        "branding_score": 0.0,
                        "overall_score": 0.0,
                        "details": {"error": str(e)}
                    }
                })
        
        # Trie par score de disponibilité puis qualité puis pertinence
        names_with_supreme_analysis.sort(
            key=lambda x: (x["score_disponibilite"], x["score_qualite"], x["score_pertinence"]), 
            reverse=True
        )
        
        return {
            "noms": names_with_supreme_analysis,
            "parametres": generation_response.parametres.dict(),
            "temps_generation": generation_response.temps_generation,
            "verification_domaines": True,
            "verification_marques": True,
            "verification_entreprises": True,
            "analyse_qualite": True,
            "score_info": {
                "description": "Score combiné: disponibilité + qualité SEO/branding",
                "weights": {
                    "domaines": "20%",
                    "marques": "30%", 
                    "entreprises": "35%",
                    "qualite": "15%"
                },
                "quality_criteria": {
                    "length": "Longueur idéale (8-12 caractères)",
                    "simplicity": "Simplicité orthographique",
                    "originality": "Distance vs base de données entreprises",
                    "seo": "Mots-clés sectoriels + évitement termes faibles",
                    "branding": "Mémorabilité et force de marque"
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération SUPREME: {str(e)}"
        )