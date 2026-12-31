# Docs Site Specification

## ADDED Requirements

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
