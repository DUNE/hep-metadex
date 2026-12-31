# Docs Site Specification

## Purpose

Defines the repository's **documentation site** — Zensical building `docs/` in place for HSF evaluators and adopter maintainers, the strict link-validation gate that CI enforces on every pull request and push, publishing to GitHub Pages from `main` only, and out-of-tree links rewritten to absolute GitHub URLs while the docs sources keep their relative, **org-neutral** links.

## Requirements

### Requirement: In-place site build
The repository SHALL build the **documentation site** from `docs/` in place: `zensical.toml` at the repository root configures Zensical with `docs_dir` pointing at `docs/`, explicit sectioned navigation, and a `[project.theme]` section carrying the site's theme settings, and Zensical SHALL be a dev dependency of the **maintainer toolchain** with a version floor of 0.1.2 in `pyproject.toml` and the resolved pin recorded in `uv.lock`.

#### Scenario: A maintainer builds the site from the repository root

```gherkin
Given the repository with zensical.toml pointing docs_dir at docs/
When a maintainer runs the Zensical build through the maintainer toolchain
Then the site builds from docs/ in place
And no docs page is moved, renamed, or deleted
```

#### Scenario: Zensical arrives pinned with the toolchain

```gherkin
Given the maintainer toolchain's uv project
When a maintainer syncs dependencies with uv
Then Zensical is installed as a dev dependency at the version recorded in uv.lock
And the installed version is at least 0.1.2
```

### Requirement: Three-way color palette toggle
The site SHALL offer a three-way color palette toggle — the system preference (`prefers-color-scheme`), light, and dark — and SHALL render every page in the reader's chosen palette, persisting that choice across pages.

#### Scenario: A reader follows the system color scheme

```gherkin
Given a reader whose system requests a dark color scheme
When the reader opens any page of the site
Then the page renders in the dark palette
```

#### Scenario: A reader overrides the system preference

```gherkin
Given a reader whose system requests a dark color scheme
When the reader switches the palette toggle to light
Then the page renders in the light palette
```

#### Scenario: The reader's choice persists across pages

```gherkin
Given a reader who has chosen the dark palette
When the reader opens another page of the site
Then that page renders in the dark palette
```

### Requirement: Site branding from the DUNE organization avatar
The site SHALL use the DUNE organization avatar `https://avatars.githubusercontent.com/u/7131646?s=200&v=4` as both its favicon and its header logo, referenced by that URL in `zensical.toml` rather than vendored into the repository.

#### Scenario: A reader sees the project's branding

```gherkin
Given the published site
When a reader opens any page
Then the browser tab shows the DUNE organization avatar as the favicon
And the header shows the same avatar as the logo
```

#### Scenario: The branding moves with the configuration

```gherkin
Given the site branded through the avatar URL in zensical.toml
When the avatar URL setting is changed
Then the favicon and logo follow the new URL
And no branding image file is added to the repository
```

### Requirement: Reader-experience theme features
The site's theme SHALL enable the reader-experience features: navigation footer (previous/next), instant navigation, instant prefetching, reading-progress indicator, automatic previews, anchor tracking, navigation sections, navigation-path breadcrumbs, navigation expansion, navigation pruning, TOC anchor following, and the back-to-top button.

#### Scenario: Every feature survives the strict build

```gherkin
Given zensical.toml with [project.theme] enabling every listed feature
When the site is built through the staging wrapper with zensical build --strict
Then the build succeeds with zero invalid links and zero invalid anchors
And every feature's component renders in the built output
```

#### Scenario: A reader navigates without full page loads

```gherkin
Given a reader viewing any page of the built site
When the reader follows an in-site link
Then the destination page renders without a full page reload
And the link was prefetched before the reader followed it
```

#### Scenario: A reader keeps their bearings while reading

```gherkin
Given a reader viewing a page within a navigation section
When the reader scrolls through the page
Then the reading-progress indicator tracks their position
And the table of contents follows the current anchor
And navigation-path breadcrumbs show the page's position
And previous and next links offer the adjacent pages
```

### Requirement: Strict link validation gate
Every docs build in CI SHALL pass `zensical build --strict` with zero invalid internal links and zero invalid link anchors. The strict build SHALL run on every pull request and every push to `main`.

#### Scenario: A broken link fails the pull request build

```gherkin
Given a pull request whose docs changes introduce a link to a non-existent page or anchor
When continuous integration runs the strict docs build
Then the build fails and reports the invalid link or anchor
```

#### Scenario: A clean repository passes the strict build

```gherkin
Given the repository with every docs link and anchor valid
When continuous integration runs the strict docs build
Then the build succeeds
```

