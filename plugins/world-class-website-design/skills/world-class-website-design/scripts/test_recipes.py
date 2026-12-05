#!/usr/bin/env python3
"""Browser tests for the recipe demos in references/recipes/demos.

Each recipe is checked in a real Chromium for its default behavior, its
reduced-motion behavior, its mobile/touch fallback, and what happens when
JavaScript or an API is missing. The recipe pinned-sequence loads GSAP from
cdnjs, so that test needs network access.

Requires: pip install playwright && python3 -m playwright install chromium
Without Playwright the whole module is skipped, so the offline CI job stays green.

    python3 -m unittest scripts.test_recipes -v
"""
from __future__ import annotations

import contextlib
import functools
import http.server
import re
import struct
import threading
import unittest
import zlib
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover - exercised only where Playwright is absent
    sync_playwright = None

DEMOS = Path(__file__).resolve().parents[1] / "references" / "recipes" / "demos"
DESKTOP = {"width": 1440, "height": 900}
PHONE = {"width": 390, "height": 844}

_server = _pw = _browser = None
_base = ""


def setUpModule():
    global _server, _pw, _browser, _base
    if sync_playwright is None:
        raise unittest.SkipTest("Playwright is not installed")

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(DEMOS))
    _server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=_server.serve_forever, daemon=True).start()
    _base = f"http://127.0.0.1:{_server.server_address[1]}"
    _pw = sync_playwright().start()
    _browser = _pw.chromium.launch()


def tearDownModule():
    if _browser:
        _browser.close()
    if _pw:
        _pw.stop()
    if _server:
        _server.shutdown()


@contextlib.contextmanager
def opened(name, viewport=DESKTOP, reduced=False, mobile=False, js=True, init_script=None, goto=True):
    """Open a demo; fail the test on any console error, page error or failed request."""
    ctx = _browser.new_context(
        viewport=viewport,
        reduced_motion="reduce" if reduced else "no-preference",
        is_mobile=mobile, has_touch=mobile, java_script_enabled=js,
    )
    if init_script:
        ctx.add_init_script(init_script)
    page = ctx.new_page()
    problems: list[str] = []
    page.on("pageerror", lambda e: problems.append(f"pageerror: {e}"))
    page.on("console", lambda m: m.type == "error" and problems.append(f"console error: {m.text}"))
    page.on("requestfailed", lambda r: problems.append(f"request failed: {r.url}"))
    if goto:
        page.goto(f"{_base}/{name}.html", wait_until="load")
    try:
        yield page
        assert not problems, f"{name}: " + "; ".join(problems)
    finally:
        ctx.close()


def style(page, selector, prop, index=0):
    return page.evaluate(
        "([s, p, i]) => getComputedStyle(document.querySelectorAll(s)[i])[p]", [selector, prop, index]
    )


