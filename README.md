# What If Universe — Windows setup

An original English What-if Shorts pipeline: one 60-second vertical video per day, six AI illustrations in a 3D animation style, camera motion, AI narration, synchronized sentence captions, FFmpeg assembly and automatic YouTube upload.

**Status (2 December 2026):** Live and enabled. The complete pipeline generated and uploaded [the first Short](https://www.youtube.com/shorts/q33Xy-gNB2Q). [Run 8 passed](https://github.com/greyfar53-eng/what-if-universe/actions/runs/46919541336) in 3m 33s. `ENABLE_DAILY=true` is saved. Scheduled generation starts at approximately **7:17 PM Singapore time daily**, with the next scheduled run on 3 December 2026. Your Windows computer can be switched off. Credentials are encrypted in GitHub Actions secrets; Google uses Personal mode. Six unit tests and offline assembly checks also passed.

**Visual scope:** These are AI-generated 3D-style still images animated with camera movement. This is not rigged character animation or generative image-to-video. Character consistency across scenes is not guaranteed. The model writes fresh scripts and checks earlier titles; global originality and factual accuracy cannot be guaranteed. Stories are explicitly speculative fiction.

## 1. Prepare two accounts in your browser

### Cloudflare: free AI generation

1. Sign in at https://dash.cloudflare.com/ and use the Workers Free plan. No domain is needed.
2. Find your **Account ID** in the account dashboard / Workers & Pages overview. This is not a Zone ID.
3. Open your profile → API Tokens → Create Token. Use the **Workers AI** token template if available, or create a custom token with **Account → Workers AI → Read** (inference permission), scoped to your account.
4. Copy the token somewhere private temporarily. The installer asks for it with hidden input. It does not need DNS, billing or zone permissions.
5. If Cloudflare prompts you to accept model terms, do that in the Workers AI dashboard. Do not upgrade to a paid plan for this project.

The selected models are Llama 3.3 70B, FLUX.1 schnell and Deepgram Aura 2 English. The normal daily workload is estimated to fit within Cloudflare's 10,000 free Neurons/day, but other projects, retries and provider changes affect usage. Free-plan exhaustion stops generation; there is no paid fallback. Preview runs also consume the allowance. Cloudflare resets usage at 00:00 UTC (8 AM Singapore).

### Google: permission to upload to your YouTube channel

1. Make sure your intended YouTube channel exists at https://www.youtube.com/ .
2. For an app used only by the Google account that creates it, open https://console.cloud.google.com/auth/overview/personal and create a **Personal mode** project. Personal mode does not have the Testing-mode seven-day token expiry. Existing External projects cannot be converted to Personal mode.
3. Enable **YouTube Data API v3** in that project. No paid billing plan is needed for this setup.
4. For the Windows helper below, create a **Desktop app** OAuth client and download its JSON. Keep it private; never commit it to the repository.
5. Authorize the same Google account that created the Personal mode project. Make sure its YouTube channel already exists.

For this deployed repository, authorization was completed in the browser using a **Web application** client with the exact redirect URI `https://developers.google.com/oauthplayground`. In Google's OAuth Playground, enable **Use your own OAuth credentials**, choose Offline access, request only `https://www.googleapis.com/auth/youtube.upload`, and exchange the authorization code for tokens. Store the client ID, client secret and refresh token only in GitHub Actions secrets. Do not pass a Web client JSON to the Desktop-only Windows helper.

The active project is `inlaid-subset-516515-p3` (Personal mode). The channel is [What If Universe](https://www.youtube.com/@WhatIfUniverseDaily53). The earlier External/Testing project is not used by the active workflow credentials. Personal mode avoids the seven-day testing limit, but revoked permissions and account changes can still invalidate credentials.

## 2. Run the Windows installer

1. Download and extract `what-if-universe-windows.zip`. Do not run it inside the ZIP viewer.
2. Open the extracted `what-if-shorts` folder. Click its address bar, type `powershell`, and press Enter.
3. Paste this command:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup_windows.ps1
```

This bypass is for this process only; it does not permanently change PowerShell execution policy. The script installs Git, GitHub CLI and Python using Windows Package Manager if needed. Installation may display normal Windows permission prompts. If asked to reopen PowerShell, do that and run the same command again.

The installer will:

1. Sign you into GitHub in your browser if needed.
2. Ask for a new repository name, default `what-if-universe`.
3. Ask for your Cloudflare Account ID and token.
4. Ask for the full path to the Google Desktop OAuth JSON you downloaded.
5. Open Google sign-in for your selected YouTube channel.
6. Create a **public** repository with the project's code, and store five credentials in GitHub Actions secrets.
7. Run a full cloud preview that does **not** upload to YouTube.
8. If the preview succeeds, enable automatic **public** publishing at approximately **7:17 PM Singapore time daily**. Your computer may then be switched off.

The preview is available in GitHub → your repository → Actions → Daily What If Short → latest run → Artifacts. Preview files expire after one day to keep storage low. A second immediate run uses additional AI quota, so the installer lets the daily schedule create the first upload. To publish sooner, choose **Run workflow → mode: publish** when enough quota remains.

The repository is public to use free standard GitHub-hosted runners. Its code, episode title ledger and uploaded video IDs are public. Credentials are stored in repository secrets, not in source files. Preview artifacts are subject to GitHub repository access rules. Never commit credentials manually.

## 3. What runs each day

| Stage | Implementation |
| --- | --- |
| Script | Fresh speculative story with six scenes, hook, consequences and payoff |
| Images | Six FLUX illustrations with a consistent 3D-style prompt |
| Voice | Twelve short Aura 2 speech segments, English Luna voice |
| Timing | Each spoken segment is adjusted to 4.85 seconds plus a short tail |
| Captions | Twelve sentence-level captions aligned to their audio segments |
| Assembly | 1080 × 1920 H.264/AAC MP4, 30 fps, 60 seconds |
| Checks | Script length/schema, pacing, dimensions, duration, audio presence |
| Upload | YouTube resumable upload, synthetic-media disclosure, English metadata |
| History | Date, title, upload state and video ID committed to state.json |

If speech requires an extreme tempo adjustment, the run stops rather than upload badly paced audio. There is no background music or third-party footage. Captions are burned into the video; an SRT file is also produced. They are sentence-timed, not karaoke word highlighting.

The intended audience is general viewers, not content directed at children. The upload sets `selfDeclaredMadeForKids=false`; change this if you change the content into child-directed programming.

## Daily settings

In GitHub → repository → Settings → Secrets and variables → Actions → **Variables**:

| Variable | Value |
| --- | --- |
| ENABLE_DAILY | `true` enables daily publishing; `false` pauses it |
| YT_PRIVACY | `public`, `unlisted` or `private`; default public |

The workflow cron `17 11 * * *` means 11:17 UTC / 7:17 PM Singapore. It starts generation then; the upload happens after rendering. GitHub can delay or miss scheduled jobs, so one upload per day is a target, not an uptime guarantee. There is no automatic backlog catch-up. Public-repository schedules can be disabled after 60 days without repository activity; successful publication ledger commits are real project activity, but check GitHub if the schedule stops. Enable failure notifications in your GitHub notification settings.

Both preview and publish check today's ledger. A completed upload causes later runs on the same Singapore date to skip. An ambiguous upload stops reruns until you reconcile it. Do not run multiple copies of this project against the same channel if you require one video per day across the whole channel.

## If setup partially completes

The installer never overwrites an existing repository. If it created your repository but failed later, do not start over with another repository unless you intend a separate pipeline. Finish the existing repository using its Settings and Actions pages.

Five repository **Secrets** are required:

| Name | Source |
| --- | --- |
| CF_ACCOUNT_ID | Cloudflare account dashboard |
| CF_API_TOKEN | Cloudflare Workers AI token |
| YT_CLIENT_ID | Client ID from the active Google OAuth client |
| YT_CLIENT_SECRET | Client secret from that same OAuth client |
| YT_REFRESH_TOKEN | Google authorization using that same OAuth client |

To repeat Google authorization and save only its credentials to an existing repository, run this from the extracted folder (replace YOURNAME/REPO):

```powershell
.\.venv\Scripts\python.exe authorize_existing.py YOURNAME/REPO
```

For other secrets, use `gh secret set CF_API_TOKEN --repo YOURNAME/REPO` and paste at the hidden prompt, or use the repository Settings page. Do not put secrets in command arguments, screenshots or workflow YAML.

Then run a **preview** from Actions. When it succeeds, set `ENABLE_DAILY=true` and `YT_PRIVACY=public`. If the Actions tab has no workflow, ensure `.github/workflows/daily.yml` exists on the default branch. Repository rules must allow the workflow to update `state.json`; if they prohibit that, publishing stops before uploading.

## Troubleshooting

- **Cloudflare 401/403:** verify Account ID and the token's Workers AI permissions. Accept model terms if required.
- **Cloudflare 429/quota:** wait for reset; avoid repeated previews. Never enable paid billing just to work around a failed run.
- **Model unavailable:** check SOURCES.md and update the model constant to an available compatible model. No free service can guarantee that a model stays available forever.
- **Google invalid_grant:** reauthorize using `authorize_existing.py`; use the same active OAuth client and account. Personal mode has no seven-day Testing expiry, but revoked access and account policy changes can invalidate refresh tokens. The deployed Web client uses the browser OAuth flow described above.
- **Upload limit or account restriction:** resolve it in YouTube Studio/Google. The code does not bypass account limits.
- **state.json says upload_pending:** check YouTube Studio for the matching episode title/date and the run's `receipt.json`. If uploaded, edit that date's entry to `"status": "uploaded"` and add `"video_id": "..."`. Only if you confirm no upload exists, remove that date's entry, then rerun. This avoids duplicate uploads after a timeout. Future dates are not blocked by an old pending entry.
- **GitHub 403 saving state:** allow Actions contents-write permissions and check branch protection. A blocked pre-upload write prevents the upload.
- **Preview succeeded but no upload:** the installer intentionally waits for the next daily schedule. Check ENABLE_DAILY and the current Singapore time.
- **PowerShell cannot find gh/git/py after installation:** close PowerShell, reopen it in this folder and run the setup command again.
- **No winget:** install Python 3.12, Git and GitHub CLI from their official sites, then rerun setup. No local FFmpeg installation is needed for cloud deployment.

## Tests and limits

The included unit tests cover duplicate-title detection, caption validation, timing boundaries, failed ledger persistence and ambiguous-upload blocking. Offline FFmpeg smoke testing uses generated geometric fixtures and a tone instead of API calls; it verifies assembly, not AI image or voice quality. The fixtures cannot be published through the command-line interface.

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_pipeline.py
```

A local video test also needs FFmpeg and a compatible font installed; cloud deployment installs them automatically:

```powershell
.\.venv\Scripts\python.exe main.py --fixture --width 360
```

Cloudflare text inference has been tested live. Google authorization has been completed with an owner-only Personal mode client. Live generation and assembly have passed; see the status above for the upload test result. The Windows installer has not been run on the user’s PC. Free-tier limits, service availability and YouTube monetization eligibility are not guaranteed. AI scripting is not a substitute for factual review if you change this fictional niche into science education or news.
