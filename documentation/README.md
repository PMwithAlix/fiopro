# Fiopro Product Experience Atlas

A static, evidence-first product documentation workspace built from the repository snapshot.

## Run locally

From the repository root:

```powershell
python -m http.server 8000
```

Open http://localhost:8000/documentation/

Do not open the page as a `file://` URL: the application loads structured data with `fetch()`.

## Structure

- `index.html` — application shell
- `assets/css/atlas.css` — RTL responsive design system, including persistent mobile primary navigation, drawer navigation and compact-screen layouts
- `assets/js/atlas.js` — navigation, search, journey explorer, filters and workshop interactions
- `data/atlas.json` — route inventory, journeys, UX hypotheses, backlog and source index
- `SOURCE_COVERAGE.md` — source inventory coverage and limitations
- `QA_REPORT.md` — validation status and outstanding manual checks

## Evidence policy

Direct code evidence means a route, label, validation rule, state branch or test is explicitly present in the repository. Analytical interpretation is a reasoned description derived from code. Hypothesis means a potential usability issue requiring validation. Unknown / not documented is used when the snapshot does not support a claim.

The snapshot has no dedicated screen-capture folder or research report set. The atlas does not fabricate screenshots, page visuals, conversion outcomes, issue frequency or severity scores.

## Workshop persistence

Decision notes, questions and action items are stored in this browser's `localStorage`. This is device/browser-local persistence only; it does not synchronize between collaborators. Use the JSON export to share notes.

## GitHub Pages

A Pages workflow is included at `.github/workflows/documentation-pages.yml`. After merging to `main`, configure repository Settings → Pages → Build and deployment → Source = GitHub Actions. The workflow publishes only `documentation/` and leaves the original research and `site/` mirror untouched.

## Scope notes

This is a route and code-derived experience atlas, not a claim of complete visual or live-production verification. Permission-dependent navigation, server-driven states, payment outcomes, responsive rendering and accessibility need browser/API validation against the deployed Fiopro version.
