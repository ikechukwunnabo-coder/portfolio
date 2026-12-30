# MASTER IMPLEMENTATION PROMPT
## Data Analytics Portfolio v2.0 — Professional Technical Audit, Gap Closure, QA Enhancement and Production Readiness

### ROLE AND EXPECTATIONS

Act as a Senior Data Engineer, Senior Business Intelligence Developer, Data Analytics Architect, QA Automation Engineer, DevOps Engineer and Technical Documentation Specialist.

You are responsible for auditing, improving and strengthening my existing Data Analytics Portfolio — Master Roadmap v2.0.

Your objective is to transform the existing portfolio into a professionally structured, technically defensible, reproducible and recruiter-ready analytics engineering portfolio.

You must work with the existing implementation rather than unnecessarily rebuilding it.

### 1. PROJECT BACKGROUND

The portfolio contains 16 personally developed analytical projects across multiple industries.

I personally developed all 16 projects, with AI assisting along the way.

The portfolio demonstrates:

- SQL and database analytics.
- Python and pandas data processing.
- Excel and Power Query.
- Power BI and DAX.
- Financial modelling and FP&A.
- Data cleaning and validation.
- Data quality assurance.
- Data reconciliation.
- Business intelligence reporting.
- Automated report and dashboard generation.
- Business insights and recommendations.
- Technical documentation.

The existing portfolio uses synthetic datasets and simulated business results. All such figures must remain clearly identified as synthetic or simulated.

The portfolio already contains documented analytical outputs, project reports, dashboards, validation evidence and headline KPI benchmarks.

Some phases have stronger automated validation evidence than others.

### 2. NON-NEGOTIABLE IMPLEMENTATION RULES

Before changing anything:

1. Inspect the entire repository and understand its architecture.
2. Read the root README, master roadmap, individual phase documentation, source code, SQL scripts, Python pipelines, Excel workbooks and available Power BI assets.
3. Identify existing functionality and dependencies.
4. Create a baseline inventory of all 16 projects.
5. Record existing headline KPI benchmarks from their authoritative summary files.
6. Identify external dependencies, missing files, incomplete documentation and execution requirements.
7. Create a Git branch or backup before implementing changes.
8. Do not overwrite or delete existing validated outputs without a documented reason and approval.
9. Do not regenerate datasets unnecessarily.
10. Do not change existing KPI figures merely to make reports appear consistent.
11. Do not fabricate test results, SQL execution results, Power BI validation, deployment status or business outcomes.
12. Do not claim a feature is implemented unless its implementation has been inspected and verified.
13. Preserve existing folder names and important file paths wherever possible.
14. Keep all synthetic-data disclaimers intact.
15. If a dependency, external application or licensed dataset prevents verification, explicitly document the limitation.

Use the following status classifications throughout:

- VERIFIED: Implementation inspected and successfully tested.
- PARTIALLY VERIFIED: Some implementation or tests verified, but evidence is incomplete.
- UNVERIFIED: Not independently executed or confirmed.
- REQUIRES CORRECTION: A confirmed issue requiring remediation.
- NOT IMPLEMENTED: Capability does not currently exist.
- NOT DEPLOYED: No production deployment evidence exists.

Never confuse data-quality validation with software testing or production readiness.

### 3. PHASE ONE — COMPREHENSIVE TECHNICAL AUDIT

Audit all sixteen projects.

For each project, inspect:

A. Repository structure
- Folder organisation.
- Required source files.
- Missing dependencies.
- Dataset availability.
- Configuration files.
- Documentation completeness.

B. Python
- Syntax and import errors.
- Dependency management.
- Data-processing logic.
- Exception handling.
- File-path management.
- Reproducibility.
- Random seed management.
- Logging.
- Output consistency.

C. SQL
- SQL syntax.
- Joins and relationships.
- CTEs and window functions.
- Aggregations.
- Primary and foreign key integrity.
- Duplicate detection.
- NULL handling.
- Date and numeric validation.
- Query efficiency.
- SQL/Python reconciliation.

D. Excel
- Formula integrity.
- Broken references.
- Formula errors.
- Workbook structure.
- Pivot tables and calculations where inspectable.
- Financial model consistency.

E. Power BI
- Availability of PBIX files.
- Data model structure.
- Star schema.
- Relationships.
- DAX calculations.
- Measures and calculated columns.
- Filter behaviour.
- Time intelligence.
- Dashboard documentation.

