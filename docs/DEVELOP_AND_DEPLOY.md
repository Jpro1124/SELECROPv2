# Develop locally while Render serves a tested demo

## 2026-12-04 — Provisional comparison on Render

The Render demo uses the existing draft mode and Render's automatic `RENDER=true` environment variable to load the pinned `models/provisional/mati-render-v1/` bundle at startup. The deployment build installs the pinned inference dependencies from `requirements-render.txt` and verifies the model, report and GIS assets. The bundled Ube Random Forest and evaluation match the local versions. Cacao and Robusta coffee show their provisional factor checks with classifier availability indicated on each result. Production activation still requires validated assets.

Release this update through the normal `main` deployment. Keep the existing build and start commands. After the deployment is live, select a point inside Mati and open **View land conditions**. The profile should offer **Compare crops** and the comparison should open the report for the deployed bundle. Public comparison survives reconstruction of Render's local SQLite registry after a restart.

## 2026-11-12 - Current organization and commands

Source/test files are organized as described in FOLDER_GUIDE.md. Run `python -m unittest discover -s tests -v` and `node --test tests/frontend/frontend.test.cjs` from the root. Deployment inventory recursively includes nested selecrop Python modules. The optional --check-index gate requires the operator to stage all relocated/new files and resolve any pre-existing tracked ignore matches; this refactor does not stage or unstage files. Historical repository-state descriptions below record the earlier deployment preparation rather than a live account/hosting audit. Restart a running Flask process after loading the reorganized code.


This guide uses your existing project, a private GitHub repository and one free Render web service. `main` is the hosted demo; `development` is your ongoing work. The hosted URL stays the same as tested updates are released.

The deployment uses `render.yaml`, `requirements-render.txt`, `.python-version`, `.github/workflows/checks.yml`, `scripts/check_deployment.py` and the deployment exclusions in `.gitignore`.

## 1. Check the current project

Open this folder in VS Code and open its PowerShell terminal. Your repository is currently on `main` with staged files, no commits and no GitHub remote.

Run:

```powershell
.\.venv\Scripts\python.exe -m scripts.check_deployment
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check static/js/assessment.js
node --check static/js/navigation.js
node --test tests/frontend/frontend.test.cjs
```

The deployment preflight must verify 110 source checksums, 111 required files including SHA256SUMS.txt, and approximately 22.90 MiB of required data. Never omit checksum-listed files merely because some are supporting records rather than active factors.

Run the app locally with `start.ps1` and check the assessment page. Locally, comparison availability follows your registry's selected provisional bundle. Missing shared factors produce Insufficient data.

## 2. Refresh staging for the first commit

The project already has archives and temporary manuscript files staged. New `.gitignore` rules do not remove already-staged files.

In VS Code Source Control:

1. Open the menu beside **Staged Changes** and choose **Unstage All Changes**. Files remain on your computer.
2. Open the **Changes** menu and choose **Stage All Changes**. This applies the current ignore rules and includes the new deployment/CI files.
3. Review the staged list. It should include the app, tests, deployment files and complete checksum-listed active release. It should exclude `.venv`, `instance`, `tmp`, the manuscript, the original outer ZIP, the unlisted nested release ZIP and duplicate `.geojson.json` aliases. Keep the canonical `.geojson` files and the checksum-listed previous-documentation ZIP.
4. Run the commands below before committing:

```powershell
git ls-files -ci --exclude-standard
.\.venv\Scripts\python.exe -m scripts.check_deployment --check-index
```

The first command should print nothing. The second should report `git_index: ready`. The helper only reads files and Git; it does not stage or unstage anything.

## 3. Create the initial GitHub version

1. In Source Control, enter a message such as `Prepare SELECROP research demo` and click **Commit**.
2. Click **Publish Branch** / **Publish to GitHub**.
3. Sign in to your GitHub account when asked and choose a **private repository**, for example `selecrop`.
4. Open the repository on GitHub. Confirm `.github/workflows/checks.yml`, `render.yaml`, the code and active dataset are present.
5. Open the repository's **Actions** tab. Wait for **SELECROP checks** on `main` to succeed before creating the Render service.

If Git requests your name/email, configure your own Git identity. No deployment key or Render deploy hook is required for this workflow.

The GitHub job installs the Render dependency set on Linux, validates the deployment files and data, and runs backend/GIS and frontend tests. Historical-kit tests are intentionally optional when the ignored historical binary sources are absent; the actual updated-release integration tests still run. Windows checks do not prove Linux deployment compatibility, so the first GitHub run is an important gate.

## 4. Create the Render demo

1. Sign in to Render using your account.
2. Select **New > Blueprint** and connect the GitHub repository. Grant access to this repository.
3. Select `main` and use the root `render.yaml` file.
4. Review the proposed service before deploying. It should create exactly one **Free** Python web service named `selecrop-demo`, in Singapore, with no paid disks or databases.
5. Start the Blueprint deployment and watch the build/deploy logs.

The prepared settings are:

