# Docs Site Specification

## MODIFIED Requirements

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