def matrix(transform):
    """Parse a computed `transform` into (a, b, c, d, tx, ty); 'none' is the identity."""
    if transform in ("none", ""):
        return (1, 0, 0, 1, 0, 0)
    nums = [float(n) for n in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?", transform.split("(", 1)[1])]
    return tuple(nums[:6]) if len(nums) == 6 else (nums[0], nums[1], nums[4], nums[5], nums[12], nums[13])


def no_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")


class EveryDemo(unittest.TestCase):
    def test_loads_cleanly_without_horizontal_overflow(self):
        for demo in sorted(DEMOS.glob("*.html")):
            for size in (DESKTOP, PHONE):
                with self.subTest(demo=demo.stem, width=size["width"]):
                    with opened(demo.stem, viewport=size, mobile=size is PHONE) as page:
                        page.wait_for_timeout(300)
                        self.assertTrue(no_overflow(page), "page scrolls sideways")


class SplitText(unittest.TestCase):
    def test_screen_readers_get_the_real_heading_text(self):
        with opened("split-text-reveal") as page:
            self.assertIn('heading "Make it unforgettable"', page.locator("h1").aria_snapshot())

    def test_words_wait_below_the_fold_then_arrive_on_scroll(self):
        with opened("split-text-reveal") as page:
            self.assertNotEqual(style(page, "#second .word-inner", "transform"), "none")
            page.locator("#second").scroll_into_view_if_needed()
            page.locator("#second").evaluate("el => el.scrollIntoView({block: 'center'})")
            page.wait_for_function(
                "getComputedStyle(document.querySelector('#second .word-inner:last-child') "
                "|| document.querySelector('#second .word-inner')).transform === 'none'", timeout=4000)
            page.wait_for_timeout(1500)
            self.assertEqual(style(page, "#second .word-inner", "transform", 0), "none")

    def test_reduced_motion_shows_all_words_immediately(self):
        with opened("split-text-reveal", reduced=True) as page:
            count = page.evaluate("document.querySelectorAll('.word-inner').length")
            self.assertGreater(count, 0)
            for i in range(count):
                self.assertEqual(style(page, ".word-inner", "transform", i), "none")

    def test_without_javascript_the_heading_is_plain_visible_text(self):
        with opened("split-text-reveal", js=False) as page:
            self.assertEqual(page.inner_text("h1").strip(), "Make it unforgettable")
            self.assertEqual(page.locator(".word").count(), 0)


class MaskReveal(unittest.TestCase):
    def test_image_is_clipped_until_scrolled_into_view(self):
        with opened("mask-image-reveal") as page:
            self.assertIn("100%", style(page, ".reveal-mask img", "clipPath"))
            page.evaluate("document.querySelector('.reveal-mask').scrollIntoView({block: 'center'})")
            page.wait_for_function(
                "/^inset\\(0(px)?\\)$/.test(getComputedStyle(document.querySelector('.reveal-mask img')).clipPath)",
                timeout=4000)

    def test_reduced_motion_and_no_js_never_hide_the_image(self):
        with opened("mask-image-reveal", reduced=True) as page:
            self.assertEqual(style(page, ".reveal-mask img", "clipPath"), "none")
        with opened("mask-image-reveal", js=False) as page:
            self.assertEqual(style(page, ".reveal-mask img", "clipPath"), "none")


class MagneticButton(unittest.TestCase):
    def _near_and_far(self, page):
        box = page.locator(".magnetic").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page.mouse.move(cx + 40, cy + 10)
        page.wait_for_timeout(150)
        pulled = style(page, ".magnetic", "transform")
        page.mouse.move(cx + 600, cy + 300)
        page.wait_for_timeout(1000)
        return pulled, style(page, ".magnetic", "transform")

    def test_button_follows_a_nearby_mouse_and_returns_when_it_leaves(self):
        with opened("magnetic-button") as page:
            pulled, released = self._near_and_far(page)
            self.assertNotEqual(pulled, "none")
            self.assertEqual(released, "none")

    def test_pull_is_proportional_and_does_not_run_away(self):
        with opened("magnetic-button") as page:
            box = page.locator(".magnetic").bounding_box()
            cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            for _ in range(20):  # a feedback bug would make the offset grow with every move
                page.mouse.move(cx + 40, cy)
                page.wait_for_timeout(30)
            page.wait_for_timeout(700)
            tx = matrix(style(page, ".magnetic", "transform"))[4]
            self.assertAlmostEqual(tx, 40 * 0.25, delta=1.5)

    def test_reduced_motion_and_touch_never_move_it(self):
        with opened("magnetic-button", reduced=True) as page:
            pulled, _ = self._near_and_far(page)
            self.assertEqual(pulled, "none")
        with opened("magnetic-button", viewport=PHONE, mobile=True) as page:
            pulled, _ = self._near_and_far(page)
            self.assertEqual(pulled, "none")


class Marquee(unittest.TestCase):
    def test_runs_pauses_on_hover_and_loops_by_one_track_width(self):
        with opened("marquee") as page:
            self.assertEqual(style(page, ".marquee-track", "animationName"), "marquee")
            first = matrix(style(page, ".marquee-track", "transform"))[4]
            page.wait_for_timeout(500)
            second = matrix(style(page, ".marquee-track", "transform"))[4]
            self.assertLess(second, first, "track is not moving left")
            page.hover(".marquee")
            self.assertEqual(style(page, ".marquee-track", "animationPlayState"), "paused")

    def test_duplicate_track_is_hidden_from_assistive_technology(self):
        with opened("marquee") as page:
            self.assertEqual(page.locator(".marquee-track[aria-hidden='true']").count(), 1)
            self.assertEqual(page.locator("ul:not([aria-hidden])").count(), 1)

    def test_reduced_motion_stops_it_and_drops_the_duplicate(self):
        with opened("marquee", reduced=True) as page:
            self.assertEqual(style(page, ".marquee-track", "animationName"), "none")
            self.assertEqual(style(page, ".marquee-track", "display", 1), "none")
            self.assertEqual(style(page, ".marquee", "overflowX"), "auto")


class ScrollDrivenCss(unittest.TestCase):
    def test_progress_bar_tracks_scroll_and_cards_fade_in(self):
        with opened("scroll-driven-css") as page:
            self.assertAlmostEqual(matrix(style(page, ".sd-progress", "transform"))[0], 0, delta=0.05)
            self.assertLess(float(style(page, "#late", "opacity")), 1)
            page.evaluate("scrollTo(0, (document.documentElement.scrollHeight - innerHeight) / 2)")
            page.wait_for_timeout(300)
            half = matrix(style(page, ".sd-progress", "transform"))[0]
            self.assertAlmostEqual(half, 0.5, delta=0.08)
            page.evaluate("document.querySelector('#late').scrollIntoView({block: 'center'})")
            page.wait_for_timeout(300)
            self.assertEqual(float(style(page, "#late", "opacity")), 1.0)

    def test_reduced_motion_shows_content_and_applies_no_animation(self):
        with opened("scroll-driven-css", reduced=True) as page:
            self.assertEqual(style(page, "#late", "animationName"), "none")
            self.assertEqual(float(style(page, "#late", "opacity")), 1.0)
            self.assertEqual(style(page, ".sd-progress", "animationName"), "none")


class PinnedSequence(unittest.TestCase):
    def _opacities(self, page):
        return [round(float(style(page, "[data-step]", "opacity", i)), 2) for i in range(3)]

    def test_desktop_pins_and_steps_through_the_sequence(self):
        with opened("pinned-sequence") as page:
            page.wait_for_function("document.querySelector('.pin').classList.contains('is-pinned')")
            top = page.evaluate("document.querySelector('.pin-spacer').getBoundingClientRect().top + scrollY")
            page.evaluate(f"scrollTo(0, {top} + 20)")
            page.wait_for_timeout(1500)
            self.assertEqual(self._opacities(page), [1.0, 0.0, 0.0])
            page.evaluate(f"scrollTo(0, {top} + 900)")  # about the middle of the pinned range
            page.wait_for_timeout(1500)
            self.assertAlmostEqual(page.evaluate("document.querySelector('.pin').getBoundingClientRect().top"), 0, delta=2)
            page.evaluate(f"scrollTo(0, {top} + 1890)")
            page.wait_for_timeout(1500)
            self.assertEqual(self._opacities(page), [0.0, 0.0, 1.0])

    def test_phone_and_reduced_motion_get_a_plain_stacked_section(self):
        for kwargs in ({"viewport": PHONE, "mobile": True}, {"reduced": True}):
            with self.subTest(**{k: v for k, v in kwargs.items() if k != "viewport"}):
                with opened("pinned-sequence", **kwargs) as page:
                    page.wait_for_function("!!(window.gsap && window.ScrollTrigger)")
                    page.wait_for_timeout(300)
                    self.assertFalse(page.evaluate("document.querySelector('.pin').classList.contains('is-pinned')"))
                    self.assertEqual(self._opacities(page), [1.0, 1.0, 1.0])
                    self.assertEqual(page.locator(".pin-spacer").count(), 0)

    def test_leaving_the_desktop_media_query_unpins_it(self):
        with opened("pinned-sequence") as page:
            page.wait_for_function("document.querySelector('.pin').classList.contains('is-pinned')")
            page.set_viewport_size({"width": 600, "height": 900})
            page.wait_for_function("!document.querySelector('.pin').classList.contains('is-pinned')", timeout=4000)
            self.assertEqual(self._opacities(page), [1.0, 1.0, 1.0])


class ViewTransitions(unittest.TestCase):
    COUNT = ("window.__vt = 0; const o = Document.prototype.startViewTransition; "
             "if (o) Document.prototype.startViewTransition = function (cb) { window.__vt++; return o.call(this, cb); };")

    def _open_and_back(self, page):
        page.click(".card >> nth=0")
        page.wait_for_function("!document.getElementById('detail').hidden")
        self.assertEqual(page.inner_text("#detail-title"), "Project one")
        self.assertTrue(page.evaluate("document.activeElement.id === 'back'"))
        page.click("#back")
        page.wait_for_function("document.getElementById('detail').hidden")
        self.assertTrue(page.evaluate("document.activeElement === document.querySelector('.card')"))
        page.wait_for_timeout(900)
        self.assertEqual(page.evaluate("document.querySelector('.card img').style.viewTransitionName"), "")

    def test_uses_a_view_transition_and_manages_focus(self):
        with opened("view-transitions", init_script=self.COUNT) as page:
            self._open_and_back(page)
            self.assertEqual(page.evaluate("window.__vt"), 2)

    def test_reduced_motion_swaps_instantly_without_a_transition(self):
        with opened("view-transitions", reduced=True, init_script=self.COUNT) as page:
            self._open_and_back(page)
            self.assertEqual(page.evaluate("window.__vt"), 0)

    def test_browsers_without_the_api_still_work(self):
        with opened("view-transitions", init_script="Document.prototype.startViewTransition = undefined;") as page:
            self._open_and_back(page)


class PreloaderIntro(unittest.TestCase):
    def test_plays_once_then_never_blocks_the_page(self):
        with opened("preloader-intro", goto=False) as page:
            page.goto(f"{_base}/preloader-intro.html", wait_until="commit")
            page.wait_for_function("document.documentElement.classList.contains('intro')")
            self.assertEqual(style(page, ".curtain", "display"), "grid")
            page.wait_for_function("!document.documentElement.classList.contains('intro')", timeout=4000)
            self.assertEqual(style(page, ".curtain", "display"), "none")
            self.assertEqual(page.evaluate("sessionStorage.getItem('intro-seen')"), "1")
            page.reload()
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('intro')"))
            self.assertEqual(style(page, ".curtain", "display"), "none")

    def test_reduced_motion_and_no_js_skip_it_entirely(self):
        with opened("preloader-intro", reduced=True) as page:
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('intro')"))
            self.assertEqual(style(page, ".curtain", "display"), "none")
        with opened("preloader-intro", js=False) as page:
            self.assertEqual(style(page, ".curtain", "display"), "none")
            self.assertTrue(page.locator("h1").is_visible())

    def test_unavailable_storage_does_not_break_the_page(self):
        blocked = ("Object.defineProperty(window, 'sessionStorage', "
                   "{get() { throw new Error('blocked'); }});")
        with opened("preloader-intro", init_script=blocked) as page:
            page.wait_for_timeout(500)
            self.assertTrue(page.locator("h1").is_visible())
            self.assertEqual(style(page, ".curtain", "display"), "none")


class HorizontalScroll(unittest.TestCase):
    def _geometry(self, page):
        return page.evaluate("""() => {
          const s = document.querySelector('[data-hscroll]');
          return { top: s.offsetTop, travel: s.offsetHeight - innerHeight,
                   dist: s.querySelector('.hscroll-track').scrollWidth - innerWidth };
        }""")

    def _x(self, page):
        return matrix(style(page, ".hscroll-track", "transform"))[4]

    def test_vertical_scroll_moves_the_track_sideways(self):
        with opened("horizontal-scroll") as page:
            self.assertTrue(page.evaluate("document.querySelector('[data-hscroll]').classList.contains('is-pinned')"))
            g = self._geometry(page)
            self.assertGreater(g["dist"], 200)
            page.evaluate(f"scrollTo(0, {g['top']} + {g['travel']} / 2)")
            page.wait_for_timeout(200)
            self.assertAlmostEqual(self._x(page), -g["dist"] / 2, delta=3)
            self.assertAlmostEqual(page.evaluate("document.querySelector('.hscroll-sticky').getBoundingClientRect().top"), 0, delta=2)
            page.evaluate(f"scrollTo(0, {g['top']} + {g['travel']})")
            page.wait_for_timeout(200)
            self.assertAlmostEqual(self._x(page), -g["dist"], delta=3)

    def test_tabbing_to_an_offscreen_card_scrolls_the_page_to_it(self):
        with opened("horizontal-scroll") as page:
            g = self._geometry(page)
            page.evaluate("document.querySelector('li:last-child a').focus()")
            page.wait_for_timeout(300)
            offset = page.evaluate("document.querySelector('li:last-child').offsetLeft")
            self.assertAlmostEqual(self._x(page), -min(g["dist"], offset - 24), delta=3)
            self.assertEqual(page.evaluate("document.querySelector('.hscroll-sticky').scrollLeft"), 0)
            self.assertTrue(page.evaluate("""() => {
              const r = document.querySelector('li:last-child').getBoundingClientRect();
              return r.left >= 0 && r.right <= innerWidth + 1; }"""))

    def test_touch_and_reduced_motion_get_a_native_snap_scroller(self):
        for kwargs in ({"viewport": PHONE, "mobile": True}, {"reduced": True}):
            with self.subTest(**{k: v for k, v in kwargs.items() if k != "viewport"}):
                with opened("horizontal-scroll", **kwargs) as page:
                    self.assertFalse(page.evaluate("document.querySelector('[data-hscroll]').classList.contains('is-pinned')"))
                    self.assertEqual(style(page, ".hscroll-track", "overflowX"), "auto")
                    self.assertTrue(page.evaluate("(t => t.scrollWidth > t.clientWidth)(document.querySelector('.hscroll-track'))"))
                    self.assertEqual(page.evaluate("document.querySelector('[data-hscroll]').style.height"), "")

    def test_resizing_below_the_breakpoint_switches_back(self):
        with opened("horizontal-scroll") as page:
            page.set_viewport_size({"width": 600, "height": 900})
            page.wait_for_function("!document.querySelector('[data-hscroll]').classList.contains('is-pinned')", timeout=3000)
            self.assertEqual(page.evaluate("document.querySelector('.hscroll-track').style.transform"), "")


class ShaderBackground(unittest.TestCase):
    def _state(self, page):
        return page.evaluate("[document.querySelector('.shader-bg').dataset.state, +document.querySelector('.shader-bg').dataset.frames]")

    def test_renders_animates_and_pauses_when_offscreen(self):
        with opened("shader-background") as page:
            page.wait_for_function("document.querySelector('.shader-bg').dataset.state === 'running'", timeout=5000)
            shot_a = page.locator(".shader-bg").screenshot()
            page.wait_for_timeout(1200)
            shot_b = page.locator(".shader-bg").screenshot()
            self.assertGreater(len(shot_a), 3000, "canvas looks blank")
            self.assertNotEqual(shot_a, shot_b, "canvas is not animating")
            # Scroll clearly past the hero: a target that merely touches the viewport edge still counts as visible.
            page.evaluate("scrollTo(0, document.querySelector('.after').offsetTop + 120)")
            page.wait_for_function("document.querySelector('.shader-bg').dataset.state === 'paused'", timeout=3000)
            frames = self._state(page)[1]
            page.wait_for_timeout(500)
            self.assertEqual(self._state(page)[1], frames, "still drawing while off screen")

    def test_reduced_motion_draws_one_still_frame(self):
        with opened("shader-background", reduced=True) as page:
            page.wait_for_function("document.querySelector('.shader-bg').dataset.state === 'static'", timeout=5000)
            frames = self._state(page)[1]
            self.assertGreaterEqual(frames, 1)
            page.wait_for_timeout(600)
            self.assertEqual(self._state(page)[1], frames)

    def test_without_webgl_the_css_gradient_takes_over(self):
        no_gl = "HTMLCanvasElement.prototype.getContext = function () { return null; };"
        with opened("shader-background", init_script=no_gl) as page:
            self.assertEqual(self._state(page)[0], "fallback")
            self.assertEqual(style(page, ".shader-bg", "display"), "none")
            self.assertIn("gradient", style(page, ".hero-shader", "backgroundImage"))


def decode_png(data):
    """Decode an 8-bit, non-interlaced RGB or RGBA PNG into (width, height, bytes-per-pixel, rows)."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos, idat = 8, b""
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR":
            width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat += chunk
    assert depth == 8 and interlace == 0 and colour in (2, 6), "unsupported PNG format"
    bpp = 3 if colour == 2 else 4
    raw, stride, prev, rows, i = zlib.decompress(idat), width * bpp, bytearray(width * bpp), [], 0
    for _ in range(height):
        filter_type, line, i = raw[i], bytearray(raw[i + 1:i + 1 + stride]), i + 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if filter_type == 1:
                line[x] = (line[x] + a) & 255
            elif filter_type == 2:
                line[x] = (line[x] + b) & 255
            elif filter_type == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif filter_type == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return width, height, bpp, rows


class ProceduralTexture(unittest.TestCase):
    DARK, LIGHT = (0.07 * 255, 0.067 * 255, 0.059 * 255), (255, 0.478 * 255, 0.271 * 255)

    def test_grain_is_decorative_and_never_blocks_a_click(self):
        with opened("procedural-texture") as page:
            self.assertEqual(style(page, ".grain", "position"), "fixed")
            self.assertEqual(style(page, ".grain", "pointerEvents"), "none")
            self.assertEqual(page.get_attribute(".grain", "aria-hidden"), "true")
            self.assertTrue(style(page, ".grain", "backgroundImage").startswith('url("data:image/svg+xml'))
            box = page.locator("#hero a").bounding_box()
            tag = page.evaluate("([x, y]) => document.elementFromPoint(x, y).tagName",
                                [box["x"] + box["width"] / 2, box["y"] + box["height"] / 2])
            self.assertEqual(tag, "A", "the full-screen overlay is intercepting clicks")

    def test_duotone_maps_every_pixel_onto_the_line_between_its_two_colours(self):
        with opened("procedural-texture") as page:
            page.add_style_tag(content=".grain { display: none; }")  # noise would perturb the exact pixel values
            self.assertIn("duotone-ember", style(page, ".duotone", "filter"))
            width, height, bpp, rows = decode_png(page.locator(".duotone").screenshot())
        matched = total = 0
        tones = []
        for y in range(0, height, 5):
            for x in range(0, width, 5):
                r, g, b = rows[y][x * bpp], rows[y][x * bpp + 1], rows[y][x * bpp + 2]
                t = (r - self.DARK[0]) / (self.LIGHT[0] - self.DARK[0])
                tones.append(t)
                expected = [self.DARK[k] + t * (self.LIGHT[k] - self.DARK[k]) for k in (1, 2)]
                total += 1
                matched += abs(g - expected[0]) <= 8 and abs(b - expected[1]) <= 8
        self.assertGreater(matched / total, 0.98, f"only {matched}/{total} pixels are on the duotone line")
        self.assertGreater(max(tones) - min(tones), 0.4, "the image came out flat; the filter is not mapping tone")

    def test_the_mesh_and_the_dot_pattern_render(self):
        with opened("procedural-texture") as page:
            self.assertEqual(style(page, ".mesh", "backgroundImage").count("radial-gradient("), 3)
            self.assertEqual(style(page, ".dots", "backgroundSize"), "22px 22px")

    def test_nothing_animates(self):
        with opened("procedural-texture") as page:
            page.wait_for_timeout(500)
            self.assertEqual(page.evaluate("document.getAnimations().length"), 0)

    def test_a_high_contrast_preference_removes_the_grain(self):
        with opened("procedural-texture") as page:
            try:
                page.emulate_media(contrast="more")
            except TypeError:
                self.skipTest("this Playwright version cannot emulate prefers-contrast")
            self.assertEqual(style(page, ".grain", "display"), "none")


if __name__ == "__main__":
    unittest.main()
