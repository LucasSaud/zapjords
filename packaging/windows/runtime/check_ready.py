"""Verifica pagina, banco e administrador antes de liberar o worker."""
import os
import sys
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database import SessionLocal
from models import User, Client

with urllib.request.urlopen("http://127.0.0.1:8000/", timeout=5) as response:
    assert response.status == 200 and b"<html" in response.read().lower()
with SessionLocal() as db:
    assert db.query(User).filter(User.email == os.environ["SUPER_ADMIN_EMAIL"]).first()
    assert db.query(Client).first()
