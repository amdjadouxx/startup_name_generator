"""
Point d'entrée principal de l'application SEO Name Generator
"""
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import Config

def create_app() -> FastAPI:
    """Crée et configure l'application FastAPI"""
    
    app = FastAPI(
        title="SEO Name Generator",
        description="Générateur de noms d'entreprise utilisant différentes stratégies (Markov, Concaténation, LM Studio)",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Configuration CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # En production, spécifier les domaines autorisés
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Inclusion des routes
    app.include_router(router, prefix="/api", tags=["name-generation"])
    app.include_router(router, prefix="", tags=["frontend"])  # Pour la page d'accueil
    
    return app

# Création de l'instance de l'app
app = create_app()

if __name__ == "__main__":
    print("🚀 Démarrage du générateur de noms d'entreprise...")
    print(f"📊 Interface disponible sur: http://localhost:{Config.API_PORT}")
    print(f"📖 Documentation API: http://localhost:{Config.API_PORT}/docs")
    print(f"🔗 LM Studio configuré sur: {Config.LM_STUDIO_BASE_URL}")
    
    uvicorn.run(
        "main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True,  # Rechargement automatique en dev
        log_level="info"
    )