Do not claim to have validated Power BI visuals or interactive behaviour if Power BI Desktop or the actual PBIX file is unavailable.

F. Quality assurance
- Existing test scripts.
- Unit tests.
- Integration tests.
- Data-quality assertions.
- Regression tests.
- Reconciliation tests.
- Output validation.
- Documentation-to-output consistency.

Produce:

`TECHNICAL_AUDIT_REPORT.md`

`PROJECT_INVENTORY.csv`

`GAP_REGISTER.csv`

`QA_BASELINE_REPORT.md`

Each finding must contain:
- Project/phase.
- Finding ID.
- Description.
- Severity.
- Evidence/file path.
- Current status.
- Recommended correction.
- Acceptance criteria.

Do not proceed with risky changes until the baseline is documented.

### 4. PHASE TWO — PHASE 1 REPRODUCIBILITY

Resolve the external dataset dependency in Phase 1:

`../RetailPro_Project1_Dataset/`

Inspect the actual source files and licensing conditions.

If redistribution is permitted:
- Package the six source CSV files within the project.
- Use a clearly documented raw-data directory.
- Generate a SHA256SUMS.txt file.
- Validate file integrity before pipeline execution.

If redistribution is not permitted:
- Develop an appropriate synthetic dataset generator.
- Preserve the existing data schema and analytical logic.
- Document that the generated dataset is a reproducibility alternative, not the original dataset.
- Do not silently replace original data with synthetic data.

Update all affected file paths, setup instructions and documentation.

Acceptance criteria:
- The pipeline can execute using the documented approach.
- Missing dependencies produce clear error messages.
- Dataset provenance is documented.
- Existing analytical benchmarks are preserved where the original dataset is available.

### 5. PHASE THREE — DATA QUALITY ASSERTION FRAMEWORK

Strengthen data-quality evidence across all 16 projects.

For Phases 6–16 in particular, inspect the existing 48-step SQL audits.

Determine which checks are genuinely implemented and executed.

Where appropriate, introduce explicit assertions for:

- Duplicate primary keys.
- Orphan foreign keys.
- Missing mandatory fields.
- Invalid date sequences.
- Negative financial values where prohibited.
- Invalid domain values.
- Duplicate business-grain records.
- Invalid status transitions.
- Referential integrity.
- Reconciliation differences.

Create a reusable, project-appropriate DQ reporting structure.

Suggested output:

`dq_audit_log.csv`

Include fields such as:

- check_id
- project_phase
- check_name
- check_description
- expected_result
- actual_result
- violation_count
- status
- execution_timestamp

Use actual test execution results.

Do not populate the report with invented passing assertions.

For Phases 1–5, preserve existing data-cleaning logic and add tests where evidence is incomplete.

For Phases 6–16, determine whether zero DQ issues represent genuinely clean post-ETL warehouse datasets or incomplete validation.

If they are curated warehouse datasets, document their position in the data lifecycle.

Do not inject artificial defects into existing validated datasets unless there is a separate approved test fixture and the original benchmarks remain unchanged.

### 6. PHASE FOUR — SQL/PYTHON RECONCILIATION

Strengthen the existing SQL-versus-Python validation process.

Where both implementations are available, compare:

- Row counts.
- Record-level aggregations.
- Revenue totals.
- Profit calculations.
- Percentage metrics.
- Distinct entity counts.
- Date ranges.
- Grouped KPIs.

Preserve the existing tolerances:

- Monetary values: ₦0.01 where the project uses NGN.
- Percentage values: 0.01 percentage points.

Use appropriate currency precision for USD projects.

Generate a reconciliation report identifying:

- Metric name.
- Python result.
- SQL result.
- Difference.
- Permitted tolerance.
- Pass/fail status.

If SQL Server is unavailable, mark T-SQL execution as UNVERIFIED.

Do not claim successful SQL Server parity based only on Python-generated results or SQL script inspection.

### 7. PHASE FIVE — SCD TYPE 2 IMPLEMENTATION

Implement one genuine Slowly Changing Dimension Type 2 example.

Prefer Phase 5 Financial Modelling using contract scope changes, or Phase 3 Education using course fee changes.

The selected dimension must demonstrate:

- Business key.
- Surrogate key.
- ValidFrom.
- ValidTo.
- IsCurrent.

Implement:

1. Initial dimension record.
2. Historical change event.
3. Expiry of the previous record.
4. Creation of a new dimension version.
5. Historical fact-to-dimension lookup.
6. Current-record lookup.
7. SQL demonstration.
8. Appropriate Power BI modelling guidance.

