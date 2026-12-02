"""Gera a entrega Windows por lista permitida, sem copiar o checkout inteiro."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'packaging' / 'windows'
BACKEND_ROOT_FILES = (
    '__init__.py', 'main.py', 'database.py', 'config_loader.py', 'schemas.py',
    'chatwoot_client.py', 'rabbitmq_client.py',
    'storage.py', 'utils.py', 'websocket_manager.py', 'worker.py',
)
BACKEND_DIRS = ('core', 'models', 'routers', 'schemas_domain', 'services')
FORBIDDEN = re.compile(r'github|gitlab|ghcr\.io|zapjords|/Users/lucas/|/home/[^/]+/', re.I)
HELP_PAGE = '''import React from 'react';
export default function GuiaLocal() {
  return <main className="p-8 max-w-4xl mx-auto space-y-5 text-gray-800 dark:text-gray-100">
    <h1 className="text-2xl font-bold">Guia da instalação local</h1>
    <p>Os manuais em português estão na pasta guias, ao lado dos arquivos de instalação.</p>
    <p><b>01-INSTALACAO-WINDOWS.md:</b> preparar o Windows, instalar, iniciar e solucionar erros.</p>
    <p><b>02-META-E-WEBHOOK.md:</b> obter os dados da sua conta Meta, conectar o WhatsApp e testar o recebimento.</p>
    <p><b>03-COMO-USAR.md:</b> contatos, atendimento, templates, campanhas, funis e integração por planilha com AppBarber.</p>
    <p><b>04-BACKUP-E-MANUTENCAO.md:</b> proteger os dados, restaurar em outro computador e aplicar atualizações.</p>
    <p>Comece pelo README.md da pasta de instalação. Use suas próprias contas e credenciais.</p>
  </main>;
}
'''


def replace_exact(path, old, new):
    content = path.read_text(encoding='utf-8-sig')
    if old not in content:
        raise RuntimeError(f'Trecho esperado ausente em {path.name}')
    path.write_text(content.replace(old, new), encoding='utf-8')


def stage_backend(destination):
    backend = destination / 'backend'
    backend.mkdir()
    for name in BACKEND_ROOT_FILES:
        shutil.copyfile(ROOT / 'backend' / name, backend / name)
    for directory in BACKEND_DIRS:
        for source in (ROOT / 'backend' / directory).rglob('*.py'):
            if any(part.startswith('.') or part.startswith('test') or part == '__pycache__' for part in source.relative_to(ROOT / 'backend').parts):
                continue
            target = backend / source.relative_to(ROOT / 'backend')
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    lock = TEMPLATES / 'requirements-runtime.txt'
    if not lock.is_file():
        raise RuntimeError('Lock de dependencias de execucao ausente.')
    shutil.copyfile(lock, backend / 'requirements.txt')
    # O armazenamento local precisa devolver a URL da propria instalacao.
    replace_exact(backend / 'storage.py',
        '        filename = os.path.basename(filename_or_path)\n',
        '        filename = os.path.basename(filename_or_path)\n'
        '        if not self.s3_client:\n'
        '            base = os.getenv("PUBLIC_URL", "").rstrip("/") or "http://localhost:8000"\n'
        '            return f"{base}/static/uploads/{filename}"\n')
    replace_exact(backend / 'services/bussola_invite_service.py',
        'os.getenv("BUSSOLA_API_URL", "https://api.bussolaastrologica.com.br")',
        'os.getenv("BUSSOLA_API_URL", "")')
    # Nao depender de criptografia nao decodificada ao verificar webhooks por cliente.
    replace_exact(backend / 'routers/webhooks_inbound/meta.py',
        '            meta_secret = cfg.value',
        '            from core.encryption import decrypt_token\n            meta_secret = decrypt_token(cfg.value)')
    for path in backend.rglob('*.py'):
        content = path.read_text(encoding='utf-8-sig')
        content = content.replace('Aryaraj Alves Fernandes', 'Cliente Exemplo').replace('Olá, Aryaraj!', 'Olá, Cliente!')
        path.write_text(content, encoding='utf-8')
    return backend


def build_frontend(temp, backend):
    frontend = temp / 'frontend'
    frontend.mkdir()
    shutil.copytree(ROOT / 'frontend/src', frontend / 'src', ignore=shutil.ignore_patterns('*.test.*', '__tests__', 'setupTests.js'))
    for name in ('package.json', 'index.html', 'postcss.config.js', 'tailwind.config.js'):
        shutil.copyfile(ROOT / 'frontend' / name, frontend / name)
    # Usa dependencias locais somente para compilar; o link nunca entra na entrega.
    (frontend / 'node_modules').symlink_to(ROOT / 'frontend/node_modules', target_is_directory=True)
    (frontend / 'public').mkdir()
    for name in ('login_hero.webp', 'vite.svg'):
        shutil.copyfile(ROOT / 'frontend/public' / name, frontend / 'public' / name)
    (frontend / 'public/env-config.js').write_text('window._env_ = {};\n')
    for name in ('TutorialPage.jsx', 'PublicTutorial.jsx'):
        (frontend / 'src/pages' / name).write_text(HELP_PAGE, encoding='utf-8')
    replace_exact(frontend / 'src/pages/ChatConversations/exportPipelineHelper.js',
        "    const baseUrls = [\n        'https://backendagente.aryaraj.shop',\n        'http://localhost:8002'\n    ];",
        '    const baseUrls = []; // Integracao externa exige configuracao propria.')
    for path in (frontend / 'src').rglob('*'):
        if path.suffix not in ('.js', '.jsx'):
            continue
        content = path.read_text(encoding='utf-8-sig')
        content = content.replace('Aryaraj Alves Fernandes', 'Cliente Exemplo').replace('Aryaraj Fernandes', 'Sua Empresa').replace('Aryaraj F.', 'Sua Empresa').replace('Olá, Aryaraj!', 'Olá, Cliente!')
        path.write_text(content, encoding='utf-8')
    replace_exact(frontend / 'index.html', '<html lang="en">', '<html lang="pt-BR">')
    config = '''import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'node:fs';
export default defineConfig({
  plugins: [react(), {name: 'licencas', generateBundle() {
    const modules = [...this.getModuleIds()].filter(id => id.includes('/node_modules/'));
    fs.writeFileSync('modulos-utilizados.json', JSON.stringify(modules));
  }}],
  build: {sourcemap: false},
});
'''
    (frontend / 'vite.config.js').write_text(config)
    build = subprocess.run(['node', str(ROOT / 'frontend/node_modules/vite/bin/vite.js'), 'build'], cwd=frontend, capture_output=True, text=True)
    if build.returncode:
        raise RuntimeError(build.stdout + build.stderr)
    print('Interface compilada com sucesso.')
    shutil.copytree(frontend / 'dist', backend / 'static/dist')
    # Retem avisos legais dos modulos efetivamente incorporados.
    packages = set()
    for module in json.loads((frontend / 'modulos-utilizados.json').read_text()):
        p = Path(module.split('?')[0]).parent
        while p != p.parent:
            if (p / 'package.json').is_file():
                packages.add(p)
                break
            p = p.parent
    notices = ['AVISOS E LICENCAS DE COMPONENTES DE TERCEIROS\n']
    for package in sorted(packages):
        info = json.loads((package / 'package.json').read_text())
        licenses = sorted(p for p in package.iterdir() if p.is_file() and p.name.lower().startswith(('license', 'licence', 'copying', 'notice')))
        notices.append(f"\n{'=' * 60}\n{info.get('name', package.name)} {info.get('version', '')}\n")
        for license_file in licenses:
            license_text = license_file.read_text(errors='replace')
            # Retira apenas links de navegacao; preserva textos legais e copyrights.
            license_text = re.sub(r'https?://(?:www\.)?github\.com/[^\s<>\)]+', '[endereco de desenvolvimento omitido]', license_text)
            notices.append(license_text + '\n')
        if not licenses:
            notices.append('Licenca declarada: ' + str(info.get('license', 'Consultar fornecedor')) + '\n')
    (backend.parent / 'LICENCAS-TERCEIROS.txt').write_text('\n'.join(notices), encoding='utf-8')


def audit(destination):
    errors = []
    allowed_hidden = {'.env.example', '.dockerignore'}
    paths = list(destination.rglob('*'))
    for path in paths:
        relative = path.relative_to(destination)
        if path.is_symlink():
            errors.append(f'Link simbolico: {relative}')
        if any(part.startswith('.') and part not in allowed_hidden for part in relative.parts):
            errors.append(f'Arquivo oculto nao permitido: {relative}')
        if any(part in {'node_modules', '__pycache__', 'tests', 'logs', 'backups', 'var', 'uploads'} for part in relative.parts):
            errors.append(f'Diretorio nao permitido: {relative}')
        if path.is_file():
            data = path.read_bytes()
            if path.suffix == '.py':
                ast.parse(data, filename=str(relative))
            if path.suffix.lower() not in ('.webp', '.png', '.jpg', '.ico', '.woff', '.woff2'):
                text = data.decode('utf-8-sig')
                if FORBIDDEN.search(text):
                    errors.append(f'Referencia proibida: {relative}')
                if re.search(r'gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_|sk-proj-[A-Za-z0-9_-]{20,}|(?<![A-Za-z0-9])EAA[A-Za-z0-9]{45,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY', text):
                    errors.append(f'Possivel credencial: {relative}')
    if errors:
        raise RuntimeError('\n'.join(errors))
    files = sorted(p for p in paths if p.is_file())
    manifest = [{'arquivo': p.relative_to(destination).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
    (destination / 'integridade.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return len(files) + 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage-only', action='store_true')
    args = parser.parse_args()
    output = ROOT / 'entrega'
    output.mkdir(exist_ok=True)
    stage = output / 'ZapVoice-Windows'
    if stage.exists():
        shutil.rmtree(stage)
    shutil.copytree(TEMPLATES, stage, ignore=shutil.ignore_patterns('requirements-runtime.txt'))
    for index, (label, action) in enumerate((('INSTALAR', 'instalar'), ('INICIAR', 'iniciar'), ('PARAR', 'parar'), ('STATUS', 'status'), ('BACKUP', 'backup'), ('RESTAURAR', 'restaurar')), 1):
        text = f'@echo off\nsetlocal\ncd /d "%~dp0"\npowershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0gerenciar.ps1" -Acao {action}\nset "resultado=%ERRORLEVEL%"\necho.\npause\nexit /b %resultado%\n'
        (stage / f'{index:02d}-{label}.cmd').write_bytes(text.replace('\n', '\r\n').encode('ascii'))
    ps = stage / 'gerenciar.ps1'
    ps.write_bytes(b'\xef\xbb\xbf' + ps.read_text().replace('\n', '\r\n').encode('utf-8'))
    backend = stage_backend(stage)
    with tempfile.TemporaryDirectory(prefix='zapvoice-pacote-') as work:
        build_frontend(Path(work), backend)
    count = audit(stage)
    if args.stage_only:
        print(f'Pacote preparado e auditado: {count} arquivos.')
        return
    archive = output / 'ZapVoice-Windows.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                z.write(path, arcname=f'ZapVoice-Windows/{path.relative_to(stage).as_posix()}')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.infolist()) == count
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    (output / 'ZapVoice-Windows.zip.sha256').write_text(f'{checksum}  ZapVoice-Windows.zip\n')
    print(f'ZIP criado e auditado: {count} arquivos, {archive.stat().st_size:,} bytes.')
    print(f'SHA-256: {checksum}')


if __name__ == '__main__':
    main()
