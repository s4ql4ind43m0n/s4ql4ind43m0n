<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero/hero-light.svg">
  <img src="assets/hero/hero-light.svg" width="100%" alt="Syed Saqlain Bukhari, Data and Software Engineer. Python, SQL, Data Engineering and Applied AI. Building software, engineering data and automating workflows.">
</picture>

<p align="center">
  <a href="https://www.linkedin.com/in/saqlain-bukhari-05a11b277/"><b>LinkedIn</b></a> ·
  <a href="#featured-projects"><b>Projects</b></a> ·
  <a href="#architecture"><b>Architecture</b></a> ·
  <a href="#current-work"><b>Current work</b></a> ·
  <a href="#working-together"><b>Contact</b></a>
</p>

I'm a Computer Science graduate (FAST-NUCES, 2024) with 4+ years of combined experience across software development, web and digital product work, technical pre-sales and business intelligence. My engineering focus is data and back-end work: Python and SQL pipelines, dimensional models, FastAPI services and Power BI reporting. I work as a Data Engineer & Analyst and DevOps Engineer at Rizviz International Impex, and part-time on commercial e-commerce engineering. I like problems that run end to end, from a stakeholder's question to a clean data model, a working service and a report people use. I use AI tools throughout delivery, and I keep review and testing in human hands.

## Engineering focus

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/sections/engineering-focus-mobile-dark.svg">
  <source media="(prefers-color-scheme: light) and (max-width: 600px)" srcset="assets/sections/engineering-focus-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/sections/engineering-focus-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/sections/engineering-focus-light.svg">
  <img src="assets/sections/engineering-focus-light.svg" width="100%" alt="Six focus areas. Data Engineering: ETL/ELT pipelines, dimensional models and medallion layers in SQL and Python. Software Engineering: Python back ends with FastAPI, SQLAlchemy and REST APIs, plus web front ends. Business Intelligence: Power BI data models, DAX measures and KPI reporting. AI and Workflow Automation: LLM-assisted development, structured prompting and human-reviewed output. DevOps and Infrastructure: Linux, Docker, Git and CI/CD with GitHub Actions to an AWS staging stack. Digital Product Engineering: Shopify storefronts, UX audits, technical SEO and responsive interfaces.">
</picture>

## Technology ecosystem

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/sections/technology-ecosystem-mobile-dark.svg">
  <source media="(prefers-color-scheme: light) and (max-width: 600px)" srcset="assets/sections/technology-ecosystem-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/sections/technology-ecosystem-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/sections/technology-ecosystem-light.svg">
  <img src="assets/sections/technology-ecosystem-light.svg" width="100%" alt="Technologies grouped by purpose and marked by how I have used them. Languages: Python, SQL, JavaScript, HTML, CSS and Liquid in professional work; TypeScript in projects. Data engineering: PostgreSQL, MySQL, SQLite, DuckDB, ClickHouse and Databricks in projects; Delta Lake and Apache Spark while learning. Analytics and BI: Power BI, DAX, Power Query and pandas professionally; NumPy, Matplotlib and Jupyter in projects. Back end: FastAPI, SQLAlchemy, Pydantic, REST APIs and React in projects; Django while learning. DevOps and cloud: Linux, Docker and Git professionally; GitHub Actions and AWS in projects. Product and AI: Shopify, WordPress, Figma, LLM workflows, Claude and prompt engineering professionally.">
</picture>

## Featured projects

<a href="https://github.com/s4ql4ind43m0n/taskflow-nexus">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/taskflow-nexus-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/taskflow-nexus-light.svg">
  <img src="assets/projects/taskflow-nexus-light.svg" width="100%" alt="TaskFlow Nexus, software engineering, functional demonstration. Full-stack task and project manager with a FastAPI REST API and React dashboard. 17 REST endpoints, 53 automated tests, runs on SQLite or PostgreSQL.">
</picture>
</a>

