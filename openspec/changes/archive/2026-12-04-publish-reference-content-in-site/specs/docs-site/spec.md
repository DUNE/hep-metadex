# Docs Site Specification

## ADDED Requirements

### Requirement: Reference-content staging
The **documentation site** build SHALL stage **reference content** — content from `glossary/`, `adr/`, `openspec/specs/`, and `openspec/changes/archive/` at the archive depth the design records — into the build tree as site pages. No source under those roots SHALL be moved, renamed, or edited by the change or the staging pass, and staging MUST NOT modify any component of the **workflow scaffolding** adopters copy or newly stage any kit-owned path.

#### Scenario: Reference content becomes site pages at build time

```gherkin
Given the repository with reference content under glossary/, adr/, openspec/specs/, and openspec/changes/archive/
When the staging pass runs before the site build
Then the build tree contains site pages staging reference content from each of the four roots
And no source file under those roots is moved, renamed, or edited
```

#### Scenario: Kit-owned paths stay outside the staged set

```gherkin
Given kit-owned paths such as openspec/schemas/ adjacent to the staged roots
When the staging pass runs
Then no kit-owned source is modified
And no kit-owned path joins the build tree that was not already staged
```

#### Scenario: Cross-links among staged content survive the strict build

```gherkin
Given staged pages carrying cross-links among staged ADRs, specs, and glossary entries
When the site is built with zensical build --strict
Then the build succeeds with zero invalid internal links and zero invalid anchors
```

## MODIFIED Requirements

### Requirement: Out-of-tree link resolution
Links from docs pages to targets outside the docs tree SHALL resolve on the published site through a **two-tier link rewrite** produced at build time from the docs sources' relative links: links whose targets sit under the in-site roots `glossary/`, `adr/`, `openspec/specs/`, and `openspec/changes/archive/` SHALL resolve to the staged in-site pages, and links to remaining repository-root artifacts — README, CONTRIBUTING, LICENSE, `.github/`, and non-archive `openspec/` paths — SHALL resolve as absolute GitHub URLs derived from the single repo-URL setting in `zensical.toml`. The docs sources SHALL keep their relative, **org-neutral** links.

#### Scenario: An in-site-root link resolves to the staged page

```gherkin
Given a docs page linking relatively into glossary/, adr/, openspec/specs/, or openspec/changes/archive/
When the site build runs
Then the published page links to the staged in-site page for that target
And the docs source still carries its relative link
```

#### Scenario: An out-of-tree link resolves on the published site

```gherkin
Given a docs page linking relatively to a remaining repository-root artifact such as README or a non-archive openspec/ path
When the site build runs
Then the published page links to that artifact at an absolute GitHub URL derived from the repo-URL setting
And the docs source still carries its relative link
```

#### Scenario: A hosting move needs no docs-source edits

```gherkin
Given the published site and the docs sources with their relative links
When the repository transfers to a different GitHub organization
Then updating repo_url, site_url, and the avatar URL in zensical.toml repoints every GitHub-tier link and the site's branding
And no docs source needs editing
```

### Requirement: Site landing page and full navigation
The site SHALL provide `docs/index.md` as the audience-facing landing page for HSF evaluators and adopter maintainers, and the site's navigation configuration SHALL organize the landing page, every existing docs page, and every staged **reference content** page into audience-oriented sections — including a Reference section covering the staged content. Every staged page SHALL be reachable through a titled navigation entry, and all section and page titles SHALL live in configuration, so no existing docs page and no staged source requires front-matter.

#### Scenario: An evaluator lands on the site

```gherkin
Given the published documentation site
When an evaluator opens the site root
Then the landing page presents what hep-metadex is and where to start
And the navigation reaches the landing page and every existing docs page
```

#### Scenario: Navigation groups the pages by audience

```gherkin
Given the six pre-existing docs pages and docs/index.md
When the site build completes
Then the navigation presents audience-oriented sections grouping the pages
And the landing page stays reachable as a top-level navigation entry
```

#### Scenario: No docs page is dropped from navigation

```gherkin
Given the six pre-existing docs pages and docs/index.md
When the site build completes
Then each of the seven pages appears in the sectioned navigation
```

#### Scenario: Navigation titles stay in configuration

```gherkin
Given the sectioned navigation with its Reference section
When the docs sources and staged sources are examined after the build
Then every section and page title in the navigation comes from configuration
And no docs page or staged source gains front-matter for navigation
```

#### Scenario: Reference content is reachable through the Reference section

```gherkin
Given the staged reference pages built from glossary/, adr/, openspec/specs/, and openspec/changes/archive/
When the site build completes
Then the navigation presents a Reference section covering every staged page
And each staged page appears as a titled entry reachable without leaving the site
```
