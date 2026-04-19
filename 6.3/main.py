from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import os
import secrets
from dotenv import load_dotenv

load_dotenv()

MODE = os.getenv("MODE", "DEV")
DOCS_USER = os.getenv("DOCS_USER", "admin")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "secret")

security = HTTPBasic()

def auth_docs(credentials: HTTPBasicCredentials = Depends(security)):
    if not (secrets.compare_digest(credentials.username, DOCS_USER) and secrets.compare_digest(credentials.password, DOCS_PASSWORD)):
        raise HTTPException(status_code=401, detail="Unauthorized", headers={"WWW-Authenticate": "Basic"})
    return credentials

if MODE == "DEV":
    app = FastAPI(docs_url="/docs", redoc_url=None, openapi_url="/openapi.json")
    
    @app.get("/docs", include_in_schema=False)
    def get_docs(_=Depends(auth_docs)):
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content="<script>window.location.href='/docs'</script>")
    
    @app.get("/openapi.json", include_in_schema=False)
    def get_openapi(_=Depends(auth_docs)):
        return app.openapi()
        
elif MODE == "PROD":
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    
    @app.get("/docs")
    @app.get("/openapi.json")
    @app.get("/redoc")
    def not_found():
        raise HTTPException(status_code=404)
else:
    raise ValueError(f"Invalid MODE: {MODE}")

@app.get("/")
def root():
    return {"mode": MODE}