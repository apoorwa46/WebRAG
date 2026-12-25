from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from app.database.db import initialize_database
from app.routes.documents import router as documents_router



app = FastAPI( 
    title="WebRAG API",
    description="A FastAPI backend for WebRAG, a web-based Retrieval-Augmented Generation (RAG) application.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Allow react frontend to access the backend API
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    initialize_database()


app.include_router(documents_router)




@app.get("/")
def root():
    return {
        "message": "Welcome to the WebRAG API! Use the /search endpoint to perform retrieval-augmented generation queries.",
        "status": "success",
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "WebRAG API",
    }

