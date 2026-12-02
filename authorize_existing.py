"""Renew YouTube credentials without recreating the repository."""
import json
from pathlib import Path
import subprocess
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

if len(sys.argv) != 2:
    raise SystemExit('Usage: python authorize_existing.py OWNER/REPO')
repo = sys.argv[1]
subprocess.run(['gh', 'repo', 'view', repo], check=True)
path = Path(input('Path to your Google Desktop OAuth JSON: ').strip().strip('"'))
config = json.loads(path.read_text())
if 'installed' not in config:
    raise SystemExit('Expected Desktop app credentials')
flow = InstalledAppFlow.from_client_config(config, ['https://www.googleapis.com/auth/youtube.upload'])
creds = flow.run_local_server(host='localhost', port=0, open_browser=True, access_type='offline', prompt='consent', timeout_seconds=300)
if not creds.refresh_token:
    raise SystemExit('No refresh token received')
for name, value in {'YT_CLIENT_ID': config['installed']['client_id'],
                    'YT_CLIENT_SECRET': config['installed']['client_secret'],
                    'YT_REFRESH_TOKEN': creds.refresh_token}.items():
    subprocess.run(['gh', 'secret', 'set', name, '--repo', repo], input=value, text=True, check=True)
print('YouTube credentials updated. Run a preview or publish workflow from GitHub Actions.')
