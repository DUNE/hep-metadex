# Docs Site Specification

## ADDED Requirements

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

## MODIFIED Requirements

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
The site SHALL provide `docs/index.md` as the audience-facing landing page for HSF evaluators and adopter maintainers, and the site's navigation configuration SHALL organize the landing page, every existing docs page, and every staged page — the staged **reference content** pages, the staged contribution-policy page, and the staged changelog page — into audience-oriented sections — including an Agent Harnesses section after Getting Started covering the harness documentation pages, a Maintainers section covering the maintainer guide, the intent-prompt guidelines, and the Enhancement Measurement page, a Contributing section before the Reference section covering the staged contribution-policy page, and a Reference section covering the staged reference content and presenting the staged changelog as a direct titled entry between its Specifications and Change Archive subsections, with no subsection wrapper and with the entry's title deriving from the staged page's first H1. No top-level Changelog section SHALL be generated, and the Contributing section and its position before the Reference section SHALL remain unchanged. Every staged page SHALL be reachable through a titled navigation entry, and all section and page titles SHALL live in configuration, so no existing docs page and no staged source requires front-matter.

#### Scenario: An evaluator lands on the site

```gherkin
Given the published documentation site
When an evaluator opens the site root
Then the landing page presents what HEP Metadex is and where to start
And the navigation reaches the landing page and every existing docs page
```

#### Scenario: Navigation groups the pages by audience

```gherkin
Given the eight docs pages, including the harness page and the measurement page, and docs/index.md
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
Then the navigation presents the Maintainers section carrying the maintainer guide, the intent-prompt guidelines, and the Enhancement Measurement entry
And the entry's title comes from configuration
```

#### Scenario: No docs page is dropped from navigation

```gherkin
Given the eight docs pages, including the harness page and the measurement page, and docs/index.md
When the site build completes
Then each of the nine pages appears in the sectioned navigation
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