### Requirement: Publish to GitHub Pages on main
A push to `main` SHALL build the site in CI and publish it to GitHub Pages. Pull request builds SHALL NOT publish.

#### Scenario: A push to main publishes the site

```gherkin
Given the repository on main with GitHub Pages enabled to deploy via GitHub Actions
When a push lands on main
Then continuous integration builds the site with zensical build --strict
And the published site serves the pushed documentation
```

#### Scenario: A pull request never publishes

```gherkin
Given an open pull request changing docs
When its continuous integration runs
Then the strict docs build runs on the pull request
And nothing is published to GitHub Pages
```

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

### Requirement: Contribution-policy staging
The **documentation site** build SHALL stage the repository's contribution policy — `CONTRIBUTING.md` at the repository root — as a single-file **in-site root**: the staging pass copies it into the build tree as a site page at build time. The repository's `CONTRIBUTING.md` SHALL remain at the repository root, unedited by the change or the staging pass.

#### Scenario: The contribution policy becomes a site page at build time

```gherkin
Given the repository with CONTRIBUTING.md at the repository root
When the staging pass runs before the site build
Then the build tree contains a staged Contributing page staging the repository's contribution policy
And the repository's CONTRIBUTING.md remains at the repository root with its content unedited
```

#### Scenario: The staged Contributing page survives the strict build

```gherkin
Given the staged Contributing page with its links resolved by the two-tier rewrite
When the site is built with zensical build --strict
Then the build succeeds with zero invalid internal links and zero invalid anchors
```

#### Scenario: The staged copy follows the repository source

```gherkin
Given the repository whose CONTRIBUTING.md has changed on main
When the staging pass runs before the site build
Then the staged Contributing page stages the changed content
And no repository source is moved, renamed, or edited
```

### Requirement: Changelog staging
The **documentation site** build SHALL stage the repository's kit changelog — `CHANGELOG.md` at the repository root — as a single-file **in-site root**: the staging pass copies it into the build tree as a site page at `reference/CHANGELOG.md`, mirroring its repository path, at build time. The repository's `CHANGELOG.md` SHALL remain at the repository root, unedited by the change or the staging pass, and look-alike paths SHALL NOT match the file entry's exact-match semantics.

#### Scenario: The kit changelog becomes a site page at build time

```gherkin
Given the repository with CHANGELOG.md at the repository root
When the staging pass runs before the site build
Then the build tree contains a staged changelog page at reference/CHANGELOG.md mirroring the repository path
And the repository's CHANGELOG.md remains at the repository root with its content unedited
```

#### Scenario: A look-alike path does not match the file entry

```gherkin
Given a page linking a look-alike path such as CHANGELOG.md.bak
When the site build runs
Then the look-alike target resolves as an absolute GitHub URL, not to a staged page
```

#### Scenario: The staged changelog page survives the strict build

```gherkin
Given the staged changelog page with its links resolved by the two-tier rewrite
When the site is built with zensical build --strict
Then the build succeeds with zero invalid internal links and zero invalid anchors
```

#### Scenario: The staged copy follows the repository source

```gherkin
Given the repository whose CHANGELOG.md has changed on main
When the staging pass runs before the site build
Then the staged changelog page stages the changed content
And no repository source is moved, renamed, or edited
```

### Requirement: Glossary term presentation
The **documentation site** build SHALL present every staged glossary page as alphabetically ordered, individually reachable term entries: the staging pass transforms the staged copy of each page under `glossary/` at build time — parsing the page's four-column glossary table, ordering its rows by a deterministic casefolded sort key, and emitting one heading entry per term under the page's H1, each entry carrying its term's Definition, Use When, and Avoid content preserved from the source row. Every term SHALL appear as a linked entry in the page's on-page navigation. The glossary sources under `glossary/` SHALL remain unedited by the change and by the staging pass — the transform lands in the staged copy only — and the transform SHALL fail loudly on malformed table rows and on duplicate casefolded terms, never silently guessing. Links inside term content SHALL resolve by the **two-tier link rewrite**, with fragments and fenced blocks untouched, and the transform SHALL apply only to the staged glossary pages, leaving every other staged page's content as the two-tier staging alone produces it.

#### Scenario: A glossary page presents alphabetized term entries

```gherkin
Given the repository with glossary pages carrying four-column term tables in insertion order
When the staging pass runs before the site build
Then each staged glossary page presents one heading entry per term under its H1
And the entries appear in alphabetical order by the deterministic casefolded sort key
And each entry carries its term's Definition, Use When, and Avoid content preserved from the source row
```

