"""Teste isolado da entrega com PostgreSQL local, sem chamadas de envio externo.

Uso: python scripts/verify_windows_package.py --postgres-bin /caminho/postgresql/bin
O banco temporario e iniciado somente em socket local e encerrado ao terminar.
"""
import argparse
import asyncio
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import shutil
import subprocess
import sys
import tarfile
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--postgres-bin', type=Path, required=True)
args = parser.parse_args()
package = ROOT / 'entrega/ZapVoice-Windows'
work = Path(tempfile.mkdtemp(prefix='zapvoice-validacao-'))
pgdata = work / 'db'
socket = work / 'socket'
socket.mkdir()
pg_started = False


def command(parts, **kwargs):
    completed = subprocess.run(parts, capture_output=True, text=True, **kwargs)
    if completed.returncode:
        raise RuntimeError(completed.stdout + completed.stderr)
    return completed


def ok(message):
    print('OK:', message, flush=True)


try:
    command([str(args.postgres_bin / 'initdb'), '-D', str(pgdata), '-A', 'trust', '-U', 'zapvoice', '--no-locale', '-E', 'UTF8'])
    command([str(args.postgres_bin / 'pg_ctl'), '-D', str(pgdata), '-l', str(work / 'postgres.log'), '-o', f'-k {socket} -h "" -p 57492', '-w', 'start'])
    pg_started = True
    import psycopg2
    db = psycopg2.connect(dbname='postgres', user='zapvoice', host=str(socket), port=57492)
    db.autocommit = True
    with db.cursor() as cursor:
        cursor.execute('CREATE DATABASE zapvoice')
        cursor.execute('CREATE DATABASE zapvoice_restaurado')
    db.close()
    app_dir = work / 'app'
    shutil.copytree(package / 'backend', app_dir)
    shutil.copytree(package / 'runtime', app_dir / 'runtime')
    env = dict(
        DATABASE_URL=f'postgresql://zapvoice@/zapvoice?host={socket}&port=57492',
        SECRET_KEY=secrets.token_hex(32), PASSWORD_PEPPER=secrets.token_hex(32),
        SUPER_ADMIN_EMAIL='teste@example.com', SUPER_ADMIN_PASSWORD=secrets.token_hex(20),
        WHATSAPP_VERIFY_TOKEN=secrets.token_hex(24), META_APP_SECRET=secrets.token_hex(16),
        PUBLIC_URL='https://validacao.example', ENABLE_SCHEDULER='false',
        SIMULATE_MESSAGING='true', WHATSAPP_DEMO_MODE='true', TESTING='true',
        BACKUP_DIRECTORY=str(work / 'backups'),
    )
    os.environ.update(env)
    os.environ['PATH'] = str(args.postgres_bin) + os.pathsep + os.environ['PATH']
    with patch('os.execvp', side_effect=SystemExit(0)):
        try:
            runpy.run_path(str(app_dir / 'runtime/start.py'), run_name='__main__')
        except SystemExit as result:
            assert result.code == 0
    ok('Inicializacao real em PostgreSQL: tabelas, empresa e administrador')

    from main import app
    from database import SessionLocal
    import models
    from rabbitmq_client import rabbitmq
    from fastapi.testclient import TestClient
    async def no_network(*unused_args, **unused_kwargs):
        return True
    rabbitmq.publish = no_network
    rabbitmq.publish_event = no_network
    app.router.on_startup.clear()
    app.router.on_shutdown.clear()
    with SessionLocal() as session:
        company = session.query(models.Client).one()
        company_id = company.id
    with TestClient(app, base_url='http://localhost:8000') as client:
        response = client.get('/')
        assert response.status_code == 200 and '<html' in response.text
        assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', response.text)
        assert assets
        for asset in assets:
            assert client.get(asset).status_code == 200
        config = client.get('/env-config.js')
        assert config.status_code == 200
        for name in ('SECRET_KEY', 'PASSWORD_PEPPER', 'SUPER_ADMIN_PASSWORD', 'META_APP_SECRET'):
            assert env[name] not in config.text
        ok('Pagina, assets e configuracao publica sem segredos')
        assert client.get('/api/auth/me').status_code == 401
        response = client.post('/api/auth/token', data={'username': env['SUPER_ADMIN_EMAIL'], 'password': env['SUPER_ADMIN_PASSWORD']})
        assert response.status_code == 200, response.text
        headers = {'Authorization': 'Bearer ' + response.json()['access_token'], 'X-Client-ID': str(company_id)}
        assert client.get('/api/auth/me', headers=headers).status_code == 200
        assert client.get('/api/clients/', headers=headers).status_code == 200
        assert client.get('/api/settings/', headers=headers).status_code == 200
        ok('Login, protecao de acesso, empresa e configuracoes')
        challenge = client.get('/api/meta', params={'hub.mode': 'subscribe', 'hub.verify_token': env['WHATSAPP_VERIFY_TOKEN'], 'hub.challenge': '98765'})
        assert challenge.status_code == 200 and challenge.text == '98765'
        assert client.get('/api/meta', params={'hub.mode': 'subscribe', 'hub.verify_token': 'incorreto', 'hub.challenge': '98765'}).status_code == 403
        payload = json.dumps({'object': 'whatsapp_business_account', 'entry': []}).encode()
        signature = 'sha256=' + hmac.new(env['META_APP_SECRET'].encode(), payload, hashlib.sha256).hexdigest()
        response = client.post('/api/meta', content=payload, headers={'X-Hub-Signature-256': signature, 'Content-Type': 'application/json'})
        assert response.status_code == 200, response.text
        response = client.post('/api/meta', content=json.dumps({'object': 'whatsapp_business_account', 'entry': [], 'nonce': 'invalid'}), headers={'X-Hub-Signature-256': 'sha256=invalid', 'Content-Type': 'application/json'})
        assert response.status_code == 403, response.text
        ok('Verificacao Meta e assinatura HMAC, com fila substituida por simulacao')
        from storage import StorageClient
        storage = StorageClient()
        url = storage.upload_file(io.BytesIO(b'arquivo de teste'), 'validacao.txt', 'text/plain')
        assert url == env['PUBLIC_URL'] + '/static/uploads/validacao.txt', url
        assert client.get('/static/uploads/validacao.txt').content == b'arquivo de teste'
        assert client.get('/static/imports/privado.csv').status_code == 404
        ok('Armazenamento local, URL publica e protecao dos arquivos privados')

    (app_dir / 'var/imports').mkdir(parents=True, exist_ok=True)
    (app_dir / 'var/imports/privado.csv').write_text('nome,telefone\nCliente,5500000000000\n')
    backup_name = '20261123-120000-abcdef'
    command([sys.executable, str(app_dir / 'runtime/backup.py'), backup_name])
    restore_dir = work / 'restaurado'
    shutil.copytree(package / 'runtime', restore_dir / 'runtime')
    restore_env = os.environ.copy()
    restore_env['DATABASE_URL'] = env['DATABASE_URL'].replace('/zapvoice?', '/zapvoice_restaurado?')
    command([sys.executable, str(restore_dir / 'runtime/restore.py'), backup_name], env=restore_env)
    restored = psycopg2.connect(dbname='zapvoice_restaurado', user='zapvoice', host=str(socket), port=57492)
    with restored.cursor() as cursor:
        cursor.execute('SELECT email FROM users')
        assert (env['SUPER_ADMIN_EMAIL'],) in cursor.fetchall()
    restored.close()
    assert (restore_dir / 'static/uploads/validacao.txt').read_bytes() == b'arquivo de teste'
    assert (restore_dir / 'var/imports/privado.csv').exists()
    ok('Backup e restauracao reais de PostgreSQL, anexos e importacoes')

    # O restaurador deve recusar caminhos que escapem das pastas de dados.
    invalid_name = '20261123-120001-abcdef'
    invalid = work / 'backups' / invalid_name
    invalid.mkdir()
    (invalid / 'conteudo.json').write_text('{"formato":1}')
    with tarfile.open(invalid / 'arquivos.tar.gz', 'w:gz') as archive:
        entry = tarfile.TarInfo('../../fora.txt')
        entry.size = 1
        archive.addfile(entry, io.BytesIO(b'x'))
    rejected = subprocess.run([sys.executable, str(restore_dir / 'runtime/restore.py'), invalid_name], env=restore_env, capture_output=True, text=True)
    assert rejected.returncode != 0 and 'Caminho inesperado' in rejected.stderr
    ok('Backup com caminho indevido recusado antes de restaurar o banco')

    import yaml
    compose = yaml.safe_load((package / 'compose.yaml').read_text())
    assert set(compose['services']) == {'api', 'worker', 'db', 'rabbit', 'tunnel'}
    assert compose['services']['api']['ports'] == ['127.0.0.1:8000:8000']
    assert all('ports' not in compose['services'][key] for key in ('db','rabbit'))
    assert compose['services']['worker']['depends_on']['api']['condition'] == 'service_healthy'
    for manifest in json.loads((package / 'integridade.json').read_text()):
        p = package / manifest['arquivo']
        assert hashlib.sha256(p.read_bytes()).hexdigest() == manifest['sha256'], str(p)
    ok('Estrutura Compose, isolamento de portas e hashes dos arquivos')
finally:
    if pg_started:
        subprocess.run([str(args.postgres_bin / 'pg_ctl'), '-D', str(pgdata), '-m', 'fast', '-w', 'stop'], capture_output=True)
    print('Dados de verificacao em:', work)
