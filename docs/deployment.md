# Single-service web deployment

Updated November 28, 2026. **Status: implemented and tested locally; no cloud deployment or public URL has been verified yet.** The target is one Vercel Hobby project containing the frontend, Python API and all four preserved inference models. The original local Gradio demo remains available.

## Hosting choice

The existing application needs native PyTorch, Transformers and scikit-learn plus approximately 289 MiB of inference artifacts. Cloudflare Workers Free provides 128 MB memory and 10 ms CPU per request, so it is unsuitable for this unchanged Python inference stack. This does not rule out a different browser-only or externally hosted design; those are not the selected architecture. [Cloudflare limits](https://developers.cloudflare.com/workers/platform/limits/).

Vercel supports FastAPI as a single Python function. Its current Large Functions beta permits bundles up to 5 GB on eligible Fluid Compute projects. Hobby has a 2 GB memory ceiling and a 300-second function-duration ceiling; this deployment requests 120 seconds. Standard Python bundles have a 500 MB limit, so the large-function option matters for the native dependencies. New projects are eligible by default; existing projects may need the project environment variable `VERCEL_SUPPORT_LARGE_FUNCTIONS=1`. These provider limits were checked on November 28, 2026 and are not a guarantee that an untested account/build will succeed. [Function limits](https://vercel.com/docs/functions/limitations), [FastAPI deployment](https://vercel.com/docs/frameworks/backend/fastapi).

Hobby is intended for personal, noncommercial use and has usage allowances. A small course demonstration is the intended workload; unlimited service and uptime are not promised. Confirm the actual project's Hobby plan and beta eligibility before publishing. No paid upgrade is configured or authorized by these files. [Hobby plan](https://vercel.com/docs/plans/hobby).

## Request path and storage

```mermaid
flowchart LR
    B[Visitor browser] -->|HTTPS: page and assets| V[Vercel: one FastAPI application]
    B -->|POST /api/analyze| V
    V --> S[Preserved DemoService and model adapters]
    S --> M[Four models bundled inside the deployment]
    S -->|Score, threshold, identity and escaped evidence| V
    V -->|JSON result| B
```

The frontend is a responsive HTML/CSS/JavaScript page. It calls a same-origin JSON API; no cross-provider frontend/backend configuration is needed. There is no database, mailbox connector, paid inference API, background worker, external queue or persistent submission store. Training and research evaluation stay offline. A deployment's read-only filesystem holds model artifacts; submitted text exists temporarily in request/working memory.

The provider terminates HTTPS and handles infrastructure metadata/logs. The page therefore says that text is sent to the hosting server, rather than claiming that a visitor's email stays on their own computer. Use invented or public nonsensitive examples. Clear resets the visible form and result; it does not promise secure memory erasure.

| Route | Behavior |
| --- | --- |
| `GET /` | Frontend, with same-origin assets and no external fonts/scripts |
| `GET /assets/app.css`, `GET /assets/app.js` | Exactly the two allowlisted browser assets |
| `GET /api/models` | Four fixed model choices and character limit |
| `GET /api/health` | Process health; explicitly does not claim model readiness |
| `POST /api/analyze` | JSON subject/body/model; same validation, score, threshold and explanations as the existing demo |

The API rejects invalid input with 422, non-JSON content with 415, bodies above 262,144 bytes with 413 and cross-origin browser calls with 403. It accepts one inference at a time per process and returns 429 with Retry-After when busy. This is **not** an account-wide rate limiter across Vercel instances. There is no server-side email cache, fitting endpoint, upload route or route exposing model/manifest files. Prediction responses have `Cache-Control: no-store`; errors redact input and exception details. CSP restricts page resources to this origin. These controls do not replace a provider-wide abuse policy or production authentication.

## Prepare the upload

The deployment has a separate locked [Python environment](../deploy/vercel/pyproject.toml), [lock file](../deploy/vercel/uv.lock), [entrypoint](../deploy/vercel/app.py) and [configuration](../deploy/vercel/vercel.json). The research `pyproject.toml`, `uv.lock`, original inference code, saved models and thresholds are unchanged.

From the repository with its existing local model artifacts:

```sh
uv run --frozen --extra pretrained --extra demo python scripts/prepare_vercel.py --output dist/vercel-ready
```

The [packager](../scripts/prepare_vercel.py) refuses an existing destination and restricts outputs to a new directory under `dist`. Choose another name for a subsequent package. It checks existing inference code and required model artifacts against the final freeze. The package version was already bumped to 0.9.0 after that freeze; its metadata file is checked against the current Git commit instead. New hosting files and copied artifacts receive a deployment manifest with exact byte counts and digests.

Only the three locally trained model artifacts, fixed selection references, one aggregate pretrained validation report, source/runtime resources and deployment configuration are uploaded. Raw/processed email datasets, experimental prediction files, unrelated models, training reports, credentials, student IDs and submission documents are omitted. A fresh Git checkout alone does not contain the trained weights; restore the reviewed local artifacts before packaging. Do not deploy the whole research workspace or upload this model-containing package to the public Git repository.

The checked source upload is about 39.3 MB, below Vercel Hobby's 100 MB CLI source limit. The 263.4 MB public pretrained model is fetched **during the cloud build** from its pinned Hugging Face revision and checked against the original digests. It then lives in the same Vercel function as the other models. That build-time download is a source dependency, not a second hosted application or a runtime inference API. [CLI source limits](https://vercel.com/docs/limits), [build step](../deploy/vercel/build_models.py).

Do not run `build_models.py` inside the directory you plan to upload: adding that model locally would exceed the Hobby upload limit. For local build verification, use a separate staging copy. The checked local build used `dist/vercel`; the clean upload is generated separately as `dist/vercel-ready`.

## Publishing steps still to perform

These account-dependent steps have **not** been executed. They require an authenticated Vercel account and confirmation of the selected project's free plan:

1. Install/run the Vercel CLI and sign in: `npx vercel@latest login`.
2. From the repository, deploy the prepared directory to a preview: `npx vercel@latest --cwd dist/vercel-ready`. Select a personal Hobby project and FastAPI; the build script is already defined in the deployment pyproject.
3. Confirm Fluid Compute/Large Functions availability. For an older project, set `VERCEL_SUPPORT_LARGE_FUNCTIONS=1` in its project environment and redeploy. Do not accept a paid upgrade as a workaround without a separate decision.
4. Inspect the build result, native Linux dependencies, final function bundle size, cold-start time and memory. Open the preview and analyze an invented message with every model. A successful `/api/health` alone is insufficient.
5. Once the preview passes, publish with `npx vercel@latest --prod --cwd dist/vercel-ready`, confirm the production URL works for an unauthenticated visitor and put that verified URL in the submission links. Preview protection may require the owner to sign in; it is not the public submission link.

No model weights or thresholds should be altered to make a hosting test pass. A Linux/cloud smoke test may differ slightly numerically from Windows; validate decisions and investigate material differences without tuning on the final reserve. If the free account does not support the required large bundle or memory, report that limitation before changing provider or reducing model coverage.

## Executed checks

- The complete 372-test suite passed using the same pytest entrypoint as GitHub CI, including 15 HTTP tests and three packaging tests for private-file exclusion, changed-artifact rejection and destination preservation.
- A real local staged build downloaded and verified the pinned public model. The package excludes research email and preserves required original artifact hashes.
- Twelve real HTTP comparisons (three invented fixtures per model) matched the original local service exactly for scores, decisions, thresholds, model identity, token/truncation reports and evidence. This is compatibility evidence, not a new model-quality result.
- Desktop/mobile browser checks covered four choices, real inference, clear, length errors, absent horizontal overflow, no JavaScript errors and no external requests. [Recorded checks](reports/hosting-checks.json).
- Cloud deployment, Vercel Linux runtime, cloud memory/cold starts, account quotas and a public URL remain unverified. No account credentials were found in the standard local Vercel CLI locations; no remote project was created.

![Actual staged web frontend with an invented message](../assets/hosting-desktop.png)
