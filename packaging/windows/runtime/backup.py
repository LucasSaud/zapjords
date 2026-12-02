"""Copia consistente do banco e dos arquivos; API e worker devem estar parados."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

app_dir = Path(__file__).resolve().parents[1]
destination = Path(os.getenv("BACKUP_DIRECTORY", "/backups")) / sys.argv[1]
destination.mkdir(parents=True, exist_ok=False)
subprocess.run([
    "pg_dump", "--dbname=" + os.environ["DATABASE_URL"],
    "--format=custom", "--no-owner", "--no-acl",
    "--file=" + str(destination / "banco.dump"),
], check=True)
with tarfile.open(destination / "arquivos.tar.gz", "w:gz") as archive:
    for relative in ("static/uploads", "var"):
        path = app_dir / relative
        if path.exists():
            archive.add(path, arcname=relative)
(destination / "conteudo.json").write_text(json.dumps({
    "formato": 1,
    "banco": "PostgreSQL 15",
    "arquivos": ["static/uploads", "var"],
    "fila_incluida": False,
}, indent=2), encoding="utf-8")
print("Banco e arquivos copiados. A configuracao sera copiada pelo Windows.")
