# LinkedIn regional redirect

Asia (Cloudflare continent code AS): https://www.linkedin.com/in/arvillagracia/

All other continents or unknown geolocation: https://www.linkedin.com/in/reyvillagracia/

The worker returns an uncached temporary redirect. It does not read or save raw IP addresses, use cookies, or create visitor logs in code. Cloudflare processes IP-derived location metadata; review its platform logging and privacy settings before deployment. VPNs and IP geolocation can affect accuracy.

## Deployment
1. Create a Worker in your Cloudflare account named linkedin-redirect.
2. Copy the contents of worker.mjs into its module editor and deploy.
3. Copy the actual HTTPS workers.dev URL from the dashboard.
4. Test from Asia and non-Asia networks. Do not use a guessed endpoint.
5. Replace the LinkedIn links in index.html and classic.html with the verified Worker URL. Label the link as a regional LinkedIn profile and retain explicit direct profile choices. No CV links should be restored.

Until step 5, the live website retains the existing direct LinkedIn links.

## Local test
Run node --test test.mjs from this directory (Node 20+).
