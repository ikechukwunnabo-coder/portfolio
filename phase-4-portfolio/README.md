# Phase 4 — Portfolio Presentation

Turning the portfolio projects into a hireable personal brand.

This phase contains the reusable copy and assets you need to publish and present the work.
Everything is written to be edited — replace placeholders, tighten to your voice, and keep the
numbers accurate to the source projects.

---

## Contents

| File | Purpose |
|---|---|
| `docs/CASE_STUDY_PHASE1.md` | One-page retail case study (problem → approach → result → impact) |
| `docs/CASE_STUDY_PHASE2.md` | One-page hospitality case study |
| `docs/CASE_STUDY_PHASE3.md` | One-page education case study |
| `docs/CV_BULLETS.md` | Quantified, action-verb CV bullets + compact block + core-skills line |
| `docs/LINKEDIN_PROFILE.md` | Headline, About, featured projects, experience, skills, post drafts |
| `docs/DEMO_SCRIPT.md` | 5-minute interview walkthrough with likely Q&A |

Rendered `CASE_STUDY_PHASE*.html` and `.pdf` sit alongside their Markdown sources once the
build step below is run.

---

## Publishing checklist

**GitHub**
- [ ] Create a repo (e.g. `data-analyst-portfolio`) and push the `portfolio/` tree.
- [ ] Confirm the root `README.md` renders and all relative links resolve.
- [ ] Add a short repo description and topics: `data-analysis`, `sql`, `excel`, `power-bi`, `dax`, `python`.
- [ ] Verify no credentials are committed (exclude the unrelated `httpsgithub...txt` file).
- [ ] Optionally add screenshots to the README project cards.

**Case studies**
- [ ] Edit the contact placeholders in each case study.
- [ ] Render to HTML/PDF (see below) and save alongside the Markdown.
- [ ] Check each fits roughly one page when printed.

**CV**
- [ ] Pick 2–3 bullets per project; lead with the number.
- [ ] Mirror the target job description's language.
- [ ] Keep to one page.

**LinkedIn**
- [ ] Update headline and About.
- [ ] Pin the flagship projects in Featured (retail first).
- [ ] Add skills in the listed order.
- [ ] Publish the launch post.

**Demo**
- [ ] Pre-open the tabs listed at the top of `DEMO_SCRIPT.md`.
- [ ] Practise the 0:30 / 2:00 / 3:15 / 4:15 timing cues.
- [ ] Have source figures ready for likely Q&A.

---

## Render the case studies

From the `portfolio/` root:

```bash
python assets/build_docs.py phase-4-portfolio/docs/CASE_STUDY_PHASE1.md phase-4-portfolio/docs/CASE_STUDY_PHASE1.html "Case Study — RetailPro Retail Analytics"
python assets/build_docs.py phase-4-portfolio/docs/CASE_STUDY_PHASE2.md phase-4-portfolio/docs/CASE_STUDY_PHASE2.html "Case Study — EcoAdventure Hospitality"
python assets/build_docs.py phase-4-portfolio/docs/CASE_STUDY_PHASE3.md phase-4-portfolio/docs/CASE_STUDY_PHASE3.html "Case Study — Skills Centre Education"
```

Then print each HTML to PDF with headless Edge:

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu `
  --no-pdf-header-footer --print-to-pdf="phase-4-portfolio/docs/CASE_STUDY_PHASE1.pdf" `
  "file:///C:/Users/SOLUTION/Desktop/OPENCODE TUTORIALS/opencodeskills/DataAnalyst_MS/portfolio/phase-4-portfolio/docs/CASE_STUDY_PHASE1.html"
```

Repeat for phases 2 and 3.

---

## Guardrails

- **Keep numbers accurate.** Every figure here traces to a phase `summary.json` or `REPORT`.
- **Stay honest about the data.** All businesses are fictional and datasets are synthetic;
  say so in interviews and on the repo.
- **Don't over-claim the `.pbix`.** The Power BI report is authored in Desktop from the shipped
  model, DAX and build guide — describe it that way.
- **Never commit credentials.** The workspace contains an unrelated credentials file; keep it out
  of the repo.
