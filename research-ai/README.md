# Research assistant deployment

This separate Worker uses the Workers AI binding and public knowledge.json only. No private files or credentials are bundled. Deploy with Cloudflare account authorization, set budget controls in the Cloudflare dashboard, and verify the actual workers.dev URL before changing assistant-config.json. Do not expose secrets in the repository. The existing regional LinkedIn Worker is not modified.

GitHub: add Actions secrets CLOUDFLARE_API_TOKEN (Workers edit permissions for the intended account) and CLOUDFLARE_ACCOUNT_ID. Run Deploy research assistant manually. The workflow deploys only this Worker; it does not overwrite the existing LinkedIn Worker. Copy the confirmed URL to assistant-config.json as endpoint (without trailing slash). Test GET /health and POST /chat with Origin: https://villagraciaa.github.io. Then verify browser chat and fallback. The per-IP limit is not a global spending cap; use a Cloudflare AI Gateway budget or account billing controls before making the service publicly available. API requests send the question and recent conversation to Cloudflare Workers AI; do not submit personal information. No persistent conversation storage is implemented. Retrieval is lexical, not vector search. No full texts or abstracts are supplied.

Rebuild knowledge.json when public source records change. Review source content, model outputs, citation accuracy and privacy before enabling. The model can still make mistakes.

Model migration: Gemma 4 26B A4B replaces the deprecated Llama 3.1 8B FP8. Deployment now also runs on Worker source changes and includes a live inference test. Public errors expose only sanitized stage and recognized error code.
