# 🚀 AI Business Name Generator with Advanced Analysis

A comprehensive business name generation platform featuring AI-powered generation, legal verification, and advanced SEO & branding quality analysis.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Quality Analysis System](#quality-analysis-system)
- [Verification Systems](#verification-systems)
- [Development Iterations](#development-iterations)
- [Configuration](#configuration)
- [Contributing](#contributing)

## ✨ Features

### 🤖 AI-Powered Generation
- **LM Studio Integration**: Local AI model (qwen3-4b-2507) for creative name generation
- **Markov Chain Generator**: Statistical approach based on linguistic patterns
- **Concatenation Generator**: Intelligent combination of keywords and business terms
- **Multiple Styles**: Modern, Tech, Professional, Creative, Dynamic, etc.

### 🔍 Legal & Technical Verification
- **Domain Availability**: Real-time .com/.fr domain checking via RDAP API + OVH fallback
- **Trademark Verification**: French INPI trademark simulation with similarity scoring
- **Company Registration**: RCS verification via French government data.gouv.fr API
- **Comprehensive Scoring**: Combined availability scoring with intelligent weighting

### ⭐ Advanced Quality Analysis (SEO & Branding)
- **10 Real SEO Criteria**: Voice search, exact match domains, mobile optimization, international compatibility
- **Branding Metrics**: Memorability, pronunciation ease, brand strength assessment
- **Originality Scoring**: Levenshtein distance analysis against 250+ reference companies
- **Sector-Specific Analysis**: Tech, finance, health, energy, retail keyword optimization

## 🏗️ Architecture

```
app/
├── api/
│   └── routes.py              # FastAPI endpoints and web interface
├── core/
│   └── config.py              # Configuration management
├── data/
│   ├── reference_database.py  # Enterprise names & keyword database
│   └── __init__.py
├── generators/
│   ├── base.py                # Abstract generator interface
│   ├── concatenation.py       # Keyword combination generator
│   ├── lm_studio.py           # AI model integration
│   ├── markov.py              # Statistical text generation
│   └── __init__.py
├── models/
│   ├── business_name.py       # Data models and schemas
│   └── __init__.py
├── services/
│   ├── company_checker.py     # RCS company verification
│   ├── domain_checker.py      # Domain availability checking
│   ├── quality_analyzer.py    # SEO & branding analysis
│   ├── trademark_checker.py   # INPI trademark verification
│   └── __init__.py
└── __init__.py
```

## 🚀 Installation

### Prerequisites
- Python 3.11+
- Virtual environment (recommended)
- LM Studio (optional, for AI generation)

### Setup
```bash
# Clone the repository
git clone <repository-url>
cd seo_name

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the application
python main.py
```

### LM Studio Configuration (Optional)
1. Download and install [LM Studio](https://lmstudio.ai/)
2. Load the qwen3-4b-2507 model
3. Start local server on http://127.0.0.1:1234
4. The application will automatically detect and use LM Studio

## 💻 Usage

### Web Interface
Access the web interface at `http://localhost:8000`

**Features:**
- ✅ Domain verification (.com/.fr)
- ✅ Trademark verification (INPI simulation)
- ✅ Company registration verification (RCS)
- ✅ Advanced quality analysis (SEO & branding)

### Configuration Options
- **Sector**: Technology, Healthcare, Finance, Energy, etc.
- **Style**: Modern, Tech, Professional, Creative, Dynamic, etc.
- **Keywords**: Custom keywords for generation
- **Verification Options**: Enable/disable each verification type

## 📡 API Endpoints

### Generation Endpoints

#### Basic Generation
```http
POST /api/generate
```

#### With Domain Verification
```http
POST /api/generate-with-domains
```

#### Complete Verification (Domains + Trademarks)
```http
POST /api/generate-complete
```

#### Ultimate Verification (Domains + Trademarks + Companies)
```http
POST /api/generate-ultimate
```

#### Supreme Analysis (All Verifications + Quality Analysis)
```http
POST /api/generate-supreme
```

### Individual Verification Endpoints

#### Domain Check
```http
POST /api/check-domain
Content-Type: application/json

{
    "business_name": "TechFlow"
}
```

#### Trademark Check
```http
POST /api/check-trademark
Content-Type: application/json

{
    "business_name": "TechFlow"
}
```

#### Company Registration Check
```http
POST /api/check-company
Content-Type: application/json

{
    "business_name": "TechFlow"
}
```

#### Quality Analysis
```http
POST /api/analyze-quality
Content-Type: application/json

{
    "business_name": "TechFlow",
    "business_sector": "tech"
}
```

## ⭐ Quality Analysis System

### SEO Scoring Criteria (0-100 points)

#### 🎯 **Real SEO Factors (2025 Standards)**
1. **Voice Search Optimization** (12 pts): Pronunciation ease for voice assistants
2. **Exact Match Domain** (10 pts): Name = potential domain without extensions
3. **Sector Keywords** (8 pts each): Relevant industry terms (exact match only)
4. **SEO-Optimal Length** (15 pts): 4-8 characters perfect, 9-12 acceptable
5. **2025 Trends** (6 pts each): AI, quantum, neural, smart, eco, bio, cyber
6. **Mobile Optimization** (8 pts): Easy to type on mobile devices
7. **International Compatibility** (7 pts): Pronounceable across languages
8. **Digital Memorability** (10 pts): Strong brand patterns and structures
9. **Brand Conflict Penalty** (up to -25 pts): Similarity to major brands

### Branding Metrics
- **Memorability**: Length, syllable count, phonetic balance
- **Pronunciation**: Vowel/consonant ratio, difficult sound patterns
- **Visual Impact**: Character diversity, strong endings
- **Brand Strength**: Professional assessment of market potential

### Originality Analysis
- **Database Comparison**: 250+ French companies (CAC 40, SBF 120, major brands)
- **Levenshtein Distance**: Character-level similarity scoring
- **Fuzzy Matching**: Phonetic similarity detection
- **Sector-Specific**: Enhanced analysis for business domains

## 🔐 Verification Systems

### Domain Availability
- **Primary**: RDAP API for authoritative domain status
- **Fallback**: OVH web scraping for reliable backup
- **Coverage**: .com and .fr extensions
- **Real-time**: Live verification with caching optimization

### Trademark Verification (INPI Simulation)
- **Realistic Simulation**: Based on French trademark database patterns
- **Similarity Scoring**: Fuzzy matching with configurable thresholds
- **Classification**: Available, registered, similar marks detection
- **Legal Insight**: Potential conflict assessment

### Company Registration (RCS)
- **Official API**: French government data.gouv.fr integration
- **Real Data**: Live company registry search
- **Conflict Detection**: Exact and similar name matching
- **Business Intelligence**: Market presence analysis

## 🔄 Development Iterations

### ✅ Iteration 1 - MVP Generation
- Basic LM Studio integration
- Simple web interface
- Multiple generation algorithms

### ✅ Iteration 2 - Domain Verification
- RDAP API integration
- OVH fallback system
- Real-time domain checking

### ✅ Iteration 3 - Trademark Verification
- INPI simulation system
- Trademark conflict detection
- Legal compliance scoring

### ✅ Iteration 4 - Company Registration
- data.gouv.fr API integration
- RCS database verification
- Business conflict analysis

### ✅ Iteration 5 - Advanced Quality Analysis
- 10-criteria SEO scoring system
- Advanced branding metrics
- Comprehensive quality assessment
- Supreme endpoint with all features

## ⚙️ Configuration

### Dependencies
```
fastapi==0.104.1           # Web framework
uvicorn==0.24.0            # ASGI server
httpx==0.25.2              # HTTP client
beautifulsoup4==4.12.2     # Web scraping
nltk==3.8.1                # Natural language processing
spacy==3.7.2               # Advanced NLP
fuzzywuzzy==0.18.0         # Fuzzy string matching
python-Levenshtein==0.23.0 # String distance algorithms
unidecode==1.3.7           # Unicode normalization
numpy==1.26.2              # Numerical computing
```

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Install development dependencies
4. Run tests before submitting

### Code Style
- Python: PEP 8 compliance
- Comments: English language
- Documentation: Comprehensive docstrings
- Testing: Unit tests for critical functions

---

**Built with ❤️ for entrepreneurs and business creators**