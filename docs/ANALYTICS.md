# Website analytics

Cloudflare Web Analytics was added on December 11, 2026 at the owner's request, using the same public site tag as the owner's other GitHub Pages projects. The tag is a public website identifier; no Cloudflare account password or API credential is stored in this repository.

`site/assets/analytics.js` loads the official Cloudflare module only for HTTPS visits to `kyttmacmanus.github.io/usgrids-2020-atlas/` and its eight existing HTML entry points. The module receives only its public site tag and `spa:false`. Atlas filters, map selections, query strings and fragment navigation retain their existing behavior; this integration adds no custom click events, visitor identifiers, cookies or browser-storage writes of its own. Provider collection and processing are described in [Cloudflare's documentation](https://developers.cloudflare.com/web-analytics/about/) and [FAQ](https://developers.cloudflare.com/web-analytics/faq/).

Collection is skipped for local previews, other hostnames and projects, automated browsers, an explicit `analytics=off` query, Do Not Track and Global Privacy Control. Other query parameters, including map-selection and cache keys, do not disable legitimate visits. The local loader remains harmless if the external module is blocked or unavailable. Only pages containing this project's loader are instrumented; the code does not install tracking on other repositories.

The shared Cloudflare dashboard can be filtered by page path `/usgrids-2020-atlas/`. Its current aggregate service supplies visits, page views, referrers, country/device information and performance metrics; it does not provide custom interaction events or a historical visitor record from before installation. No claim is made that query strings can never be transmitted in provider requests merely because Cloudflare does not log them.

## Verification

`python tools/verify_analytics.py` checks the eight page tags, the one allowed SDK URL, host/project guards and absence of extra client storage or explicit telemetry requests. The existing `python tools/verify_site.py` invokes this check alongside all scientific locks, map hashes, class values, counts and editorial checks. `python tools/verify_analytics.py --refresh-manifest` updates only the eight HTML entries and this loader in the deployment manifest; it does not bless changes to scientific assets.

`python tools/qa_analytics.py` exercises all entry points, valid map queries, local/foreign-project exclusion, automated visits, privacy preferences, duplicate inclusion and a blocked SDK. All HTTP requests are intercepted, and the SDK is stubbed or blocked. No test beacon is sent to Cloudflare. Its generated report belongs in ignored `qa/`.

The existing manual Pages workflow, repository approval variable and environment rules are unchanged. The owner's current instruction authorizes this analytics-only revision to the already-public atlas; it authorizes no scientific release, Dataverse deposit, data-license decision or bypass of an additional approval gate.
