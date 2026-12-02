"""Run on Windows only. Secrets flow directly into GitHub Secrets via stdin."""
import getpass
import json
from pathlib import Path
import re
import subprocess
import time

from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parent


def call(*args, capture=False, input=None, check=True):
    return subprocess.run(list(args), cwd=ROOT, text=True, input=input,
                          capture_output=capture, check=check)


def secret(repo, name, value):
    call('gh', 'secret', 'set', name, '--repo', repo, input=value)


def run_workflow(repo, mode):
    call('gh', 'workflow', 'run', 'daily.yml', '--repo', repo, '-f', f'mode={mode}')
    # On this newly created repository, deployment launches one run at a time.
    for _ in range(20):
        time.sleep(3)
        runs = json.loads(call('gh', 'run', 'list', '--repo', repo, '--workflow', 'daily.yml',
                              '--event', 'workflow_dispatch', '--limit', '5',
                              '--json', 'databaseId,status,createdAt', capture=True).stdout)
        if runs:
            runs.sort(key=lambda r: (r['createdAt'], r['databaseId']), reverse=True)
            return call('gh', 'run', 'watch', str(runs[0]['databaseId']), '--repo', repo, '--exit-status', check=False).returncode == 0
    raise RuntimeError('Workflow dispatch not visible yet. Check GitHub Actions manually.')


def main():
    print('What If Universe — Windows deployment')
    print('This creates a PUBLIC code repository and uploads PUBLIC YouTube videos.')
    print('API credentials are stored only in GitHub Actions secrets. Do not paste them into chat.')
    if call('gh', 'auth', 'status', capture=True, check=False).returncode:
        call('gh', 'auth', 'login', '--hostname', 'github.com', '--git-protocol', 'https', '--web', '--scopes', 'workflow')
    call('gh', 'auth', 'setup-git')
    owner = json.loads(call('gh', 'api', 'user', capture=True).stdout)['login']
    name = input('New repository name [what-if-universe]: ').strip() or 'what-if-universe'
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', name):
        raise RuntimeError('Invalid repository name')
    repo = f'{owner}/{name}'
    if call('gh', 'repo', 'view', repo, capture=True, check=False).returncode == 0:
        raise RuntimeError(f'{repo} already exists. Nothing overwritten. Use another name or continue setup manually in README.')
    account = input('Cloudflare Account ID: ').strip()
    cf_token = getpass.getpass('Cloudflare Workers AI API token (hidden): ').strip()
    if not account or not cf_token:
        raise RuntimeError('Both Cloudflare values are required')
    credentials_path = Path(input('Full path to downloaded Google Desktop OAuth JSON (paste without quotes): ').strip().strip('"'))
    config = json.loads(credentials_path.read_text())
    if 'installed' not in config:
        raise RuntimeError('Create a Desktop app OAuth client, not a Web application client.')
    print('Opening Google sign-in. Select the Google account and YouTube channel you want to publish to.')
    flow = InstalledAppFlow.from_client_config(config, ['https://www.googleapis.com/auth/youtube.upload'])
    creds = flow.run_local_server(host='localhost', port=0, open_browser=True, access_type='offline', prompt='consent', timeout_seconds=300)
    if not creds.refresh_token:
        raise RuntimeError('Google did not issue a refresh token; repeat authorization with consent.')
    if (ROOT / '.git').exists():
        raise RuntimeError('This folder already contains a Git repository. Extract a clean copy or use manual continuation.')
    call('git', 'init', '-b', 'main')
    call('git', 'config', 'user.name', owner)
    call('git', 'config', 'user.email', f'{owner}@users.noreply.github.com')
    # Explicit whitelist prevents accidentally adding downloaded credentials.
    call('git', 'add', 'main.py', 'requirements.txt', '.gitignore', '.github', 'state.json',
         'README.md', 'authorize_existing.py', 'setup_windows.ps1', 'deploy_windows.py', 'fixture.json', 'test_pipeline.py', 'SOURCES.md')
    call('git', 'commit', '-m', 'Build original daily What-if Shorts pipeline')
    call('gh', 'repo', 'create', repo, '--public', '--source', '.', '--remote', 'origin', '--push')
    for k, v in {'CF_ACCOUNT_ID': account, 'CF_API_TOKEN': cf_token,
                 'YT_CLIENT_ID': config['installed']['client_id'],
                 'YT_CLIENT_SECRET': config['installed']['client_secret'],
                 'YT_REFRESH_TOKEN': creds.refresh_token}.items():
        secret(repo, k, v)
    call('gh', 'variable', 'set', 'YT_PRIVACY', '--repo', repo, '--body', 'public')
    # A full preview tests cloud services and rendering before first publication.
    print('Running first cloud preview. This can take several minutes.')
    if not run_workflow(repo, 'preview'):
        raise RuntimeError(f'Preview failed. Daily publishing remains disabled. Review https://github.com/{repo}/actions')
    # The preview and publish each consume quota. For first setup, enable schedule;
    # do not generate the same episode twice immediately and risk the free daily cap.
    call('gh', 'variable', 'set', 'ENABLE_DAILY', '--repo', repo, '--body', 'true')
    print(f'Preview succeeded. Daily public publishing enabled: https://github.com/{repo}/actions')
    print('Next scheduled run: approximately 7:17 PM Singapore. You may close this computer.')
    print('To publish sooner, use Actions > Daily What If Short > Run workflow > publish.')


if __name__ == '__main__':
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        print(f'Setup stopped: {exc}')
        raise SystemExit(1)
