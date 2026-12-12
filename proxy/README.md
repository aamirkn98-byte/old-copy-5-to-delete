# Ghar Saathi AI proxy (Gemini)

Lets mentors use the AI agent in the MVP without entering a key. The Gemini key stays in a Cloudflare Worker secret.

## Deploy (about 10 minutes, run by the key's owner)

```bash
cd proxy
npx wrangler login                          # opens the browser; free Cloudflare account
npx wrangler kv namespace create LIMITS     # copy the printed id into wrangler.toml
npx wrangler secret put GEMINI_API_KEY      # paste the Gemini key when asked (from aistudio.google.com/apikey)
npx wrangler deploy                         # prints https://ghar-saathi-ai.<account>.workers.dev
```

Then put that URL in `mvp/config.js` (`PROXY_URL`), run `python build_site.py` and push.

## Model

Default: `gemini-3.5-flash-lite` (stable, on the free tier). To change it, add to `wrangler.toml`:

```toml
[vars]
GEMINI_MODEL = "gemini-4-hydrogen"
```

## Limits

- Only the MVP's origin is allowed (edit `ALLOWED_ORIGINS` if the site moves).
- 2,048 output tokens per reply, 30 requests per IP per hour, 600 per day.
- To switch it off: `npx wrangler delete`, or clear `PROXY_URL`.