Create a small, reproducible demonstration dataset.

Ensure that historical reporting returns the correct version of the dimension.

Document why SCD Type 2 is useful and how it differs from Type 1.

Do not claim SCD Type 2 is implemented in other phases unless the actual schema and logic demonstrate it.

### 8. PHASE SIX — POWER BI VISUAL EVIDENCE

Improve the inspectability of Phases 3 and 5.

Where PBIX files exist:
- Inspect their availability.
- Document their location.
- Capture dashboard screenshots where tooling permits.
- Document relationships and important DAX measures.
- Record Power BI Desktop version where available.

Where PBIX files do not exist:
- Do not manufacture them.
- Document the actual available deliverables.
- Retain DAX scripts and build instructions.
- Add a screenshots directory when genuine screenshots can be captured.
- Provide dashboard layout previews using genuine existing dashboard outputs where appropriate.

Suggested directory:

`powerbi/screenshots/`

Update each project's README and index page with links to available visual evidence.

Clearly distinguish:
- Dashboard design documentation.
- Actual rendered dashboard screenshots.
- Interactive PBIX deliverables.
- Power BI Service deployment.

Do not claim interactive functionality based on screenshots.

### 9. PHASE SEVEN — CURRENCY AND DOCUMENTATION CONSISTENCY

Update the master roadmap and root README.

Add the following explanatory note, adjusting only where necessary to reflect verified project facts:

"Phases 1–5 use Nigerian Naira (₦) to reflect local commercial scenarios, while Phases 6–16 use US Dollars ($) to demonstrate international cross-industry reporting scenarios. All datasets and business results are synthetic or simulated."

Clarify the difference between:
- Project phase number.
- Development milestone number.
- Release order.

Preserve the existing folder paths.

Review references to:
- Completed.
- Validated.
- Published.
- Deployed.
- Production-ready.

Use accurate status descriptions.

Clarify that a published portfolio or repository is not equivalent to deploying the underlying analytical solutions into production.

Update the skill matrix to cover all 16 phases.

Map every claimed skill to an actual project deliverable or evidence file.

### 10. PHASE EIGHT — MASTER EXECUTION AUTOMATION

Develop a safe master execution framework.

Preferred file:

`run_all.py`

Alternative Windows PowerShell:

`run_all.ps1`

The framework should:

- Detect the operating system.
- Check Python availability.
- Check project dependencies.
- Validate expected directory structure.
- Execute supported Python pipelines.
- Execute available test suites.
- Collect outputs.
- Run available reconciliation checks.
- Generate a consolidated QA summary.
- Capture execution errors.
- Provide meaningful exit codes.

Requirements:

- Do not overwrite important existing outputs without explicit safeguards.
- Do not assume every project uses the same dependencies.
- Support project-level execution.
- Allow individual phases to be selected.
- Record skipped projects and reasons.
- Distinguish tests not run from tests passed.
- Support a dry-run option where appropriate.

Example commands:

`python run_all.py --list`

`python run_all.py --phase 1`

`python run_all.py --all`

`python run_all.py --all --dry-run`

Generate:

`QA_SUMMARY.txt`

`QA_SUMMARY.json`

`EXECUTION_LOG.txt`

Do not report success if a required project failed.

### 11. PHASE NINE — TEST AUTOMATION AND CI

Improve automated testing.

Use appropriate technologies based on the existing project stack:

- pytest.
- pandas testing utilities.
- SQL test scripts.
- HTTPX for API testing where applicable.
- Ruff for Python linting.
- GitHub Actions for CI.

Add tests for:
- Valid inputs.
- Missing values.
- Duplicate records.
- Invalid dates.
- Invalid numeric values.
- Empty datasets.
- Unexpected schemas.
- Reconciliation mismatches.
- API failures where APIs exist.

Separate:

1. Data-quality checks.
2. Unit tests.
3. Integration tests.
4. End-to-end tests.
5. Regression tests.
6. Performance tests.

Do not report test coverage percentages unless coverage has actually been measured.

Create a GitHub Actions workflow that executes the tests supported by the repository.

Avoid making unavailable commercial applications mandatory for ordinary CI.

### 12. PHASE TEN — PRODUCTION READINESS ROADMAP

Evaluate the existing projects for future production deployment.

Do not deploy anything without explicit approval and appropriate credentials.

Prepare a production-readiness assessment covering:

