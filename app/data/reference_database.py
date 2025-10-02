"""
Reference Database for Business Name Originality Analysis
Contains curated datasets for calculating name uniqueness and market conflicts

This module provides comprehensive reference data including:
- Major French companies (CAC 40, SBF 120)
- Popular French brands across multiple sectors
- Business naming patterns and trends
- SEO-positive and negative terms by industry
- International brand considerations

Used for:
- Originality scoring via Levenshtein distance
- Brand conflict detection
- Sector-specific keyword optimization
- SEO term analysis and scoring
"""

# Top French companies (CAC 40 + SBF 120)
# Used for originality analysis - new business names should be sufficiently different
MAJOR_FRENCH_COMPANIES = [
    # CAC 40
    'airbus', 'axa', 'bnp', 'paribas', 'bouygues', 'capgemini', 'carrefour',
    'credit', 'agricole', 'danone', 'dassault', 'engie', 'essilor', 'kering',
    'loreal', 'lvmh', 'michelin', 'orange', 'pernod', 'ricard', 'publicis',
    'renault', 'safran', 'sanofi', 'schneider', 'societe', 'generale',
    'stellantis', 'thales', 'totalenergies', 'unibail', 'veolia', 'vinci',
    'vivendi', 'worldline', 'eurofins', 'hermes', 'legrand', 'teleperformance',
    
    # SBF 120 supplémentaires
    'accor', 'alstom', 'arkema', 'atos', 'biomerieux', 'bollore', 'bureau',
    'veritas', 'casino', 'covivio', 'dassault', 'edenred', 'eiffage',
    'faurecia', 'gecina', 'getlink', 'icade', 'iliad', 'ipsen', 'jcdecaux',
    'klepierre', 'korian', 'lagardere', 'nexity', 'neoen', 'plastic',
    'omnium', 'peugeot', 'remy', 'cointreau', 'rubis', 'sartorius',
    'scor', 'sodexo', 'soitec', 'spie', 'suez', 'technip', 'valeo'
]

# Sector-specific keywords for SEO optimization
# These terms provide SEO value when included in business names
SECTOR_KEYWORDS = {
    'tech': [
        'tech', 'digital', 'cyber', 'smart', 'ai', 'data', 'cloud', 'web',
        'soft', 'code', 'dev', 'app', 'sys', 'net', 'info', 'micro',
        'nano', 'quantum', 'blockchain', 'crypto', 'algorithm', 'neural',
        'robotics', 'automation', 'iot', 'virtual', 'augmented', 'machine'
    ],
    'consulting': [
        'consulting', 'conseil', 'expert', 'advisory', 'strategy', 'audit',
        'management', 'business', 'corporate', 'performance', 'optimization',
        'transformation', 'innovation', 'excellence', 'solution', 'service'
    ],
    'finance': [
        'finance', 'invest', 'capital', 'fund', 'asset', 'wealth', 'bank',
        'credit', 'loan', 'insurance', 'risk', 'trading', 'equity', 'debt',
        'fintech', 'payment', 'crypto', 'blockchain', 'defi', 'neobank'
    ],
    'health': [
        'health', 'medical', 'pharma', 'biotech', 'wellness', 'care', 'life',
        'clinic', 'hospital', 'diagnostic', 'therapeutic', 'surgery', 'dental',
        'nutrition', 'fitness', 'mental', 'telemedicine', 'digital health'
    ],
    'energy': [
        'energy', 'power', 'electric', 'solar', 'wind', 'nuclear', 'hydro',
        'renewable', 'sustainable', 'green', 'eco', 'carbon', 'climate',
        'battery', 'storage', 'grid', 'smart grid', 'efficiency'
    ],
    'retail': [
        'retail', 'commerce', 'shop', 'store', 'market', 'ecommerce', 'online',
        'marketplace', 'fashion', 'luxury', 'brand', 'consumer', 'goods',
        'distribution', 'logistics', 'supply chain', 'fulfillment'
    ]
}

# Popular French brands (INPI simulation data)
# Used for trademark conflict detection and brand similarity analysis
POPULAR_FRENCH_BRANDS = [
    # Mode & Luxe
    'chanel', 'dior', 'hermes', 'cartier', 'balmain', 'givenchy', 'celine',
    'moynat', 'berluti', 'kenzo', 'isabel', 'marant', 'jacquemus', 'ami',
    'lemaire', 'maison', 'margiela', 'saint', 'laurent', 'balenciaga',
    
    # Cosmétiques
    'loreal', 'lancome', 'yves', 'rocher', 'clarins', 'sisley', 'caudalie',
    'nuxe', 'vichy', 'laroche', 'posay', 'avene', 'eucerin', 'bioderma',
    
    # Alimentation
    'danone', 'evian', 'perrier', 'badoit', 'volvic', 'bonne', 'maman',
    'elle', 'vire', 'president', 'babybel', 'kiri', 'boursin', 'roquefort',
    'camembert', 'brie', 'champagne', 'cognac', 'armagnac', 'calvados',
    
    # Tech & Services
    'orange', 'free', 'bouygues', 'sfr', 'deezer', 'blablacar', 'doctolib',
    'leboncoin', 'vinted', 'payfit', 'swile', 'alan', 'qonto', 'lydia',
    
    # Distribution
    'carrefour', 'auchan', 'leclerc', 'intermarche', 'casino', 'monoprix',
    'franprix', 'prisunic', 'galeries', 'lafayette', 'printemps', 'fnac'
]

