I built the Tern landing page as one static page, `site/index.html`, with `style.css` and `script.js` beside it. The copy buttons work, and `check_site.py` passed 31 of 31 checks. I did not build the optional separate reference page, because the reference content fits on the main page.

## What I built
- **Hero:** the one-sentence description, a short lede, and the install command (`npm install --global tern-cli`) with a copy button, plus the binary note. The install command is visible without scrolling at 1440×900.
- **01 Quick start:** four numbered steps (`init`, `plan`, `apply`, `undo`), each with its own block and copy button.
- **02 Rules file:** the example rules with a copy button, and a short explanation of each line (`match`, `rename`, `move-to`). It also points to `tern explain <file>`.
- **03 Commands and 04 Flags:** two real tables with row headers.
- **05 Safety:** `plan` never touches files, and `apply` writes the undo log first.
- **Footer:** MIT licence and links.

## Design decisions
- **Direction:** restrained, with the idea that the page reads like a rules sheet. It is ruled lines, a monospace display face and warm paper, with no cards, gradients or hero art. The pale-and-dark section alternation is deliberate, and a dark scheme follows the user's system setting.
- **Obvious default I rejected:** a dark terminal look with a green or amber accent. I used light warm paper with a rose accent instead.
- **Fonts:** Fragment Mono for headings and Rethink Sans for text. Both are self-hosted woff2 files from `@fontsource` 5.3.0, so there is no CDN dependency at runtime.
- **Layout:** sections alternate between a sticky heading with content beside it, tables, and two ruled columns.
- **Copy buttons:** the quick-start steps are separate blocks on purpose. One multi-line copy could run `apply` as soon as it was pasted. If JavaScript is off, the buttons are hidden and the commands remain as plain text.
- **Motion:** native smooth scrolling, only when reduced motion is not requested, and no scroll library. The only other motion is a short colour change on the copy button.
- **Facts:** nothing invented. There is no repository link, no version, no statistics, and no sample command output. I described what `{date}`, `{name}` and `{year}` do in general terms and did not claim any format.

## Reference comparison
I inspected these three with `analyze_site.py`, which measures one 1440×900 render each.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| https://docs.astral.sh/uv/ | 1220px max width, 16px text at 1.6 line height, mono at 13.6px, 4px and 8px gaps | The same density and the 1.6 line height | Developer docs need to be dense and readable |
| https://htmx.org | Plain, text-first page with a measured 1.22× type step and a dark code theme | A text-first page with dark code blocks on a light ground | Restraint suits the voice |
| https://just.systems | The capture returned almost nothing: one text colour and no headings | Nothing | It gave no usable evidence, so I did not use it |

I also ran `diverge.py` and took parts of direction C (Fragment Mono, Rethink Sans, rose on warm paper). I did not look at gallery sites such as Awwwards.

## Checks I actually ran
- **`check_site.py`:** 31 passed, 0 failed, over both `file://` and `http://localhost`. It covers overflow at 320, 768 and 1440 pixels, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links. The first run found one contrast failure (4.44:1 on inline code in the muted notes), which I fixed. I did not run it again after the last heading-width change except in the final HTTP run, which passed.
- **Copy buttons, in headless Chromium:** I clicked all six and read the clipboard back each time, and the contents matched exactly. The multi-line rules block copied with its line breaks. A keyboard activation worked, and the fallback path worked with `navigator.clipboard` disabled. The status message is announced through a live region.
- **Console and network:** no console errors and no failed requests over HTTP. Over `file://` the font preload is blocked, which is an artefact of `file://` and not of the site.
- **Screenshots I looked at:** desktop and mobile at 390 pixels wide, with no horizontal overflow. I generated a dark-scheme screenshot but did not open it.

## Not verified
- **Not tested:** a real screen reader, Firefox and Safari, real touch input, and actual mouse-wheel or trackpad feel. The reduced-motion check was automated only.
- **Binary download:** there is no link or per-platform instructions, because none were provided.
- **Tabs and widths:** I did not walk through the tab order by hand, and I did not test widths between 768 and 1440 beyond the automated check.

Screenshots and the check report are in `/work/qa/` and `/work/qa/site-check/`.