# What If Universe — Windows setup

An original English What-if Shorts pipeline: one 60-second vertical video per day, six AI illustrations in a 3D animation style, camera motion, AI narration, synchronized sentence captions, FFmpeg assembly and automatic YouTube upload.

**Status:** Deployed to greyfar53-eng/what-if-universe with Cloudflare credentials stored in GitHub Actions secrets. Six unit tests pass; offline assembly produced a 60.000-second 1080 × 1920 video. Live generation is being validated. YouTube credentials are not connected, no video has been uploaded, and daily publishing remains disabled.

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
2. Go to https://console.cloud.google.com/ and create a project named **What If Universe**.
3. Open **APIs & Services → Library**, search **YouTube Data API v3**, and enable it.
4. Open **Google Auth Platform** (older interface: OAuth consent screen). Fill in the app name, your support email and developer contact email. Choose **External** for a personal Google account.
5. Under **Audience**, add your own Google account as a test user if the project is in Testing.
6. Under **Data Access**, add `https://www.googleapis.com/auth/youtube.upload` if the interface requests scopes.
7. For continuous use, change the app publishing status to **In production** before authorizing. Testing-mode refresh tokens for this scope expire after seven days. Personal-use/unverified-app warnings may still appear; proceed only for the app you just created. If Google requires verification or restricts your account, follow its process; this code cannot bypass it.
8. Under **Clients → Create client**, choose **Desktop app**, name it **Windows Shorts Setup**, and download the JSON credentials file to your Downloads folder.
9. Keep that JSON private. Do not upload it to GitHub or send it in chat.

The setup helper opens a local loopback callback in your browser and obtains a refresh token using Google's installed-app OAuth flow. Select the correct channel during consent, especially if you manage several channels. No OAuth Playground or third-party token generator is needed.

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
| YT_CLIENT_ID | `installed.client_id` from your Google JSON |
| YT_CLIENT_SECRET | `installed.client_secret` from your Google JSON |
| YT_REFRESH_TOKEN | Google authorization through the local helper |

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
- **Google invalid_grant:** reauthorize using `authorize_existing.py`; verify the OAuth app is In production. Revoked access and account policy changes can invalidate refresh tokens even in production.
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

Cloudflare text inference has been tested live. Google Cloud Console returned a 403 in the setup browser, so Google consent and channel uploading are still untested. The Windows installer has not been run on the user’s PC. Free-tier limits, service availability and YouTube monetization eligibility are not guaranteed. AI scripting is not a substitute for factual review if you change this fictional niche into science education or news.
