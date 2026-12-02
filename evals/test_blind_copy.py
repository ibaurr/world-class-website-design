#!/usr/bin/env python3
"""Tests for evals/blind_copy.py.

Offline tests cover the comment strippers, the brief and site-check sanitising, the leak scan, and the
blinded output layout. One browser test renders a fixture before and after stripping and requires identical
pixels and identical script results; it is skipped without Playwright. The Node syntax tests are skipped
without Node.
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # check_site and check_report ship with the skill
import blind_copy as bc  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

EVALS = Path(__file__).resolve().parent
FIXTURE = EVALS / "fixtures" / "comments-site"
HAS_NODE = shutil.which("node") is not None


class StripCss(unittest.TestCase):
    def test_a_trailing_comment_leaves_no_trailing_space(self):
        self.assertEqual(bc.strip_css("a { color: red; } /* c */\nb { }")[0], "a { color: red; }\nb { }")

    def test_a_comment_alone_on_its_line_takes_the_line_with_it(self):
        self.assertEqual(bc.strip_css("a {}\n/* c */\nb {}")[0], "a {}\nb {}")
        self.assertEqual(bc.strip_css("a {\n  /* c */\n  color: red;\n}")[0], "a {\n  color: red;\n}")

    def test_a_multi_line_comment_is_removed_whole(self):
        self.assertEqual(bc.strip_css("x\n/* a\n b */\ny")[0], "x\ny")

    def test_comment_markers_inside_strings_are_kept(self):
        css = 'p::before { content: "/* x */"; }'
        self.assertEqual(bc.strip_css(css)[0], css)
        self.assertEqual(bc.strip_css("p::before { content: '/* x */'; }")[0], "p::before { content: '/* x */'; }")

    def test_an_unquoted_url_may_contain_slashes_and_star(self):
        css = "a { background: url(data:image/png;base64,AA//BB/*C) }"
        self.assertEqual(bc.strip_css(css)[0], css)
        self.assertEqual(bc.strip_css("a { background: URL( data:x//y ) }")[0], "a { background: URL( data:x//y ) }")

    def test_a_comment_between_tokens_is_replaced_by_a_space_and_counted(self):
        out, ambiguous = bc.strip_css("margin:1px/**/2px")
        self.assertEqual((out, ambiguous), ("margin:1px 2px", 1))

    def test_a_comment_next_to_punctuation_needs_no_replacement(self):
        self.assertEqual(bc.strip_css("a{/* c */color:red}"), ("a{color:red}", 0))

    def test_an_unterminated_comment_runs_to_the_end(self):
        self.assertEqual(bc.strip_css("a {} /* oops")[0], "a {}")


class StripJs(unittest.TestCase):
    def strip(self, src):
        return bc.strip_js(src)[0]

    def test_line_comments_go_and_the_line_ending_stays(self):
        self.assertEqual(self.strip("x = 1; // c\ny = 2;"), "x = 1;\ny = 2;")
        self.assertEqual(self.strip("a // c\r\nb"), "a\r\nb")
        self.assertEqual(self.strip("a; // c"), "a;")

    def test_a_url_in_a_string_is_not_a_comment(self):
        self.assertEqual(self.strip('s = "https://a.b//c"; // note'), 's = "https://a.b//c";')
        self.assertEqual(self.strip("s = 'it\\'s // fine'; // note"), "s = 'it\\'s // fine';")
        self.assertEqual(self.strip('s = "a\\" // b"; // note'), 's = "a\\" // b";')

    def test_a_regex_containing_slashes_or_quotes_is_kept(self):
        self.assertEqual(self.strip("r = /\\/\\/[a-z]+/.test(s); // c"), "r = /\\/\\/[a-z]+/.test(s);")
        self.assertEqual(self.strip("r = /['\"]/g; // c"), "r = /['\"]/g;")
        self.assertEqual(self.strip("r = /[/]x/; // c"), "r = /[/]x/;")  # a slash inside a character class

    def test_a_regex_after_a_keyword_is_still_a_regex(self):
        out = self.strip("function f(s){ return /a\\/\\/b/.test(s); } // c")
        self.assertEqual(out, "function f(s){ return /a\\/\\/b/.test(s); }")

    def test_division_is_not_mistaken_for_a_regex(self):
        self.assertEqual(self.strip("a = 4 / 2 / 1; // c"), "a = 4 / 2 / 1;")
        self.assertEqual(self.strip("x = (a + b) / 2 / 3; // c"), "x = (a + b) / 2 / 3;")
        self.assertEqual(self.strip("x = a[0] / 2; // c"), "x = a[0] / 2;")

    def test_template_literals_keep_their_text_and_lose_comments_in_expressions(self):
        out = self.strip("t = `a // b ${ x /* c */ + 1 } /* d */`; // e")
        self.assertIn("// b", out)
        self.assertIn("/* d */", out)
        self.assertNotIn("/* c */", out)
        self.assertNotIn("// e", out)

    def test_nested_templates(self):
        out = self.strip("t = `outer ${ `inner ${ 1 /* c */ }` } end // keep`; // gone")
        self.assertIn("// keep", out)
        self.assertNotIn("/* c */", out)
        self.assertNotIn("gone", out)

    def test_a_comment_after_a_closing_brace_is_removed(self):
        self.assertEqual(self.strip("if (a) { b(); } // done\nc();"), "if (a) { b(); }\nc();")

    def test_a_header_comment_disappears_completely(self):
        self.assertEqual(self.strip("/* header */\nvar a;"), "var a;")

    def test_an_object_literal_then_a_regex_is_not_confused_by_braces_in_strings(self):
        self.assertEqual(self.strip('o = { "}": 1 }; // c'), 'o = { "}": 1 };')

    @unittest.skipUnless(HAS_NODE, "Node is not installed")
    def test_stripped_javascript_still_parses_in_node(self):
        src = (FIXTURE / "main.js").read_text(encoding="utf-8")
        self.assertTrue(bc.js_parses(src))
        self.assertTrue(bc.js_parses(self.strip(src)))

    @unittest.skipUnless(HAS_NODE, "Node is not installed")
    def test_the_verifier_catches_stripping_that_breaks_code(self):
        self.assertEqual(bc.verify_stripped(".js", "var a = 1;", "var a = ;"), "the stripped JavaScript no longer parses")
        self.assertIsNone(bc.verify_stripped(".js", "var a = ;", "var a = ;"))  # already broken: nothing to verify
        self.assertIsNone(bc.verify_stripped(".css", "a{}", "a{"))


class StripHtml(unittest.TestCase):
    def strip(self, src):
        return bc.strip_html(src)[0]

    def test_a_comment_on_its_own_line_takes_the_line(self):
        self.assertEqual(self.strip("<!-- c -->\n<p>x</p>"), "<p>x</p>")

    def test_a_comment_between_words_does_not_change_the_rendered_text(self):
        self.assertEqual(self.strip("<p>a<!-- c -->b</p>"), "<p>ab</p>")  # a joining space would render "a b"
        self.assertEqual(self.strip("<p>a <!-- c --> b</p>"), "<p>a  b</p>")

    def test_conditional_comments_and_unterminated_comments_go(self):
        self.assertEqual(self.strip("<!--[if IE]><p>ie</p><![endif]-->\n<p>x</p>"), "<p>x</p>")
        self.assertEqual(self.strip("<p>x</p>\n<!-- oops"), "<p>x</p>\n")

    def test_comment_markers_inside_a_script_string_are_kept(self):
        html = '<script>var s = "<!-- keep -->"; // gone\n</script>'
        self.assertEqual(self.strip(html), '<script>var s = "<!-- keep -->";\n</script>')

    def test_comments_inside_inline_style_and_script_are_removed(self):
        out = self.strip("<style>/* c */\na{color:red}</style><SCRIPT>// c\nx()</SCRIPT>")
        self.assertEqual(out, "<style>a{color:red}</style><SCRIPT>x()</SCRIPT>")

    def test_non_javascript_script_blocks_are_left_alone(self):
        html = '<script type="application/json">{"a": "/* k */", "u": "http://x//y"}</script>'
        self.assertEqual(self.strip(html), html)
        html = '<script type="text/template"><p>// kept</p></script>'
        self.assertEqual(self.strip(html), html)

    def test_module_scripts_are_stripped(self):
        self.assertEqual(self.strip('<script type="module">// c\nimport a from "./a.js";</script>'),
                         '<script type="module">import a from "./a.js";</script>')

    def test_svg_comments_are_removed(self):
        self.assertEqual(self.strip('<svg><!-- made by a tool --><path d="M0 0"/></svg>'), '<svg><path d="M0 0"/></svg>')


class Sanitising(unittest.TestCase):
    BRIEF = ("# Brief: X\n\nFacts.\n\n## Provided facts\n\n- a\n\n## Prompt\n\n```text\nBuild it.\n```\n\n"
             "For the with-skill condition, prefix the prompt with: `Use the skill.`\n")

    def test_the_prompt_section_is_removed_and_other_sections_stay(self):
        out = bc.strip_prompt_section(self.BRIEF)
        self.assertIn("## Provided facts", out)
        self.assertNotIn("Prompt", out)
        self.assertNotIn("with-skill", out)

    def test_a_section_after_the_prompt_is_kept(self):
        out = bc.strip_prompt_section(self.BRIEF + "\n## Notes\n\nKeep me.\n")
        self.assertIn("Keep me.", out)
        self.assertNotIn("Build it.", out)

    def test_the_real_briefs_lose_the_with_skill_prefix(self):
        for brief in sorted((EVALS / "briefs").glob("*.md")):
            out = bc.strip_prompt_section(brief.read_text(encoding="utf-8"))
            self.assertNotIn("with-skill", out.lower(), brief.name)
            self.assertIn("Provided facts", out, brief.name)

    def test_the_site_check_target_is_removed(self):
        out = bc.sanitize_site_check({"target": "/runs/baseline-1/site", "checks": [1], "blockers": []})
        self.assertEqual(out, {"checks": [1], "blockers": []})


class LeakScan(unittest.TestCase):
    def test_terms_are_found_in_text_and_in_file_names_with_line_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text("<p>fine</p>\n<p>built with the Skill</p>\n", encoding="utf-8")
            (root / "recipe-notes.txt").write_text("nothing", encoding="utf-8")
            (root / "photo.png").write_bytes(b"\x89PNG skill")  # binary files are not read
            found = bc.leak_scan(root, ("skill", "recipe"))
        by_file = {(f["file"], f["line"], f["term"]) for f in found}
        self.assertIn(("index.html", 2, "skill"), by_file)
        self.assertIn(("recipe-notes.txt", 0, "recipe"), by_file)
        self.assertFalse(any(f["file"] == "photo.png" for f in found))

    def test_the_skill_s_own_vocabulary_is_scanned_for(self):
        for term in ("recipe", "big idea", "signature moment", "diverge", "obvious default"):
            self.assertIn(term, bc.LEAK_TERMS)

    def test_baseline_as_a_css_keyword_is_not_a_leak_but_as_a_word_in_content_is(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.css").write_text(
                ".a { align-items: baseline; }\n.b{vertical-align:baseline}\n.c { align-self: first baseline; }\n",
                encoding="utf-8")
            (root / "a.js").write_text("ctx.textBaseline = 'alphabetic'; el.style.alignItems = 'baseline';\n", encoding="utf-8")
            self.assertEqual(bc.leak_scan(root, ("baseline",)), [])
            (root / "b.html").write_text("<p>This is the baseline version of the site.</p>\n", encoding="utf-8")
            (root / "c.md").write_text("align-items: baseline\n", encoding="utf-8")  # not code: still reported
            (root / "d.css").write_text(".x::after { content: 'the baseline run'; }\n", encoding="utf-8")  # a string
            found = {(f["file"], f["term"]) for f in bc.leak_scan(root, ("baseline",))}
        self.assertEqual(found, {("b.html", "baseline"), ("c.md", "baseline"), ("d.css", "baseline")})

    def test_ignored_files_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rubric.md").write_text("the with-skill condition", encoding="utf-8")
            self.assertEqual(bc.leak_scan(root, ("skill",), frozenset({"rubric.md"})), [])


def make_run(root: Path, name: str, html: str, css: str = "", target: str = "") -> dict:
    site = root / "runs" / name / "site"
    site.mkdir(parents=True)
    (site / "index.html").write_text(html, encoding="utf-8")
    if css:
        (site / "styles.css").write_text(css, encoding="utf-8")
    check = root / "out" / name
    (check / "screens").mkdir(parents=True)
    (check / "site-check.json").write_text(json.dumps({"target": target or str(site), "checks": []}), encoding="utf-8")
    (check / "screens" / "320.png").write_bytes(b"png")
    return {"site": f"runs/{name}/site", "check": f"out/{name}"}


def write_manifest(root: Path, runs: list[dict]) -> Path:
    manifest = {"brief": str(EVALS / "briefs" / "studio-portfolio.md"), "runs": runs}
    path = root / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path


class BuildBlindedOutput(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        a = make_run(self.root, "baseline-1", "<!-- the big idea is rings -->\n<p>hello</p>\n")
        b = make_run(self.root, "skill-1", "<p>We value every skill.</p>\n", "/* split-text recipe */\np { margin: 0; }\n")
        self.manifest = write_manifest(self.root, [
            {"condition": "baseline", "run": 1, **a}, {"condition": "with-skill", "run": 1, **b}])

    def tearDown(self):
        self._tmp.cleanup()

    def build(self, seed=1, out="judging"):
        out_dir = self.root / out
        key = bc.build(bc.load_manifest(self.manifest), out_dir, self.root / f"{out}.key.json", seed, bc.LEAK_TERMS,
                       EVALS / "rubric.md")
        return out_dir, key

    def test_layout_and_key_location(self):
        out, key = self.build()
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["README.txt", "site-01", "site-02"])
        self.assertTrue((self.root / "judging.key.json").is_file())
        self.assertFalse(any(p.name.endswith(".key.json") for p in out.rglob("*")))
        for code in key["codes"]:
            for part in ("brief.md", "rubric.md", "site-check.json", "site/index.html", "screens/320.png"):
                self.assertTrue((out / code / part).exists(), f"{code}/{part}")

    def test_the_same_seed_gives_the_same_order_and_seeds_differ(self):
        orders = set()
        for seed in range(12):
            _, key = self.build(seed, out=f"j{seed}")
            orders.add(tuple(key["codes"][c]["condition"] for c in sorted(key["codes"])))
        _, again = self.build(3, out="again")
        _, first = self.build(3, out="first")
        self.assertEqual(again["codes"], first["codes"])
        self.assertEqual(orders, {("baseline", "with-skill"), ("with-skill", "baseline")})

    def test_nothing_inside_the_judged_folder_names_the_condition(self):
        out, _ = self.build()
        for path in out.rglob("*"):
            if not path.is_file() or path.name == "rubric.md":  # the rubric speaks of both conditions in general
                continue
            self.assertNotIn("baseline", path.as_posix().lower())
            text = path.read_text(encoding="utf-8", errors="ignore").lower() if path.suffix != ".png" else ""
            self.assertNotIn("baseline", text, path)
            self.assertNotIn("with-skill", text, path)
            self.assertNotIn("runs/", text, path)

    def test_comments_and_target_and_the_prompt_are_gone(self):
        out, key = self.build()
        everything = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in out.rglob("*")
                               if p.is_file() and p.suffix in {".html", ".css", ".json", ".md"} and p.name != "rubric.md")
        self.assertNotIn("the big idea", everything)
        self.assertNotIn("split-text recipe", everything)
        self.assertNotIn("Build the Hollow Oak", everything)  # the brief's Prompt section
        for code in key["codes"]:
            self.assertNotIn("target", json.loads((out / code / "site-check.json").read_text(encoding="utf-8")))
            self.assertIn("Provided facts", (out / code / "brief.md").read_text(encoding="utf-8"))

    def test_the_site_keeps_its_own_content_and_the_leak_scan_reports_the_visible_word(self):
        out, key = self.build()
        with_skill = next(c for c, v in key["codes"].items() if v["condition"] == "with-skill")
        self.assertIn("We value every skill.", (out / with_skill / "site" / "index.html").read_text(encoding="utf-8"))
        terms = {leak["term"] for leak in key["leaks"][with_skill]}
        self.assertIn("skill", terms)      # real text on the page: reported for a human to judge
        self.assertNotIn("recipe", terms)  # the comment that said it has been removed

    def test_a_non_empty_output_folder_is_refused(self):
        out = self.root / "judging"
        out.mkdir()
        (out / "old.txt").write_text("old", encoding="utf-8")
        with self.assertRaises(bc.ManifestError):
            self.build()

    def test_the_key_may_not_live_inside_the_judged_folder(self):
        with self.assertRaises(bc.ManifestError):
            bc.build(bc.load_manifest(self.manifest), self.root / "judging", self.root / "judging" / "key.json", 1,
                     bc.LEAK_TERMS, None)

    def test_cli_prints_a_summary_and_strict_fails_on_leaks(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = bc.main([str(self.manifest), "--out", str(self.root / "cli"), "--seed", "5"])
        self.assertEqual(code, 0)
        self.assertIn("possible leak", buf.getvalue())
        self.assertIn("answer key", buf.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bc.main([str(self.manifest), "--out", str(self.root / "cli2"), "--strict"]), 1)


class ManifestValidation(unittest.TestCase):
    def test_bad_manifests_are_rejected_with_a_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = make_run(root, "a", "<p>x</p>")
            cases = {
                "no runs": {"brief": str(EVALS / "briefs" / "studio-portfolio.md"), "runs": []},
                "missing brief": {"brief": "nope.md", "runs": [{"condition": "c", "run": 1, **run}]},
                "missing key": {"brief": str(EVALS / "briefs" / "studio-portfolio.md"), "runs": [{"condition": "c", **run}]},
                "duplicate": {"brief": str(EVALS / "briefs" / "studio-portfolio.md"),
                              "runs": [{"condition": "c", "run": 1, **run}, {"condition": "c", "run": 1, **run}]},
                "no site-check": {"brief": str(EVALS / "briefs" / "studio-portfolio.md"),
                                  "runs": [{"condition": "c", "run": 1, "site": run["site"], "check": "runs"}]},
            }
            for label, data in cases.items():
                path = root / "m.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(bc.ManifestError, msg=label):
                    bc.load_manifest(path)


GEOMETRY_JS = """() => Array.from(document.querySelectorAll('body, body *')).map((e) => {
    const r = e.getBoundingClientRect();
    return [e.tagName + (e.id ? '#' + e.id : ''), ...[r.x, r.y, r.width, r.height].map((n) => Math.round(n * 100) / 100)]; })"""


def render(browser, directory: Path) -> dict:
    """Render a site at two widths and return pixels, script output, errors, and the box of every element."""
    import check_site
    out = {}
    server, base = check_site.serve(directory)
    try:
        for width in (1440, 320):
            page = browser.new_page(viewport={"width": width, "height": 700})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"{base}/index.html")
            page.wait_for_timeout(300)
            out[width] = {"png": page.screenshot(full_page=True), "status": page.inner_text("#status"),
                          "inline": page.inner_text("#inline-status"), "errors": errors,
                          "geometry": page.evaluate(GEOMETRY_JS)}
            page.close()
    finally:
        server.shutdown()
        server.server_close()
    return out


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class StrippedSiteRendersIdentically(unittest.TestCase):
    """Comments removed, same site: same script results, same layout, and the same pixels.

    One known and bounded exception, asserted below: a comment inside running text (`a <!-- c -->b`) splits
    a text node in two. Stripping merges them, and Chromium then places the glyphs after the join a subpixel
    differently. Layout is identical, and judges are shown screenshots of the original site, taken before any
    stripping, so this never reaches them.
    """

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        # A variant of the fixture with the one comment that splits running text taken out.
        plain = root / "plain"
        shutil.copytree(FIXTURE, plain)
        html = (plain / "index.html").read_text(encoding="utf-8")
        assert "<!-- hidden -->" in html
        (plain / "index.html").write_text(html.replace("<!-- hidden -->", ""), encoding="utf-8")
        cls.results = {}
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for label, source in (("full", FIXTURE), ("plain", plain)):
                stripped = root / f"{label}-stripped"
                bc.copy_site(source, stripped)
                for name in ("index.html", "styles.css", "main.js"):
                    assert (source / name).read_text(encoding="utf-8") != (stripped / name).read_text(encoding="utf-8"), name
                cls.results[label] = (render(browser, source), render(browser, stripped))
            browser.close()

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_scripts_run_without_errors_and_produce_the_same_output(self):
        for label, (before, after) in self.results.items():
            for width in (1440, 320):
                self.assertEqual(before[width]["errors"], [], label)
                self.assertEqual(after[width]["errors"], [], f"stripping broke a script ({label})")
                self.assertEqual(before[width]["status"], after[width]["status"], label)
                self.assertEqual(before[width]["inline"], after[width]["inline"], label)
        self.assertEqual(self.results["full"][0][1440]["status"],
                         "https://example.com//a | template // not a comment 2 done | true | 1 | true")

    def test_every_element_keeps_its_position_and_size(self):
        for label, (before, after) in self.results.items():
            for width in (1440, 320):
                self.assertEqual(before[width]["geometry"], after[width]["geometry"], f"{label} at {width}px")

    def test_pixels_are_identical_when_no_comment_splits_running_text(self):
        before, after = self.results["plain"]
        for width in (1440, 320):
            self.assertEqual(before[width]["png"], after[width]["png"], f"pixels differ at {width}px")

    def test_the_text_node_merge_artifact_is_real_and_limited_to_that_case(self):
        # Pin the explanation: if this stops being true, the docstring above is stale and should be revisited.
        before, after = self.results["full"]
        self.assertNotEqual(before[1440]["png"], after[1440]["png"])
        self.assertEqual(before[1440]["geometry"], after[1440]["geometry"])


if __name__ == "__main__":
    unittest.main()
