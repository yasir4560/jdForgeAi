
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.health import router as health_router
from app.api.routes.jobs import router as job_router
from app.api.routes.resumes import router as resume_router
from app.auth.routes import router as auth_router

app = FastAPI(title="JdForgeAi")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(job_router)
app.include_router(resume_router)




     

