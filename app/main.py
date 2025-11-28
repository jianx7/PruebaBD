#app/main.py
from fastapi import FastAPI
from app.routers import chat, auth, complaint
from fastapi.middleware.cors import CORSMiddleware

# Orígenes permitidos
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

# Crear la instancia principal de FastAPI (UNA SOLA VEZ)
app = FastAPI(
    title="API DenunciaYa!",
    description="API de DenunciaYA!",
    version="0.1.0"
)

# Configurar CORS (DESPUÉS de crear app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # origen del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar el router del chat
app.include_router(chat.router, prefix="/api", tags=["Chat IA"])
# Registrar router de autenticación
app.include_router(auth.router)
# Registrar router de predenuncias
app.include_router(complaint.router)

# Endpoint raíz para verificar el estado
@app.get("/")
async def root():
    return {"message": "Funcionando!"}