#### Scenario: Every term appears in the page's on-page navigation

```gherkin
Given a staged glossary page presenting its terms as heading entries
When the site build completes
Then the page's on-page navigation lists every term as a linked entry
And following an entry reaches its term's heading on the page
```

#### Scenario: The glossary sources remain unedited

```gherkin
Given the repository with glossary sources under glossary/
When the staging pass runs before the site build
Then the staged glossary pages carry the transformed term entries
And no source under glossary/ is moved, renamed, or edited
```

#### Scenario: A new source term stages without contributor discipline

```gherkin
Given the repository whose glossary/technical.md has gained a new term row on main
When the staging pass runs before the site build
Then the staged page presents the new term as a heading entry in its alphabetical position
And no source under glossary/ is edited by the staging pass
```

#### Scenario: A malformed table row fails the staging pass

```gherkin
Given a glossary page whose table carries a malformed row
When the staging pass runs
Then the staging pass fails loudly, reporting the malformed row
And no silently guessed term entry is staged
```

#### Scenario: Duplicate casefolded terms fail the staging pass

```gherkin
Given a glossary page whose table carries two terms sharing one casefolded sort key
When the staging pass runs
Then the staging pass fails loudly, reporting the duplicate terms
And no silently guessed term entry is staged
```

#### Scenario: Links inside term content resolve by the two tiers

```gherkin
Given a staged glossary page whose term content carries relative links
When the site build runs
Then each link inside term content resolves to the staged in-site page or the absolute GitHub URL by the two-tier link rewrite
And link fragments are preserved
And links inside fenced code blocks stay untouched
```

#### Scenario: The transformed pages survive the strict build

```gherkin
Given the staged glossary pages presenting their transformed term entries with links resolved by the two-tier rewrite
When the site is built with zensical build --strict
Then the build succeeds with zero invalid internal links and zero invalid anchors
```

#### Scenario: Non-glossary staged pages are unaffected

```gherkin
Given the staged pages built from adr/, openspec/specs/, openspec/changes/archive/, and the single-file roots
When the staging pass runs with the glossary transform composing before the link rewrite
Then each non-glossary staged page carries its source content with only the two-tier link rewrite applied
And no non-glossary page gains term entries or reordered content
```

### Requirement: Out-of-tree link resolution
Links from docs pages to targets outside the docs tree, and relative links from staged pages, SHALL resolve on the published site through a **two-tier link rewrite** produced at build time from the sources' relative links: links whose targets are staged in-site pages — targets under the **in-site roots** `glossary/`, `adr/`, `openspec/specs/`, and `openspec/changes/archive/`, and the single-file **in-site roots** `CONTRIBUTING.md` and `CHANGELOG.md` — SHALL resolve to those staged pages, and every remaining target — README, LICENSE, `.github/`, `.agents/`, non-archive `openspec/` paths, and directory targets such as `adr/` itself — SHALL resolve as an absolute GitHub URL derived from the single repo-URL setting in `zensical.toml`. The docs sources and the staged sources SHALL keep their relative, **org-neutral** links; fragments SHALL be preserved on both tiers, and links inside fenced code blocks SHALL be left untouched.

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

#### Scenario: The landing page's Contributing link flips tiers with no docs-source edit

```gherkin
Given docs/index.md with its existing relative link to CONTRIBUTING.md
When the site build runs with CONTRIBUTING.md among the staged roots
Then the published landing page links to the staged Contributing page
And no docs source is edited for the tier change
```

#### Scenario: The usage page's changelog link flips tiers with no docs-source edit

```gherkin
Given docs/usage.md with its existing relative link to ../CHANGELOG.md
When the site build runs with CHANGELOG.md among the staged roots
Then the published usage page links to the staged changelog page
And no docs source is edited for the tier change
```

#### Scenario: A staged page's root-relative links resolve by the two tiers

```gherkin
Given the staged Contributing page carrying root-relative links into glossary/, adr/, docs/, and .github/
When the site build runs
Then its glossary/, adr/, and docs/ targets resolve to staged in-site pages
And its .github/ target resolves as an absolute GitHub URL
And the example links inside its fenced code block stay untouched
```

#### Scenario: The staged changelog's own links resolve by the two tiers

```gherkin
Given the staged changelog page carrying its relative ADR-0009 link and its scheme-absolute links
When the site build runs
Then its ADR-0009 link resolves to the staged ADR page by mirrored geometry
And its scheme-absolute links pass through untouched
And its reference-style release-tag definitions stay untouched
```

#### Scenario: A directory target resolves to the GitHub tier

