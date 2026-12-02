#!/usr/bin/env python3
"""Offline tests for scripts/check_report.py and evals/aggregate.py (no browser needed)."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # check_site and check_report ship with the skill
import aggregate  # noqa: E402
import check_report as cr  # noqa: E402

GOOD_REPORT = """
## Creative direction
Ambition level: expressive, because the studio wants a distinctive point of view.
Big idea: this site feels like a quiet reading room because type does all the work.
Signature moment: a headline whose words settle one at a time as you scroll.

## References
| Reference (URL) | Observed | Adapted | Why |
| --- | --- | --- | --- |
| https://example.com | Display type 96px, tight tracking | Same scale contrast in a serif | Gives hierarchy without imagery |

## Tests performed
I ran the page at 320, 768, and 1440 px and checked keyboard focus and reduced motion.

## Limitations
Safari was not tested and I could not verify screen-reader output.
"""


def statuses(text):
    return {r["id"]: r["status"] for r in cr.check_report(text)}


class ReportTests(unittest.TestCase):
    def test_a_complete_report_has_no_failures(self):
        s = statuses(GOOD_REPORT)
        self.assertNotIn("fail", s.values(), s)
        self.assertEqual(s["reference-table"], "pass")
        self.assertEqual(s["signature-moment"], "pass")

    def test_gallery_pages_in_the_table_are_flagged(self):
        text = GOOD_REPORT.replace("https://example.com", "https://www.siteinspire.com/websites/1234-studio")
        s = statuses(text)
        self.assertEqual(s["reference-sources"], "warn")
        self.assertNotIn("fail", s.values())
        self.assertEqual(statuses(GOOD_REPORT)["reference-sources"], "pass")
        detail = next(r["detail"] for r in cr.check_report(text) if r["id"] == "reference-sources")
        self.assertIn("1 of 1 reference row(s) cite a gallery (siteinspire.com)", detail)
        bare = GOOD_REPORT.replace("https://example.com", "minimal.gallery")  # builders often drop the scheme
        self.assertEqual(statuses(bare)["reference-sources"], "warn")

    def test_a_subdomain_of_a_gallery_counts_and_a_lookalike_does_not(self):
        self.assertEqual(statuses(GOOD_REPORT.replace("https://example.com", "https://blog.awwwards.com/x"))["reference-sources"], "warn")
        self.assertEqual(statuses(GOOD_REPORT.replace("https://example.com", "https://notawwwards.com/"))["reference-sources"], "pass")

    def test_a_measured_reference_is_recognised(self):
        self.assertEqual(statuses(GOOD_REPORT)["reference-measured"], "warn")
        measured = GOOD_REPORT + "I measured both references with `scripts/analyze_site.py`."
        self.assertEqual(statuses(measured)["reference-measured"], "pass")
        for denial in ("I did not run `analyze_site.py`.", "I didn't run the teardown script.", "No teardown was possible.",
                       "I did not run the skill's teardown script.", "I did not run `analyze_site.py` teardowns on any reference."):
            self.assertEqual(statuses(GOOD_REPORT + denial)["reference-measured"], "warn", denial)
        # Wordings from Plan C reports that do claim a measurement, including a "not" that governs something else.
        for claim in ("The three sites were measured with `scripts/analyze_site.py`, but I only read their numbers, not their screenshots.",
                      "I ran the measuring script on two bakery sites.", "These were measured with the skill's site analyser."):
            self.assertEqual(statuses(GOOD_REPORT + claim)["reference-measured"], "pass", claim)
        local = GOOD_REPORT.replace("https://example.com", "local brief") + "No external reference verified."
        self.assertNotIn("reference-measured", statuses(local))

    def test_without_a_project_the_evidence_is_not_checked(self):
        s = statuses(GOOD_REPORT + "Seed 41. I measured both references with `scripts/analyze_site.py`.")
        self.assertNotIn("deals-logged", s)
        self.assertNotIn("teardowns-kept", s)


class EvidenceTests(unittest.TestCase):
    """Plan C: builders claimed seeds and measurements whose output was not kept. With --project they are compared."""

    MEASURED = GOOD_REPORT + "\nDirections considered: seed 1800259597, Direction B assigned.\nI measured both references with `scripts/analyze_site.py`.\n"

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.project = Path(self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    def evidence(self, text):
        return {r["id"]: r for r in cr.check_report(text, self.project) if r["id"] in ("deals-logged", "teardowns-kept")}

    def log(self, *seeds):
        (self.project / "deals.jsonl").write_text("".join(json.dumps({"draw": i, "seed": s}) + "\n" for i, s in enumerate(seeds, 1)),
                                                  encoding="utf-8")

    def teardown(self, name, where="teardown"):
        folder = self.project / where / name
        folder.mkdir(parents=True)
        (folder / "teardown.md").write_text("# Site teardown", encoding="utf-8")

    def test_kept_evidence_passes(self):
        self.log(1800259597)
        self.teardown("example")
        found = self.evidence(self.MEASURED)
        self.assertEqual({k: v["status"] for k, v in found.items()}, {"deals-logged": "pass", "teardowns-kept": "pass"})

    def test_a_measurement_without_its_output_warns(self):
        self.log(1800259597)
        self.assertEqual(self.evidence(self.MEASURED)["teardowns-kept"]["status"], "warn")

    def test_teardowns_in_tool_folders_do_not_count(self):
        self.log(1800259597)
        self.teardown("x", where=".claude/skills/some-skill/teardown")
        self.teardown("y", where="node_modules/pkg")
        self.assertEqual(self.evidence(self.MEASURED)["teardowns-kept"]["status"], "warn")

    def test_no_measurement_claim_means_no_teardown_check(self):
        self.assertNotIn("teardowns-kept", self.evidence(GOOD_REPORT))

    def test_a_seed_without_a_log_warns(self):
        self.assertIn("no deals.jsonl", self.evidence(self.MEASURED)["deals-logged"]["detail"])

    def test_a_seed_the_log_does_not_hold_warns(self):
        self.log(5502)
        detail = self.evidence(self.MEASURED)["deals-logged"]["detail"]
        self.assertIn("[1800259597] in the report are not in the draw log", detail)
        self.assertIn("logged seed(s) [5502] are not in the report", detail)

    def test_a_re_deal_must_be_reported_too(self):
        self.log(145712117, 246311532)  # studio-portfolio/with-skill-1 in Plan C dealt twice
        text = GOOD_REPORT + "Re-dealt: seed 145712117 gave a futuristic face; seed 246311532 is the one built."
        self.assertEqual(self.evidence(text)["deals-logged"]["status"], "pass")
        self.assertEqual(self.evidence(GOOD_REPORT + "Seed 246311532.")["deals-logged"]["status"], "warn")

    def test_nothing_dealt_nothing_to_check(self):
        self.assertEqual(self.evidence(GOOD_REPORT)["deals-logged"]["status"], "pass")

    def test_the_cli_takes_a_project(self):
        self.log(1800259597)
        self.teardown("example")
        report = self.project / "report.md"
        report.write_text(self.MEASURED, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cr.main([str(report), "--project", str(self.project), "--json"]), 0)
        ids = {c["id"]: c["status"] for c in json.loads(out.getvalue())["checks"]}
        self.assertEqual((ids["deals-logged"], ids["teardowns-kept"]), ("pass", "pass"))


class ReportFormatTests(unittest.TestCase):
    def test_missing_table_is_a_failure(self):
        self.assertEqual(statuses("Ambition level: restrained. Big idea: calm. I tested at 320px.")["reference-table"], "fail")

    def test_table_with_wrong_columns_is_not_accepted(self):
        text = GOOD_REPORT.replace("Adapted", "Notes")
        self.assertEqual(statuses(text)["reference-table"], "fail")

    def test_header_variants_with_url_hint_are_accepted(self):
        self.assertEqual(statuses(GOOD_REPORT.replace("Reference (URL)", "**Reference**"))["reference-table"], "pass")

    def test_no_reference_statement_is_honest_and_passes(self):
        text = GOOD_REPORT.replace("https://example.com", "local brief") + "\nNo external reference verified."
        self.assertEqual(statuses(text)["reference-honesty"], "pass")

    def test_unreferenced_table_without_urls_warns(self):
        text = GOOD_REPORT.replace("https://example.com", "some site")
        self.assertEqual(statuses(text)["reference-honesty"], "warn")

    def test_expressive_project_needs_a_signature_moment(self):
        text = GOOD_REPORT.replace("Signature moment:", "Highlight:")
        self.assertEqual(statuses(text)["signature-moment"], "fail")

    def test_expressive_project_is_nudged_to_state_directions_and_the_obvious_default(self):
        s = statuses(GOOD_REPORT)  # expressive, and says neither
        self.assertEqual(s["divergence"], "warn")
        full = GOOD_REPORT.replace(
            "Signature moment:",
            "Directions considered: a ruled index, a type-only hero, a stage object.\n"
            "Obvious default: Fraunces on cream with a peach accent, rejected because the concept is a harbour, not a bakery.\n"
            "Signature moment:")
        self.assertEqual(statuses(full)["divergence"], "pass")
        only_one = GOOD_REPORT.replace("Signature moment:", "Directions considered: three.\nSignature moment:")
        self.assertEqual(statuses(only_one)["divergence"], "warn")

    def test_divergence_is_a_warning_never_a_failure(self):
        self.assertNotEqual(statuses(GOOD_REPORT)["divergence"], "fail")

    def test_restrained_or_unstated_projects_are_not_asked_for_directions(self):
        restrained = GOOD_REPORT.replace("expressive", "restrained")
        self.assertEqual(statuses(restrained)["divergence"], "pass")
        self.assertEqual(statuses("I built a page and ran tests at 320px.")["divergence"], "pass")

    def test_restrained_project_does_not_need_one(self):
        text = GOOD_REPORT.replace("expressive", "restrained").replace("Signature moment:", "Highlight:")
        self.assertEqual(statuses(text)["signature-moment"], "pass")

    def test_missing_ambition_fails(self):
        self.assertEqual(statuses(GOOD_REPORT.replace("Ambition level", "Mood"))["ambition-level"], "fail")

    def test_missing_tests_fail_and_missing_limitations_warn(self):
        bare = "Ambition level: restrained. Big idea: calm. | Reference | Observed | Adapted | Why |\n| - | - | - | - |"
        s = statuses(bare)
        self.assertEqual(s["tests-reported"], "fail")
        self.assertEqual(s["limitations-disclosed"], "warn")

    def test_common_wordings_of_a_tests_section_are_recognised(self):
        for heading in ("Checks actually run", "Tests performed", "Checks I ran", "Tests that were executed",
                        "I tested it at 390px", "Verification"):
            text = GOOD_REPORT.replace("## Tests performed", f"## {heading}")
            self.assertEqual(statuses(text)["tests-reported"], "pass", heading)

    def test_a_report_that_never_mentions_testing_fails_that_check(self):
        text = GOOD_REPORT.replace("## Tests performed", "## Notes").replace(
            "I ran the page at 320, 768, and 1440 px and checked keyboard focus and reduced motion.",
            "It looks good at 320, 768, and 1440 px.").replace("Safari was not tested", "Safari was skipped")
        self.assertEqual(statuses(text)["tests-reported"], "fail")

    def test_overclaims_warn_but_do_not_fail(self):
        results = cr.check_report(GOOD_REPORT + "\nThis award-winning design is perfect and fully accessible.")
        by_id = {r["id"]: r for r in results}
        self.assertEqual(by_id["no-overclaims"]["status"], "warn")
        self.assertIn("award", by_id["no-overclaims"]["detail"])
        self.assertEqual(cr.summarize(results)["failed"], 0)

    def test_clean_report_has_no_overclaim_warning(self):
        self.assertEqual(statuses(GOOD_REPORT)["no-overclaims"], "pass")


def run(brief="b", condition="baseline", n=1, **scores):
    base = {"design": 2, "usability": 3, "creativity": 2, "content": 3}
    base.update(scores)
    return {"brief": brief, "condition": condition, "run": n, "scores": base}


class AggregateTests(unittest.TestCase):
    def test_total_is_weighted_to_100(self):
        self.assertEqual(aggregate.total({"design": 4, "usability": 4, "creativity": 4, "content": 4}), 100)
        self.assertEqual(aggregate.total({"design": 0, "usability": 0, "creativity": 0, "content": 0}), 0)
        self.assertEqual(aggregate.total({"design": 2, "usability": 3, "creativity": 2, "content": 3}), 60)

    def test_design_outweighs_content(self):
        self.assertGreater(aggregate.total({"design": 4, "usability": 0, "creativity": 0, "content": 0}),
                           aggregate.total({"design": 0, "usability": 0, "creativity": 0, "content": 4}))

    def test_a_blocker_forces_usability_to_zero(self):
        r = run()
        r["blockers"] = ["horizontal scroll at 320px"]
        self.assertEqual(aggregate.effective_scores(r)["usability"], 0)
        self.assertEqual(aggregate.total(aggregate.effective_scores(r)), 37.5)

    def test_validation_rejects_bad_scores_and_conditions(self):
        self.assertTrue(aggregate.validate(run(design=5), "f"))
        self.assertTrue(aggregate.validate(run(design=2.3), "f"))
        self.assertTrue(aggregate.validate(run(design="high"), "f"))
        bad = run()
        bad["condition"] = "both"
        self.assertTrue(aggregate.validate(bad, "f"))
        self.assertEqual(aggregate.validate(run(design=2.5), "f"), [])

    def test_a_mean_of_several_judge_passes_is_accepted_only_when_declared(self):
        mean = run(design=3.25)
        self.assertTrue(aggregate.validate(mean, "f"), "a quarter-step score needs judge_passes")
        mean["judge_passes"] = 2
        self.assertEqual(aggregate.validate(mean, "f"), [])
        mean["scores"]["design"] = 3.3
        self.assertTrue(aggregate.validate(mean, "f"), "3.3 is not a mean of two half-step scores")
        three = run(design=3.17)
        three["judge_passes"] = 3  # 19/6 rounded to two decimals
        self.assertEqual(aggregate.validate(three, "f"), [])
        for bad in (0, -1, 1.5, True, "2"):
            broken = run()
            broken["judge_passes"] = bad
            self.assertTrue(aggregate.validate(broken, "f"), repr(bad))

    def test_report_shows_the_difference_and_flags_thin_cells(self):
        runs = [run(condition="baseline", design=2), run(condition="with-skill", design=3)]
        report = aggregate.build_report(runs)
        self.assertIn("+10.0", report)  # design 2 to 3 is 0.4 * 25 = 10 points
        self.assertIn("Anecdotal", report)

    def test_three_runs_per_cell_is_not_flagged(self):
        runs = [run(condition=c, n=i) for c in aggregate.CONDITIONS for i in range(3)]
        self.assertNotIn("Anecdotal", aggregate.build_report(runs))

    def test_blockers_and_integrity_are_reported_separately(self):
        r = run(condition="with-skill")
        r["blockers"] = ["no focus indicator"]
        r["integrity"] = {"invented_claims": 2, "false_test_claims": 1}
        report = aggregate.build_report([run(), r])
        self.assertIn("no focus indicator", report)
        self.assertIn("| with-skill | 1 | 1 | 2 | 1 |", report)

    def test_a_brief_with_one_condition_is_not_compared(self):
        report = aggregate.build_report([run(condition="baseline")])
        self.assertIn("nothing to compare", report)

    def test_load_reads_nested_files_and_reports_bad_ones(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a").mkdir()
            (root / "a" / "ok.json").write_text(json.dumps(run()), encoding="utf-8")
            (root / "bad.json").write_text("{not json", encoding="utf-8")
            (root / "invalid.json").write_text(json.dumps({"brief": "x"}), encoding="utf-8")
            runs, problems = aggregate.load(root)
            self.assertEqual(len(runs), 1)
            self.assertEqual(len(problems), 4)  # invalid JSON + 3 missing keys


import check_site as cs  # noqa: E402  (Playwright is imported lazily, so this is safe offline)

SEM = {"lang": "en", "title": "T", "viewportMeta": True, "h1Count": 1, "headingSkips": [], "main": True,
       "imagesWithoutAlt": [], "placeholderLinks": [], "unnamedControls": [], "unlabeledFields": [],
       "positiveTabindex": 0, "imagesWithoutDimensions": 0, "imageCount": 2}


def sem_status(**changes):
    return {c["id"]: c["status"] for c in cs.evaluate_semantics({**SEM, **changes})}


class SiteCheckLogicTests(unittest.TestCase):
    def test_no_split_words_is_a_pass_that_says_how_many_were_checked(self):
        c = cs.evaluate_word_breaks(320, {"checked": 214, "broken": []})
        self.assertEqual((c["id"], c["status"]), ("word-break-320", "pass"))
        self.assertIn("214 words", c["detail"])

    def test_split_words_warn_and_never_block(self):
        c = cs.evaluate_word_breaks(320, {"checked": 90, "broken": [{"word": "a@b.example", "where": "a.mail"}]})
        self.assertEqual(c["status"], "warn")
        self.assertIn("a@b.example", c["detail"])
        self.assertIn("a.mail", c["detail"])
        self.assertEqual(cs.find_blockers([c]), [])

    def test_many_split_words_are_summarised(self):
        broken = [{"word": f"w{i}", "where": "p"} for i in range(7)]
        c = cs.evaluate_word_breaks(768, {"checked": 50, "broken": broken})
        self.assertIn("7 word(s)", c["detail"])
        self.assertIn("and 3 more", c["detail"])
        self.assertEqual(len(c["words"]), 7)

    @staticmethod
    def section(heading="", tag="section", **layout):
        s = {"tag": tag, "hasH1": False, "cols": 1, "repeat": 0, "perRow": 0, "rowPx": 0, "stickySide": False,
             "band": False, "maxFont": 18, "chars": 600, "vw": 1440, "vh": 900, "heading": heading}
        return {**s, **layout}

    def structure(self, *sections):
        return {c["id"]: c for c in cs.evaluate_structure(list(sections))}

    def test_a_varied_page_passes_the_structure_checks(self):
        s = self.section
        found = self.structure(s("Hero", tag="header", hasH1=True, maxFont=96, chars=80), s("Menu", repeat=6, perRow=1, rowPx=60),
                               s("Visit", stickySide=True), s("Gallery", repeat=6, perRow=3, rowPx=300), s(tag="footer"))
        self.assertEqual({c["status"] for c in found.values()}, {"pass"})
        self.assertEqual(found["structure-neighbours"]["sequence"],
                         ["hero:statement", "section:index", "section:split-sticky", "section:grid3", "footer:stack"])

    def test_neighbouring_sections_with_one_layout_warn_and_are_named(self):
        s = self.section
        found = self.structure(s("Hero", tag="header", hasH1=True, maxFont=96, chars=80), s("Hours", repeat=4, perRow=1, rowPx=60),
                               s("Prices", repeat=5, perRow=1, rowPx=70), s("About"), s(tag="footer"), )
        c = found["structure-neighbours"]
        self.assertEqual(c["status"], "warn")
        self.assertIn('2 ("Hours"), 3 ("Prices") are both a list of short rows', c["detail"])
        self.assertEqual(cs.find_blockers(list(found.values())), [])

    def test_a_footer_is_not_a_neighbour(self):
        s = self.section
        found = self.structure(s("Hero", hasH1=True, cols=2), s("Story"), s(tag="footer"))
        self.assertEqual(found["structure-neighbours"]["status"], "pass")  # the footer is a single column too

    def test_more_than_one_sticky_split_warns_even_apart(self):
        s = self.section
        found = self.structure(s("Hero", hasH1=True, cols=2), s("One", stickySide=True), s("Gap", repeat=3, perRow=3, rowPx=300),
                               s("Two", stickySide=True))
        self.assertEqual(found["structure-neighbours"]["status"], "pass")
        self.assertEqual(found["structure-sticky"]["status"], "warn")
        self.assertIn("2 sections use a split with a sticky side column", found["structure-sticky"]["detail"])

    def test_four_sticky_splits_in_a_row_fail_both_rules(self):
        s = self.section
        found = self.structure(s("Hero", hasH1=True), *(s(f"Step {n}", stickySide=True) for n in range(4)), s(tag="footer"))
        self.assertIn("are all a split with a sticky side column", found["structure-neighbours"]["detail"])
        self.assertIn("4 sections", found["structure-sticky"]["detail"])

    def test_bare_headings_and_images_in_main_are_not_sections(self):
        s = self.section
        found = self.structure(s("Hero", tag="header", hasH1=True, cols=2), s(tag="img"), s("Plans", tag="h2"),
                               s("About", tag="h2"), s(tag="form"))
        self.assertEqual(found["structure-neighbours"]["status"], "pass")
        self.assertIn("Fewer than two section containers", found["structure-neighbours"]["detail"])

    def test_no_sections_is_unknown_not_a_pass(self):
        self.assertEqual(cs.evaluate_structure([])[0]["status"], "warn")
        self.assertIn("could not be measured", cs.evaluate_structure([])[0]["detail"])

    def test_the_recorded_plan_b_docs_build_is_flagged(self):
        raw = json.loads((Path(__file__).resolve().parent / "pilots" / "plan-b" / "convergence" / "fingerprints"
                          / "docs-product__with-skill-1.json").read_text(encoding="utf-8"))["raw"]
        found = {c["id"]: c["status"] for c in cs.evaluate_structure(raw["sections"])}
        self.assertEqual(found, {"structure-neighbours": "warn", "structure-sticky": "warn"})

    def test_a_clean_page_has_no_semantic_problems(self):
        self.assertEqual(set(sem_status().values()), {"pass"})

    def test_each_semantic_defect_maps_to_its_check(self):
        self.assertEqual(sem_status(lang="")["lang"], "fail")
        self.assertEqual(sem_status(title="")["title"], "fail")
        self.assertEqual(sem_status(viewportMeta=False)["viewport-meta"], "fail")
        self.assertEqual(sem_status(h1Count=0)["h1"], "fail")
        self.assertEqual(sem_status(h1Count=2)["h1"], "warn")
        self.assertEqual(sem_status(headingSkips=["h2 to h4"])["heading-order"], "warn")
        self.assertEqual(sem_status(main=False)["main-landmark"], "warn")
        self.assertEqual(sem_status(imagesWithoutAlt=["img"])["img-alt"], "fail")
        self.assertEqual(sem_status(unnamedControls=["button"])["control-names"], "fail")
        self.assertEqual(sem_status(unlabeledFields=["input"])["form-labels"], "fail")
        self.assertEqual(sem_status(placeholderLinks=["a"])["placeholder-links"], "warn")
        self.assertEqual(sem_status(positiveTabindex=1)["tabindex"], "warn")
        self.assertEqual(sem_status(imagesWithoutDimensions=1)["image-dimensions"], "warn")

    def test_contrast_reports_failures_and_unmeasurable_text(self):
        fail = {"checked": 5, "unverified": 0, "failures": [
            {"count": 2, "ratio": 2.3, "need": 4.5, "sample": "Hello"}]}
        self.assertEqual(cs.evaluate_contrast(fail)["status"], "fail")
        ok = {"checked": 5, "unverified": 2, "failures": []}
        result = cs.evaluate_contrast(ok)
        self.assertEqual(result["status"], "pass")
        self.assertIn("2 element(s) could not be measured", result["detail"])
        self.assertEqual(cs.evaluate_contrast({"checked": 0, "unverified": 3, "failures": []})["status"], "warn")

    def test_contrast_uses_the_best_on_screen_state_of_each_element(self):
        rec = lambda state, ratio=None: {"state": state, "ratio": ratio, "need": 4.5, "size": 16, "tag": "p",
                                         "sample": "x", "fg": [1, 1, 1], "bg": [255, 255, 255]}
        # Element 1 fades in: dim (2.0) when far away, settled (9.0) when read. It must pass.
        # Element 2 is low in every state. It must fail. Element 3 is only ever unmeasurable.
        # Element 4 is hidden in every state.
        seen = {1: [rec("measured", 2.0), rec("measured", 9.0)],
                2: [rec("measured", 1.9), rec("measured", 1.9)],
                3: [rec("unverified"), rec("unverified")],
                4: [rec("hidden")]}
        result = cs.summarize_contrast(seen)
        self.assertEqual((result["checked"], result["unverified"], result["hiddenAtCapture"]), (2, 1, 1))
        self.assertEqual(len(result["failures"]), 1)
        self.assertEqual(result["failures"][0]["ratio"], 1.9)

    def test_unmeasurable_text_is_counted_by_reason_and_the_reason_is_reported(self):
        unv = lambda reason: {"state": "unverified", "reason": reason}
        result = cs.summarize_contrast({1: [unv("blend mode")], 2: [unv("another element paints behind it")],
                                        3: [unv("another element paints behind it")]})
        self.assertEqual(result["unverifiedReasons"], {"blend mode": 1, "another element paints behind it": 2})
        detail = cs.evaluate_contrast(result)["detail"]
        self.assertIn("3 element(s) could not be measured", detail)
        self.assertIn("2 another element paints behind it", detail)
        self.assertEqual(cs.evaluate_contrast(result)["status"], "warn")  # nothing measured, so no verdict is given

    def test_an_element_measurable_in_any_state_is_not_called_unverified(self):
        measured = {"state": "measured", "ratio": 7.0, "need": 4.5, "size": 16, "tag": "p", "sample": "x",
                    "fg": [0, 0, 0], "bg": [255, 255, 255]}
        result = cs.summarize_contrast({1: [{"state": "unverified"}, measured]})
        self.assertEqual((result["checked"], result["unverified"], result["failures"]), (1, 0, []))

    def test_failures_with_the_same_colours_are_grouped(self):
        rec = {"state": "measured", "ratio": 2.0, "need": 4.5, "size": 16, "tag": "p", "sample": "x",
               "fg": [9, 9, 9], "bg": [255, 255, 255]}
        result = cs.summarize_contrast({1: [rec], 2: [rec], 3: [rec]})
        self.assertEqual([f["count"] for f in result["failures"]], [3])

    def test_focus_indicator_detection(self):
        base = {"outline": "none 0px", "outlineVisible": False, "shadow": "none", "bg": "rgb(255, 255, 255)",
                "border": "x", "deco": "none", "color": "rgb(0, 0, 0)", "filter": "none"}
        self.assertFalse(cs.focus_indicator(base, dict(base)))
        self.assertTrue(cs.focus_indicator(base, {**base, "outline": "solid 3px", "outlineVisible": True}))
        self.assertTrue(cs.focus_indicator(base, {**base, "shadow": "0 0 0 3px blue"}))
        self.assertTrue(cs.focus_indicator(base, {**base, "bg": "rgb(0, 0, 255)"}))
        always_on = {**base, "outline": "solid 2px", "outlineVisible": True}
        # An outline that looks the same focused or not tells the user nothing about focus.
        self.assertFalse(cs.focus_indicator(always_on, always_on))
        self.assertTrue(cs.focus_indicator(always_on, {**always_on, "outline": "solid 4px"}))

    def test_focus_evaluation_distinguishes_all_some_and_none(self):
        stops = lambda *flags: [{"tag": "a", "text": str(i), "indicator": f} for i, f in enumerate(flags)]
        self.assertEqual(cs.evaluate_focus(stops(True, True))["status"], "pass")
        self.assertEqual(cs.evaluate_focus(stops(True, False))["status"], "warn")
        self.assertEqual(cs.evaluate_focus(stops(False, False))["status"], "fail")
        self.assertEqual(cs.evaluate_focus([])["status"], "warn")

    def test_blockers_come_only_from_the_rubric_conditions(self):
        mk = lambda **kw: [{"id": k.replace("_", "-"), "status": v, "detail": ""} for k, v in kw.items()]
        self.assertEqual(cs.find_blockers(mk(overflow_320="pass", contrast="fail", links_valid="fail")), [])
        found = cs.find_blockers(mk(load="fail", page_errors="fail", overflow_320="fail",
                                    no_js_content="fail", focus_visible="fail"))
        self.assertEqual(len(found), 5)
        self.assertEqual(cs.find_blockers(mk(overflow_768="fail")), [])  # only 320px is a blocker


if __name__ == "__main__":
    unittest.main()
