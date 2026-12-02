"""Inicializacao da instalacao local, sem dados de demonstracao."""
import asyncio
import json
import os
from pathlib import Path
import sys

APP_DIR = Path(__file__).resolve().parents[1]
os.chdir(APP_DIR)
sys.path.insert(0, str(APP_DIR))
from database import engine, SessionLocal
from models import Base, Client
from services.admin_seed_service import seed_super_admin

Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if db.query(Client).first() is None:
        db.add(Client(name="Minha Empresa", is_active=True))
        db.commit()
asyncio.run(seed_super_admin())

# Segredos nunca sao enviados ao navegador. URLs seguem o endereco de acesso.
public_url = os.getenv("PUBLIC_URL", "").rstrip("/")
config = {
    "WEBHOOK_BASE_URL": public_url,
    "BARBERSHOP_MODE": os.getenv("BARBERSHOP_MODE", "false"),
}
script = "window._env_ = " + json.dumps(config, ensure_ascii=True) + ";\n"
script += "window._env_.API_URL = window.location.origin + '/api';\n"
script += "window._env_.WS_URL = window.location.origin.replace(/^http/, 'ws');\n"
(APP_DIR / "static/dist/env-config.js").write_text(script, encoding="utf-8")
os.execvp("uvicorn", ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"])