| Setting | Value |
| --- | --- |
| Runtime | Python |
| Branch | main |
| Plan | Free |
| Python | 3.14.3 |
| Auto-deploy | After CI Checks Pass |
| Build | `pip install -r requirements-render.txt && python -m scripts.check_deployment` |
| Start | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 180` |
| Health check | `/api/layers` |
| ASSESSMENT_MODE | `draft` |

`draft` uses real raster extraction and exposes the provisional comparison when the configured bundle is available. Gunicorn supplies the Linux web server. Keep using `start.ps1` locally on Windows.

The single worker limits duplicated GIS memory and keeps the existing in-process search throttling/display lock together. The worker timeout allows startup and slow requests but is not a performance guarantee. Actual Render memory use must still be observed.

Once Render reports Live, open its generated HTTPS URL followed by `/assess`.

## 5. Verify the first hosted version

Check:

- `/api/layers` returns a release and six available factors, not an empty collection.
- `/api/boundary` loads; the rainfall overlay appears inside the city outline.
- The legend starts enabled, can be hidden and remains independent of the overlay.
- Select a point inside Mati; the profile shows actual factors and provenance.
- Compare crops opens a provisional comparison with the selected Ube classifier and evaluation report.
- Outside points are rejected; missing shared factors remain insufficient for all crops.
- The layout works on your desktop and phone. Test place search separately because it uses an external provider.

Compare the hosted environmental release with your local intended release. The health check is lightweight layer metadata; these manual checks establish the full UI/extraction behavior. If the service reports out-of-memory or build failures, fix that before considering the hosted demo verified.

## 6. Create the development branch

After the initial `main` commit has been published, run:

```powershell
git switch -c development
```

In VS Code, click **Publish Branch** to publish this new branch to the same repository. Render remains linked to `main`; pushes to `development` run checks without updating the hosted demo.

## 7. Daily development cycle

1. Check that VS Code's bottom-left branch label says `development`.
2. Make changes locally and run `start.ps1` to try them.
3. Run relevant tests and update project documentation. Before releasing, run the full commands from step 1 and the preflight.
4. Stage only the intended changes, commit with a clear message and push `development`.
5. In GitHub **Actions**, wait for the checks to pass. An ordinary local file save does not update GitHub or Render.

You can continue editing locally while users use the last deployed `main` version.

## 8. Release a tested update

1. On GitHub, open a pull request with **base: main** and **compare: development**.
2. Review the changed files and test results. Merge only when you intend to update the public demo and checks pass. Keep the `development` branch for the next cycle.
3. GitHub runs the checks on the new `main` commit. Render's **After CI Checks Pass** setting then triggers its deploy.
4. Open Render **Deploys**, wait for Live and repeat the relevant hosted checks at the same URL.
5. Synchronize your local branches after the GitHub merge:

```powershell
git switch main
git pull --ff-only
git switch development
git merge main
git push
```

If Git reports a conflict, stop and resolve it before continuing. Do not replace the project with a downloaded ZIP to synchronize branches.

## 9. Update raster data, criteria and models deliberately

Code changes and operational data activation are different actions.

- Keep every released source directory immutable. Add a dated/versioned directory for a genuinely new raster package instead of overwriting old originals.
- Validate the new package, update the default manifest setting deliberately, and update actual reference/audit tests to the new release. The deployment preflight shares that same default manifest setting.
- For a fresh free Render instance, the app creates its database and imports the selected bundled manifest. Existing local databases retain their registered release until explicitly imported/activated through the trusted CLI.
- If durable storage is added later, deploys will not automatically replace its active release; plan the import/activation and database migration separately.
- Criteria currently remain draft dataset references. Importing them does not generate a training dataset or train/activate a model. Model publishing needs its own validated workflow once those features exist.
- Never use public guest selections or mock fixtures as research training records.

## 10. Know what synchronizes

| Item | How it reaches Render |
| --- | --- |
| Python, templates, CSS, JavaScript, dependency/config files | Commit/push, checks, then deployment of main |
| Versioned bundled raster assets | Include the validated files in Git and deploy; handle active-release selection explicitly |
| Local SQLite rows, local backups and cache | Not synchronized through this workflow |
| Future records created by hosted users/admins | Require durable database/storage design; they do not flow back into Git |

Free Render filesystem changes are ephemeral. A restart/redeploy can rebuild the current read-only environmental registry/cache from bundled sources, but this is not persistence for accounts, saved assessments or future admin edits. Keep those future features disabled until durable storage is ready. Do not commit SQLite files with workstation-specific absolute paths.

## 11. Diagnose or recover

- A failed GitHub check prevents an automatic main deploy. Read the failed Actions job before trying another release.
- A failed Render build/start generally leaves the previous successful deploy serving. Inspect Render's build/runtime logs and the deployed commit.
- For a bad live version, use Render's Deploys controls to restore a previous successful version, then correct the code in Git. If you deploy a specific older commit, Render may disable automatic deploys; check that setting before the next release.
- Do not edit app files directly on Render expecting those changes to return to your computer. Apply the fix in the GitHub-backed local workflow.
- Free services sleep after inactivity, so the first visit may take about a minute. This is separate from the manuscript's request-performance evaluation.

## Sources

- [Render Flask deployment](https://render.com/docs/deploy-flask)
- [Render automatic deployments and CI gates](https://render.com/docs/deploys)
- [Render Blueprint specification](https://render.com/docs/blueprint-spec)
- [Render Python version configuration](https://render.com/docs/python-version)
- [Render free-service limitations](https://render.com/docs/free)

The guide and files were prepared locally. GitHub account setup, actual Linux CI execution, Render provisioning, public deployment and cloud memory/browser checks are not reported as completed.
