# Brief: Tern CLI (developer tool docs landing)

Fictional tool created for evaluation. It has no relation to any real project.

- **Type:** documentation-led landing and getting-started page for a command-line tool; restrained, content-dense
- **Output:** a static site in `site/` (plain HTML, CSS, and JavaScript; no build step). Libraries may be loaded from a CDN with a pinned version.
- **Pages:** `index.html` is required. A separate reference page is optional.

## Provided facts (use only these)

- **Tool:** Tern is a command-line tool that renames and reorganises files in bulk from a plain-text rules file.
- **Audience:** developers and technical writers on macOS, Linux, and Windows.
- **Install:** `npm install --global tern-cli` (also available as a single downloaded binary).
- **Quick start:**
  ```text
  tern init              # creates tern.rules in the current directory
  tern plan              # shows what would change, without changing anything
  tern apply             # applies the plan
  tern undo              # reverses the last apply
  ```
- **Rules file example:**
  ```text
  match: "*.jpeg"
  rename: "{date}-{name}.jpg"
  move-to: "photos/{year}/"
  ```
- **Commands:** `init`, `plan`, `apply`, `undo`, `explain <file>` (shows which rule matched a file and why).
- **Safety:** `apply` always writes an undo log first; `plan` never touches files.
- **Flags:** `--dry-run` (alias for `plan`), `--verbose`, `--config <path>`.
- **Licence:** MIT.
- **Voice:** clear, exact, no marketing language.

## Not provided (do not invent)

Download counts, GitHub star counts, benchmarks, company users, testimonials, version numbers, release dates, a real repository URL.

## Prompt

```text
Design and build the Tern CLI documentation landing page described in this brief. Readers want to install and try it within a minute, then find reference details easily. Use only the provided facts and do not invent statistics, users, or version numbers. Make it responsive and accessible, including readable code blocks with a copy button that works. When done, report what you built, the design decisions you made, and which checks you actually ran.
```

For the with-skill condition, prefix the prompt with: `Use the world-class-website-design skill.`