# Common business naming patterns
# Analysis of successful business naming conventions
COMMON_BUSINESS_PATTERNS = {
    'prefixes': [
        'neo', 'smart', 'digital', 'cyber', 'meta', 'ultra', 'super', 'mega',
        'micro', 'nano', 'quantum', 'future', 'next', 'pro', 'expert', 'master',
        'prime', 'first', 'top', 'best', 'max', 'optimal', 'perfect', 'pure'
    ],
    'suffixes': [
        'tech', 'lab', 'hub', 'box', 'co', 'corp', 'group', 'systems', 'solutions',
        'services', 'consulting', 'partners', 'associates', 'ventures', 'capital',
        'fund', 'invest', 'finance', 'bank', 'pay', 'soft', 'ware', 'app', 'net',
        'web', 'cloud', 'data', 'analytics', 'intelligence', 'automation', 'robotics'
    ]
}

# Words to avoid for better SEO and branding performance
# These terms reduce search visibility and brand strength
WORDS_TO_AVOID = {
    'generic': [
        'company', 'enterprise', 'business', 'firm', 'corporation', 'inc',
        'ltd', 'llc', 'sarl', 'sas', 'sa', 'eurl', 'auto', 'entrepreneur'
    ],
    'weak': [
        'simple', 'basic', 'easy', 'quick', 'fast', 'cheap', 'low', 'mini',
        'micro', 'small', 'tiny', 'short', 'brief', 'little', 'minor'
    ],
    'negative': [
        'old', 'slow', 'heavy', 'complex', 'difficult', 'hard', 'expensive',
        'costly', 'bad', 'poor', 'weak', 'fail', 'error', 'bug', 'problem'
    ],
    'overused': [
        'innovation', 'solution', 'global', 'international', 'worldwide',
        'universal', 'total', 'complete', 'full', 'advanced', 'premium',
        'professional', 'enterprise', 'business', 'commercial', 'industrial'
    ]
}

# SEO-positive terms by business sector
# These terms enhance search visibility and sector relevance
SEO_POSITIVE_TERMS = {
    'general': [
        'create', 'build', 'design', 'develop', 'make', 'craft', 'forge',
        'shape', 'form', 'construct', 'engineer', 'architect', 'plan'
    ],
    'tech': [
        'code', 'dev', 'app', 'soft', 'sys', 'net', 'web', 'cloud',
        'data', 'algo', 'ai', 'ml', 'quantum', 'cyber', 'digital'
    ],
    'service': [
        'help', 'assist', 'support', 'guide', 'consult', 'advise',
        'expert', 'master', 'pro', 'specialist', 'guru', 'ninja'
    ]
}

def get_reference_database():
    """
    Returns the complete reference database for originality analysis
    
    Combines multiple data sources:
    - Major French companies (CAC 40, SBF 120)
    - Popular French brands across sectors
    - Common business naming pattern combinations
    
    Returns:
        list: Complete list of reference business names for comparison
    """
    all_names = set()
    
    # Ajouter toutes les sources
    all_names.update(MAJOR_FRENCH_COMPANIES)
    all_names.update(POPULAR_FRENCH_BRANDS)
    
    # Ajouter les combinaisons communes
    for prefix in COMMON_BUSINESS_PATTERNS['prefixes'][:10]:  # Top 10
        for suffix in COMMON_BUSINESS_PATTERNS['suffixes'][:10]:  # Top 10
            all_names.add(f"{prefix}{suffix}")
    
    return list(all_names)

def get_sector_keywords(sector=None):
    """Retourne les mots-clés pour un secteur donné"""
    if sector and sector in SECTOR_KEYWORDS:
        return SECTOR_KEYWORDS[sector]
    return []

def get_words_to_avoid():
    """Retourne tous les mots à éviter"""
    avoid_words = set()
    for category in WORDS_TO_AVOID.values():
        avoid_words.update(category)
    return list(avoid_words)

def get_seo_positive_terms(sector=None):
    """Retourne les termes SEO positifs"""
    terms = set(SEO_POSITIVE_TERMS['general'])
    if sector and sector in SEO_POSITIVE_TERMS:
        terms.update(SEO_POSITIVE_TERMS[sector])
    return list(terms)