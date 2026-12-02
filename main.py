"""What If Universe: six original AI scenes, timed speech, captions, upload."""
import argparse
import base64
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import textwrap
import time
from zoneinfo import ZoneInfo

import requests

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output'
LLM = '@cf/meta/llama-3.3-70b-instruct-fp8-fast'
IMAGE = '@cf/black-forest-labs/flux-1-schnell'
TTS = '@cf/deepgram/aura-2-en'
STYLE = ('Original stylized 3D animated film still, sculpted rounded geometry, '
         'cinematic teal and amber light, rich materials, dramatic depth, '
         'vertical composition, main subject in central 50 percent, '
         'no text, no logos, no watermark. ')


def require(name):
    value = os.environ.get(name, '').strip()
    if not value:
        raise RuntimeError(f'Missing {name}; add it in repository Actions secrets.')
    return value


def run(*args):
    subprocess.run([str(x) for x in args], check=True, stdout=subprocess.DEVNULL)


def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_format', '-show_streams',
        '-of', 'json', str(path)]))


def cf(model, payload, binary=False):
    url = f'https://api.cloudflare.com/client/v4/accounts/{require("CF_ACCOUNT_ID")}/ai/run/{model}'
    for attempt in range(3):
        try:
            r = requests.post(url, headers={'Authorization': 'Bearer ' + require('CF_API_TOKEN')},
                              json=payload, timeout=(15, 180))
        except requests.RequestException:
            if attempt == 2:
                raise RuntimeError('Cloudflare network failure; retry later.') from None
            time.sleep(3 * (attempt + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
        if not r.ok:
            raise RuntimeError(f'Cloudflare HTTP {r.status_code} for {model}; check quota, token and model availability.')
        if binary and 'json' not in r.headers.get('Content-Type', ''):
            return r.content
        body = r.json()
        if body.get('success') is False:
            raise RuntimeError('Cloudflare reported failure: ' + str(body.get('errors', []))[:350])
        result = body.get('result', body)
        if binary:
            if isinstance(result, dict) and result.get('audio'):
                return base64.b64decode(result['audio'])
            raise RuntimeError('Unexpected TTS response; expected audio bytes.')
        return result


def key(text):
    return re.sub(r'[^a-z0-9]', '', text.lower())


def validate_script(data, old_titles=()):
    if not isinstance(data, dict):
        raise ValueError('Expected JSON object')
    title = data.get('title', '')
    if not isinstance(title, str) or not 10 <= len(title) <= 85 or not title.lower().startswith('what if'):
        raise ValueError('Title must start What if and be 10–85 characters')
    if key(title) in {key(t) for t in old_titles}:
        raise ValueError('Repeated title')
    scenes = data.get('scenes', [])
    if not isinstance(scenes, list) or len(scenes) != 6:
        raise ValueError('Exactly six scenes required')
    for scene_index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError('Scene must be an object')
        lines = scene.get('lines', [])
        if not isinstance(lines, list) or len(lines) != 2:
            raise ValueError('Each scene needs two spoken lines')
        for line_index, line in enumerate(lines):
            if not isinstance(line, str) or not 8 <= len(line.split()) <= 14 or len(line) > 100:
                raise ValueError(f'Scene {scene_index + 1}, line {line_index + 1}: {line!r} needs 8–14 words and at most 100 characters')
            if any(c in line for c in '\n\r{}\\<>'):
                raise ValueError('Unsupported caption characters')
        if not isinstance(scene.get('visual'), str) or not 20 <= len(scene['visual']) <= 1000:
            raise ValueError('Scene requires a visual prompt')
    return data


def parse_script_response(raw):
    for _ in range(5):
        if isinstance(raw, str):
            raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw.strip())
            raw = json.loads(raw)
        elif isinstance(raw, dict):
            if 'title' in raw and 'scenes' in raw:
                return raw
            if 'response' in raw:
                raw = raw['response']
            elif raw.get('choices'):
                raw = raw['choices'][0]['message']['content']
            else:
                raise ValueError('AI response has no script content')
        else:
            raise ValueError('Unsupported AI response format')
    raise ValueError('AI response nesting too deep')


def generate_script(history, day):
    previous = [v['title'] for v in history.values() if 'title' in v]
    recent = previous[-100:]
    domains = ['everyday life', 'oceans', 'space', 'animals', 'cities', 'weather', 'time', 'plants']
    domain = domains[int(hashlib.sha256(day.encode()).hexdigest(), 16) % len(domains)]
    prompt = f'''Write a fresh English What-if micro-story for a general audience, dated {day}.
Focus today: {domain}. Create a surprising premise, hook, escalating consequences,
a twist and a final question. Explicitly frame impossible events as imagination.
No celebrities, franchises, copied stories, politics, graphic violence, medical advice,
or invented statistics presented as fact. Avoid real-world claims needing verification.
Never imitate a named studio. Do not repeat these earlier titles: {json.dumps(recent)}.
Return ONLY JSON: {{"title":"What if ...?","scenes":[{{"lines":["sentence one","sentence two"],"visual":"specific image description"}}]}}.
Exactly SIX scenes. Exactly TWO English narration sentences per scene.
Each sentence MUST be 8–14 words and at most 100 characters. Total 120–150 words.
Each visual describes the actual event in its scene, for a consistent 3D film style.
Start scene one with the what-if hook. Make scene six a memorable payoff and question.'''
    prompt += ('\nUse this example ONLY for structure and sentence length; invent a different premise '
               'and distinct visual for each scene. Do not copy its story or wording:\n'
               + (ROOT / 'fixture.json').read_text())
    error = ''
    for _ in range(3):
        raw = cf(LLM, {'messages': [{'role': 'system', 'content': 'You write original speculative fiction. Output valid JSON only.'},
                                  {'role': 'user', 'content': prompt + error}],
                       'max_tokens': 2200, 'temperature': 0.85})
        try:
            return validate_script(parse_script_response(raw), previous)
        except (ValueError, KeyError, TypeError) as e:
            print(f'Script validation: {e}', flush=True)
            error = ('\nRevise this previous draft, preserving valid lines: ' + json.dumps(raw)[:16000]
                     + '\nFix this validation error: ' + str(e)
                     + '\nCount the words in EVERY line before returning the complete corrected JSON.')
    raise RuntimeError('Script validation failed three times: ' + error[-500:])


class Ledger:
    """Persist before uploading. Ambiguous upload attempts require manual reconciliation."""
    def __init__(self):
        self.url = f'https://api.github.com/repos/{require("GITHUB_REPOSITORY")}/contents/state.json'
        self.headers = {'Authorization': 'Bearer ' + require('GITHUB_TOKEN'),
                        'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}
        self.branch = os.environ.get('STATE_BRANCH', 'main')
        self.sha = None
        r = requests.get(self.url, headers=self.headers, params={'ref': self.branch}, timeout=30)
        if r.status_code == 404:
            self.data = {}
        else:
            r.raise_for_status()
            value = r.json()
            self.sha = value['sha']
            self.data = json.loads(base64.b64decode(value['content']))

    def save(self):
        payload = {'message': 'Record Shorts publication state', 'branch': self.branch,
                   'content': base64.b64encode(json.dumps(self.data, indent=2).encode()).decode()}
        if self.sha:
            payload['sha'] = self.sha
        r = requests.put(self.url, headers=self.headers, json=payload, timeout=30)
        if not r.ok:
            raise RuntimeError(f'Could not persist upload ledger (GitHub HTTP {r.status_code}); stopping safely.')
        self.sha = r.json()['content']['sha']


def stamp(seconds):
    n = round(seconds * 1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'


def assemble(script, fixture=False, width=1080):
    OUT.mkdir(exist_ok=True)
    height = width * 16 // 9
    captions = []
    events = []
    for i, scene in enumerate(script['scenes']):
        picture = OUT / f'scene-{i}.jpg'
        if fixture:
            from PIL import Image, ImageDraw
            im = Image.new('RGB', (768, 1024), (15 + i * 8, 35, 65))
            ImageDraw.Draw(im).ellipse((130, 200, 650, 720), fill=(210, 150 + i * 9, 70))
            im.save(picture)
        else:
            image = cf(IMAGE, {'prompt': STYLE + scene['visual'], 'steps': 4})
            picture.write_bytes(base64.b64decode(image['image']))
        for j, line in enumerate(scene['lines']):
            n = i * 2 + j
            raw = OUT / f'voice-{n}.wav'
            if fixture:
                run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=frequency=300:duration=4.5', raw)
            else:
                raw.write_bytes(cf(TTS, {'text': line, 'speaker': 'luna', 'encoding': 'mp3'}, binary=True))
            duration = float(probe(raw)['format']['duration'])
            ratio = duration / 4.85
            if not 0.65 <= ratio <= 1.65:
                raise RuntimeError(f'Speech segment {n} is outside the natural pacing range; no upload.')
            run('ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
                f'atempo={ratio:.8f},apad,atrim=duration=5,asetpts=PTS-STARTPTS',
                '-ar', '48000', '-ac', '1', OUT / f'audio-{n}.wav')
            ass_text = r'\N'.join(textwrap.wrap(line, 28))
            start = stamp(n * 5).replace(',', '.')[:-1]
            end = stamp((n + 1) * 5).replace(',', '.')[:-1]
            events.append(f'Dialogue: 0,{start},{end},Default,,0,0,0,,{ass_text}')
            captions.append(f'{n+1}\n{stamp(n*5)} --> {stamp((n+1)*5)}\n' +
                            '\n'.join(textwrap.wrap(line, 32)) + '\n')
        # Compose at 2x output resolution before zoom to avoid jitter.
        vf = (f'scale={width*2}:{height*2}:force_original_aspect_ratio=increase,'
              f'crop={width*2}:{height*2},'
              f"zoompan=z='1+0.08*on/299':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
              f'd=300:s={width}x{height}:fps=30,setsar=1,format=yuv420p')
        run('ffmpeg', '-v', 'error', '-y', '-i', picture, '-vf', vf,
            '-frames:v', '300', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21',
            '-threads', '2', OUT / f'clip-{i}.mp4')
    header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,110,150,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    (OUT / 'captions.ass').write_text(header + '\n'.join(events) + '\n', encoding='utf-8')
    (OUT / 'captions.srt').write_text('\n'.join(captions), encoding='utf-8')
    (OUT / 'video.txt').write_text(''.join(f"file 'clip-{i}.mp4'\n" for i in range(6)))
    (OUT / 'audio.txt').write_text(''.join(f"file 'audio-{i}.wav'\n" for i in range(12)))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT / 'video.txt', '-c', 'copy', OUT / 'silent.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT / 'audio.txt', '-c:a', 'pcm_s16le', OUT / 'narration.wav')
    # Use a fixed relative filter filename, never interpolate AI text into shell/filter code.
    old = Path.cwd()
    try:
        os.chdir(OUT)
        run('ffmpeg', '-v', 'error', '-y', '-i', 'silent.mp4', '-i', 'narration.wav',
            '-vf', 'ass=captions.ass',
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-map', '0:v:0', '-map', '1:a:0',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-threads', '2',
            '-c:a', 'aac', '-b:a', '160k', '-t', '60', '-movflags', '+faststart', 'short.mp4')
    finally:
        os.chdir(old)
    info = probe(OUT / 'short.mp4')
    video = next(s for s in info['streams'] if s['codec_type'] == 'video')
    if abs(float(info['format']['duration']) - 60) > 0.10 or (video['width'], video['height']) != (width, height):
        raise RuntimeError('Final video duration or resolution check failed')
    if not any(s['codec_type'] == 'audio' for s in info['streams']):
        raise RuntimeError('Missing narration track')
    (OUT / 'validation.json').write_text(json.dumps({'duration': info['format']['duration'], 'width': width, 'height': height, 'captions': 12}, indent=2))
    return OUT / 'short.mp4'


def youtube_client():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    creds = Credentials(token=None, refresh_token=require('YT_REFRESH_TOKEN'),
                        token_uri='https://oauth2.googleapis.com/token',
                        client_id=require('YT_CLIENT_ID'), client_secret=require('YT_CLIENT_SECRET'))
    creds.refresh(Request())
    return build('youtube', 'v3', credentials=creds, cache_discovery=False)


def upload(client, video, script, day, privacy):
    from googleapiclient.http import MediaFileUpload
    body = {'snippet': {'title': script['title'] + ' #Shorts', 'categoryId': '24',
                         'defaultLanguage': 'en', 'defaultAudioLanguage': 'en',
                         'description': 'An original imagined what-if story. Speculative fiction, not a factual prediction.\n'
                                        'AI-generated illustrations and narration; animated camera movement.\n'
                                        f'Episode: {day}\n#WhatIf #Shorts #Animation',
                         'tags': ['what if', 'speculative fiction', '3D style', 'shorts']},
            'status': {'privacyStatus': privacy, 'selfDeclaredMadeForKids': False,
                       'containsSyntheticMedia': True}}
    req = client.videos().insert(part='snippet,status', body=body,
                                media_body=MediaFileUpload(str(video), mimetype='video/mp4', chunksize=8*1024*1024, resumable=True))
    response = None
    while response is None:
        _, response = req.next_chunk(num_retries=3)
    return response['id']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['preview', 'publish'], default='preview')
    parser.add_argument('--fixture', action='store_true', help='Offline assembly test; no AI or upload')
    parser.add_argument('--width', type=int, default=1080)
    args = parser.parse_args()
    if args.width not in (360, 720, 1080):
        parser.error('width must be 360, 720 or 1080')
    if args.fixture and args.mode == 'publish':
        parser.error('Fixtures cannot be published')
    day = dt.datetime.now(ZoneInfo('Asia/Singapore')).date().isoformat()
    ledger = None if args.fixture else Ledger()
    if ledger and ledger.data.get(day, {}).get('status') in ('uploaded', 'upload_pending'):
        if ledger.data[day]['status'] == 'uploaded':
            print('Already uploaded today; skipping.')
            return
        raise RuntimeError('Unresolved upload_pending entry: check YouTube Studio and reconcile state.json before retrying.')
    privacy = os.environ.get('YT_PRIVACY', 'public')
    if privacy not in ('public', 'unlisted', 'private'):
        raise RuntimeError('YT_PRIVACY must be public, unlisted or private')
    client = youtube_client() if args.mode == 'publish' else None
    script = json.loads((ROOT / 'fixture.json').read_text()) if args.fixture else generate_script(ledger.data, day)
    validate_script(script)
    OUT.mkdir(exist_ok=True)
    (OUT / 'script.json').write_text(json.dumps(script, indent=2), encoding='utf-8')
    video = assemble(script, args.fixture, args.width)
    if args.mode == 'publish':
        ledger.data[day] = {'status': 'upload_pending', 'title': script['title']}
        ledger.save()  # Never upload unless this commit succeeds.
        video_id = upload(client, video, script, day, privacy)
        receipt = {'video_id': video_id, 'url': f'https://youtu.be/{video_id}', 'date': day}
        (OUT / 'receipt.json').write_text(json.dumps(receipt, indent=2))
        ledger.data[day].update(status='uploaded', video_id=video_id)
        ledger.save()
        print('Uploaded: ' + receipt['url'])
        if os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
                f.write(f'Uploaded [{script["title"]}]({receipt["url"]})\n')
    else:
        print('Preview created; nothing uploaded.')


if __name__ == '__main__':
    main()
