"""Restauracao em volumes novos, validada pelo inicializador Windows."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile

name = sys.argv[1]
if not re.fullmatch(r"\d{8}-\d{6}-[a-f0-9]{6}", name):
    raise ValueError("Nome de backup invalido")
app_dir = Path(__file__).resolve().parents[1]
source = Path(os.getenv("BACKUP_DIRECTORY", "/backups")) / name
metadata = json.loads((source / "conteudo.json").read_text(encoding="utf-8"))
if metadata.get("formato") != 1:
    raise ValueError("Formato de backup nao suportado")
with tarfile.open(source / "arquivos.tar.gz", "r:gz") as archive:
    members = archive.getmembers()
    for member in members:
        if member.issym() or member.islnk() or not (member.isfile() or member.isdir()):
            raise ValueError("Tipo de arquivo nao permitido no backup")
        target = (app_dir / member.name).resolve()
        if not any(target == root or root in target.parents for root in (app_dir / 'static/uploads', app_dir / 'var')):
            raise ValueError("Caminho inesperado no backup")
    subprocess.run([
        "pg_restore", "--dbname=" + os.environ["DATABASE_URL"],
        "--no-owner", "--no-acl", "--exit-on-error", "--single-transaction",
        str(source / "banco.dump"),
    ], check=True)
    archive.extractall(app_dir, members=members, filter="data")
print("Banco e arquivos restaurados.")
