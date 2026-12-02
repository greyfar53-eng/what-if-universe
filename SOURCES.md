# Official documentation checked 2 December 2026

- Cloudflare free allowance and per-model pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Llama 3.3 70B request format: https://developers.cloudflare.com/workers-ai/models/llama-3.3-70b-instruct-fp8-fast/
- FLUX image response format: https://developers.cloudflare.com/workers-ai/models/flux-1-schnell/
- Aura 2 speech format and voice names: https://developers.cloudflare.com/workers-ai/models/aura-2-en/
- GitHub Actions billing: https://docs.github.com/en/actions/concepts/billing-and-usage
- Schedule delay/inactivity rules: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- Google OAuth refresh-token expiration: https://developers.google.com/identity/protocols/oauth2
- YouTube upload guide: https://developers.google.com/youtube/data/guides/uploading_a_video
- YouTube upload fields: https://developers.google.com/youtube/data/reference/rest/v3/videos/insert

At the checked date, Google's current upload guide says an API compliance audit is not required solely to upload public/unlisted videos. Older tutorials may still say new API projects are locked to private. Channel restrictions and OAuth consent requirements remain separate. Follow current Google guidance if this changes.

Cloudflare's pricing includes 10,000 free Neurons/day. A typical 120–150 word narration (roughly 800–1,000 characters) uses around 2,200–2,730 Neurons with Aura 2, plus images and LLM usage. These are estimates, not a measured run or a guaranteed daily bill. The Free plan stops requests when exhausted rather than automatically buying more usage.