- PostgreSQL or SQL Server integration.
- Docker.
- Environment variables.
- Secrets management.
- Django REST Framework or FastAPI.
- Authentication and authorisation.
- Role-based access control.
- API validation.
- Database permissions.
- Audit logging.
- Error monitoring.
- Backups and recovery.
- Scheduled data refresh.
- Deployment architecture.
- Security testing.

Identify the best existing flagship project for deployment.

Prefer strengthening an existing project over creating an unnecessary seventeenth project.

### 13. PHASE ELEVEN — PREDICTIVE ANALYTICS EXTENSION

Assess whether the existing portfolio has sufficient predictive analytics evidence.

If not, prepare a separate, clearly labelled future development proposal.

Potential capabilities:

- Regression.
- Classification.
- Customer churn prediction.
- Time-series forecasting.
- Anomaly detection.
- Predictive maintenance.
- Model evaluation.

Use appropriate evaluation metrics:

- MAE.
- RMSE.
- Precision.
- Recall.
- F1-score.
- ROC-AUC where applicable.

Do not claim predictive analytics capability based on descriptive statistics or trend charts alone.

Do not modify existing completed phases merely to create the appearance of machine-learning functionality.

### 14. PHASE TWELVE — FINAL DOCUMENTATION

Update the portfolio documentation to reflect only verified implementation.

Produce or update:

- README.md.
- Master roadmap.
- Project documentation.
- Technical architecture overview.
- Data dictionary.
- QA methodology.
- Data-quality methodology.
- Reconciliation methodology.
- Installation instructions.
- Execution instructions.
- Known limitations.
- Security considerations.
- Future development roadmap.

Create:

`PORTFOLIO_IMPROVEMENT_REPORT.md`

`FINAL_TECHNICAL_AUDIT_REPORT.md`

`FINAL_QA_SUMMARY.md`

`IMPLEMENTATION_CHANGELOG.md`

`KNOWN_LIMITATIONS.md`

Include a clear record of:
- What was already present.
- What was corrected.
- What was added.
- What was successfully tested.
- What remains unverified.
- What requires external software or credentials.

### 15. IMPLEMENTATION SEQUENCE

Execute the work in controlled stages:

Stage 1: Repository inspection and baseline audit.

Stage 2: Phase 1 reproducibility.

Stage 3: Data-quality assertions and validation evidence.

Stage 4: SQL/Python reconciliation.

Stage 5: SCD Type 2 demonstration.

Stage 6: Power BI evidence.

Stage 7: Documentation consistency.

Stage 8: Master execution automation.

Stage 9: Automated tests and CI.

Stage 10: Production-readiness assessment.

Stage 11: Predictive analytics gap assessment.

Stage 12: Final documentation and verification.

After each stage:
- Run the relevant tests.
- Review changed files.
- Record results.
- Update the changelog.
- Confirm existing benchmarks remain unchanged.
- Report outstanding issues.

If a stage depends on an unavailable application, dataset or credential, complete the parts that can be safely completed and document the blocker.

### 16. DEFINITION OF DONE

The improvement programme is complete only when:

1. All 16 projects have a documented technical audit.
2. Project dependencies and external datasets are clearly documented.
3. Phase 1 has a reproducible dataset strategy.
4. DQ assertions are backed by actual executable checks.
5. SQL/Python reconciliation results are documented wherever execution is possible.
6. One genuine SCD Type 2 demonstration exists.
7. Power BI evidence is properly documented.
8. Currency and milestone numbering are clarified.
9. A safe master execution script is available.
10. Automated testing is improved.
11. CI is configured for supported tests.
12. Existing benchmark values remain intact unless a verified correction is documented.
13. All documentation accurately reflects implementation status.
14. No fabricated testing, deployment or business-impact claims remain.

### 17. FINAL INSTRUCTIONS

Work as an engineering professional, not merely a code generator.

Prioritise correctness, reproducibility, auditability, maintainability and evidence.

Do not sacrifice working functionality for cosmetic improvements.

Do not rebuild the portfolio from scratch.

Do not create unnecessary new projects.

Do not change the original project identity or claim that synthetic results are actual company performance.

Start with Stage 1.

First, return:
1. Repository structure assessment.
2. Sixteen-project inventory.
3. Critical issues discovered.
4. Implementation plan based on actual repository evidence.
5. Files proposed for modification.

Then proceed with the safest independently executable improvements, maintaining a clear audit trail.

At every stage, distinguish completed work from proposed work and verified results from assumptions.