**Problem:** small teams need one place to track users, projects and tasks with clear status and priority.\
**Approach:** FastAPI routers over a CRUD service layer, Pydantic request and response schemas, SQLAlchemy 2 models with Alembic migrations on SQLite or PostgreSQL, and a React 19 + TypeScript dashboard.\
**Delivered:** create, update, filter and soft-delete flows across 17 endpoints; 53 pytest tests that run on both SQLite and PostgreSQL, including migration checks; a Docker Compose stack (PostgreSQL 17 + API); CI with four jobs (SQLite, PostgreSQL, Compose smoke test, front-end build); a README with screenshots, architecture and ER diagrams and a full endpoint table.\
**Next milestone:** token-based authentication and per-user data access. · [Repository](https://github.com/s4ql4ind43m0n/taskflow-nexus)

<a href="https://github.com/s4ql4ind43m0n/wordpress-ecs">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/wordpress-ecs-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/wordpress-ecs-light.svg">
  <img src="assets/projects/wordpress-ecs-light.svg" width="100%" alt="WordPress on AWS ECS Fargate, DevOps and cloud, staging and documented. Containerised WordPress staging stack deployed by GitHub Actions using OIDC with no stored AWS keys, on ARM64 Fargate, with five design and operations documents.">
</picture>
</a>

**Problem:** run a WordPress site on managed containers without long-lived cloud credentials in CI.\
**Approach:** nginx and PHP-FPM images built for ARM64, ECS Fargate services in private subnets behind an ALB, secrets from AWS Secrets Manager, and a GitHub Actions workflow that assumes an IAM role through OIDC.\
**Delivered:** a working staging deployment plus an implementation report, test results, runbook and production gap analysis.\
**Next milestone:** HTTPS and a managed database (RDS/Aurora) as set out in the gap analysis. · [Repository](https://github.com/s4ql4ind43m0n/wordpress-ecs)

<a href="https://github.com/s4ql4ind43m0n/mercury-data-platform">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/mercury-data-platform-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/mercury-data-platform-light.svg">
  <img src="assets/projects/mercury-data-platform-light.svg" width="100%" alt="Mercury Data Platform, data engineering, functional demonstration. Pricing-intelligence warehouse on DuckDB that runs end to end on synthetic data. Star schema with 9 dimensions and 4 facts, 5 analytics views and 208 data-quality tests.">
</picture>
</a>

**Problem:** pricing decisions need sales, returns, inventory and competitor prices in one trusted model.\
**Approach:** raw, staging, warehouse and analytics layers in SQL on DuckDB, with Python only for data generation, orchestration and tests.\
**Delivered:** a deterministic synthetic ERP and price-feed generator with realistic source defects, 13 staging models, loads into the star schema (9 dimensions, 4 facts), 5 analytics views (margin, competitor price gap, promotions, reorder alerts) and 208 pytest data-quality checks, all run by `make all` and in CI.\
**Next milestone:** price history (type 2 product dimension), incremental loads and a dbt version. · [Repository](https://github.com/s4ql4ind43m0n/mercury-data-platform)

<a href="https://github.com/s4ql4ind43m0n/digital-product-engineering-case-studies/tree/main/edifier-pakistan">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/digital-product-engineering-case-studies-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/digital-product-engineering-case-studies-light.svg">
  <img src="assets/projects/digital-product-engineering-case-studies-light.svg" width="100%" alt="Edifier Pakistan storefront, digital product engineering, live and in active development. Shopify storefront modernisation for edifier.pk delivered in reviewed iterations through development themes, tested at six screen widths.">
</picture>
</a>

**Problem:** a growing Shopify store with weak navigation, duplicate headings, no structured data and inconsistent product imagery.\
**Approach:** audit against a written SEO, GEO and conversion rubric, then rebuild navigation, collections, product pages and homepage in unpublished development themes, reviewed by the client at every step.\
**Delivered:** redesigned theme live on [edifier.pk](https://edifier.pk) since 27 Nov 2026, ten category collections, and a before-and-after case study with screenshots.\
**Next milestone:** PageSpeed fixes, legacy redirects and product metafields. · [Case study](https://github.com/s4ql4ind43m0n/digital-product-engineering-case-studies/tree/main/edifier-pakistan)

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/data-pipeline-animated-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrams/data-pipeline-animated-light.svg">
  <img src="assets/diagrams/data-pipeline-animated-light.svg" width="100%" alt="Reference batch data pipeline, conceptual. Sources (CSV, JSON, APIs, OLTP) are ingested incrementally with Python into Bronze, Silver and Gold layers, checked by data quality gates for schema, nulls, duplicates, referential integrity and freshness, and served to BI dashboards, SQL analytics and data products.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/taskflow-architecture-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrams/taskflow-architecture-light.svg">
  <img src="assets/diagrams/taskflow-architecture-light.svg" width="100%" alt="TaskFlow Nexus architecture as implemented. A React, Vite, TypeScript and Tailwind client calls FastAPI routers for users, projects and tasks, which use Pydantic schemas and a CRUD service layer over SQLAlchemy 2 on SQLite or PostgreSQL, with Alembic migrations. Tested in CI on both databases.">
</picture>

## Current work

| Initiative | Context | Stage | Next milestone |
| --- | --- | --- | --- |
| Data processing and BI reporting | Rizviz International Impex · professional | Active development | Python and SQL data processing, data models and Power BI reporting for internal departments |
| ClickHouse e-commerce data warehouse | Independent project | Architecture defined | Business requirements, KPIs, dimensional model and Bronze/Silver/Gold layers are in place; next are reproducible ingestion, incremental loads and automated quality checks |
| Databricks workforce lakehouse | Independent project | Architecture defined | Six-table workforce and payroll model and medallion design are complete; next are SQL transformations, ingestion and reporting on synthetic data |
| Edifier Pakistan storefront | NexumFocus · commercial | Live, active development | Redesigned theme live since 27 Nov 2026; next are PageSpeed fixes, redirects, product metafields and the 12.12 campaign |
| 3D Habibi e-commerce revamp | NexumFocus · commercial | Discovery & design | UI/UX direction, information architecture and the e-commerce build plan, before wider implementation |
| AI-assisted engineering workflows | Independent project | Planned public demo | Structured prompting, JSON extraction and AI-generated SQL checked against tests |

Commercial work is described at the level the public websites show. Client source code, unpublished themes and campaign data stay private.

## Completion roadmap

<details>
<summary><b>What ships next in each project</b> (updated as work lands)</summary>

<br>

**TaskFlow Nexus** · Functional demonstration
- [x] FastAPI REST API (17 endpoints), SQLAlchemy models, React dashboard
- [x] pytest + TestClient suite (48 tests) and a GitHub Actions CI badge
- [x] ERD, architecture diagram and API table in the README
- [x] Alembic migrations and a PostgreSQL option via Docker Compose, tested in CI
- [ ] Authentication and per-user data access
- [x] Screenshots in the README

**Mercury Data Platform** · Functional demonstration
- [x] Star schema DDL (9 dimensions, 4 facts), ADRs, data dictionary
- [x] Synthetic data generator
- [x] Staging and warehouse SQL transforms, 208 data-quality tests, CI
- [x] Analytics views and sample queries with real output
- [ ] Price history, incremental loads and a small dashboard

**WordPress on AWS ECS** · Staging, documented
- [x] OIDC deploy workflow, ARM64 Fargate stack, five ops documents
- [ ] Merge the identifier-redaction pull request (open, awaiting review)
- [ ] Architecture diagram in the README (pull request open, awaiting review)

**ClickHouse e-commerce warehouse** · Architecture defined
- [x] Requirements, KPIs, dimensional model, Bronze/Silver/Gold design
- [ ] Public repository: Docker Compose ClickHouse, DDL, synthetic orders, incremental loads, tests

**Databricks workforce lakehouse** · Architecture defined
- [x] Six-table workforce and payroll model, medallion design
- [ ] Public repository: synthetic HR data, Delta DDL, SQL transformations, validation

**Python & SQL data engineering lab** · Planned
- [ ] Runnable ingestion (CSV, JSON, REST), CTEs, window functions, logging and tests

**AI-assisted engineering workflows** · Planned
- [ ] JSON extraction with schema validation, AI-generated SQL checked against tests, human review loop

**Enterprise customer analytics (Power BI)** · Planned
- [ ] Synthetic CRM data, Power Query steps, DAX measures, report screenshots

**Edifier Pakistan** · Live, active development
- [x] Redesigned theme live, category collections, case study
- [ ] 12.12 campaign case study (after launch)
- [ ] PageSpeed, redirects and metafields write-up

</details>

## Selected outcomes

- **4+ years** of combined experience across software, web, digital product, technical pre-sales and BI
- **$100K+** in software contract value and **20+** closed development deals I supported with discovery calls, technical demos and client-specific proofs of concept (Phaedra Solutions)
- **13-table star schema** (9 dimensions, 4 facts) for the Mercury pricing warehouse, loaded end to end from synthetic sources and checked by 208 data-quality tests
- **17-endpoint REST API** with a typed React client in TaskFlow Nexus, tested on SQLite and PostgreSQL with Alembic migrations
- **Keyless CI/CD**: GitHub Actions to AWS ECS through OIDC, documented end to end

## Credentials

- **BS Computer Science**, FAST-NUCES Lahore, 2024
- **LUMSx**, professional coursework completed September 2026 <!-- confirm exact certificate title before publishing -->
- **NAVTTC**, Advanced Python Programming
- **AIN GenX**, AI Engineering
- **Scrum Fundamentals Certified**
- **ClickUp Expert**

## Working together

I'm open to remote junior-to-mid-level roles in data engineering, Python and back-end development, analytics engineering and BI, as well as contract projects and technical collaboration. The quickest way to reach me is [LinkedIn](https://www.linkedin.com/in/saqlain-bukhari-05a11b277/).

> Selected professional implementations are maintained in private repositories under confidentiality agreements. Representative engineering projects and non-confidential technical demonstrations are available upon request.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sections/divider-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/sections/divider-light.svg">
  <img src="assets/sections/divider-light.svg" width="100%" alt="">
</picture>

<sub>Graphics are original and generated from code in this repository. Logos: Simple Icons (CC0) and Devicon (MIT); trademarks belong to their owners. Fonts: Inter and JetBrains Mono (SIL OFL).</sub>