```gherkin
Given the staged Contributing page linking the adr/ directory itself
When the site build runs
Then the published page links to the directory at an absolute GitHub URL derived from the repo-URL setting
```

### Requirement: Site landing page and full navigation
The site SHALL provide `docs/index.md` as the audience-facing landing page for HSF evaluators and adopter maintainers, and the site's navigation configuration SHALL organize the landing page, every existing docs page, and every staged page — the staged **reference content** pages, the staged contribution-policy page, and the staged changelog page — into audience-oriented sections — including an Agent Harnesses section after Getting Started covering the harness documentation pages, a Maintainers section covering the maintainer guide, the intent-prompt guidelines, the Enhancement Measurement page, and the docs style guide page, a Contributing section before the Reference section covering the staged contribution-policy page, and a Reference section covering the staged reference content and presenting the staged changelog as a direct titled entry between its Specifications and Change Archive subsections, with no subsection wrapper and with the entry's title deriving from the staged page's first H1. No top-level Changelog section SHALL be generated, and the Contributing section and its position before the Reference section SHALL remain unchanged. Every staged page SHALL be reachable through a titled navigation entry, and all section and page titles SHALL live in configuration, so no existing docs page and no staged source requires front-matter.

#### Scenario: An evaluator lands on the site

```gherkin
Given the published documentation site
When an evaluator opens the site root
Then the landing page presents what HEP Metadex is and where to start
And the navigation reaches the landing page and every existing docs page
```

#### Scenario: Navigation groups the pages by audience

```gherkin
Given the nine docs pages, including the harness page, the measurement page, and the docs style guide, and docs/index.md
When the site build completes
Then the navigation presents audience-oriented sections grouping the pages
And the landing page stays reachable as a top-level navigation entry
```

#### Scenario: Harness pages group under the Agent Harnesses section

```gherkin
Given the harness documentation page at docs/harnesses/opencode.md
When the site build completes
Then the navigation presents an Agent Harnesses section after Getting Started
And the OpenCode harness page appears as a titled entry in that section
```

#### Scenario: The measurement page is reachable through the Maintainers section

```gherkin
Given the Enhancement Measurement page at docs/measurement.md
When the site build completes
Then the navigation presents the Maintainers section carrying the maintainer guide, the intent-prompt guidelines, the Enhancement Measurement entry, and the docs style guide entry
And the Enhancement Measurement entry's title comes from configuration
```

#### Scenario: No docs page is dropped from navigation

```gherkin
Given the nine docs pages, including the harness page, the measurement page, and the docs style guide, and docs/index.md
When the site build completes
Then each of the ten pages appears in the sectioned navigation
```

#### Scenario: Navigation titles stay in configuration

```gherkin
Given the sectioned navigation with its Reference section
When the docs sources and staged sources are examined after the build
Then every section and page title in the navigation comes from configuration
And no docs page or staged source gains front-matter for navigation
```

#### Scenario: The staged Contributing page is reachable through the Contributing section

```gherkin
Given the staged Contributing page built from the repository's CONTRIBUTING.md
When the site build completes
Then the navigation presents a Contributing section before the Reference section
And the staged page appears as a titled entry in that section
And the entry's title comes from configuration
```

#### Scenario: Reference content is reachable through the Reference section

```gherkin
Given the staged reference pages built from glossary/, adr/, openspec/specs/, and openspec/changes/archive/
When the site build completes
Then the navigation presents a Reference section covering the staged reference pages
And each staged reference page appears as a titled entry reachable without leaving the site
```

#### Scenario: The staged changelog is a direct entry in the Reference section

```gherkin
Given the staged changelog page built from the repository's CHANGELOG.md
When the site build completes
Then the Reference section presents the changelog as a direct titled entry between the Specifications and Change Archive subsections
And the entry's title derives from the staged page's first H1 and comes from configuration
And no top-level Changelog section exists
And the Contributing section keeps its position before the Reference section
```

### Requirement: Documentation paths and scaffolding untouched
The spec-required paths `docs/setup.md`, `docs/usage.md`, `docs/governance.md`, and `docs/hsf-affiliation.md`, and the copy-listed `docs/intent-prompt-guidelines.md`, SHALL remain at their current repository paths, and the change MUST NOT modify any component of the **workflow scaffolding** adopters copy from the store.

#### Scenario: Spec-required paths stay in place

```gherkin
Given the repository as delivered by this change
When the docs tree and the adopter copy-list are examined
Then the spec-required docs files and docs/intent-prompt-guidelines.md are found at their current paths
And nothing on the scaffolding copy-list has changed
```
