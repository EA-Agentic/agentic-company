"""Measure primary status copy in the populated and degraded Home views."""
import json
import os

import pytest
from playwright.sync_api import expect, sync_playwright

from smoke_workspace_recovery_browser import WORKSPACE, guard_route, recovery_records
from ux1_responsive_fixtures import install


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width,height", [(1366, 768), (390, 844), (320, 844)])
@pytest.mark.parametrize("unavailable", [False, True], ids=["populated", "partial-failure"])
def test_home_status_readability(theme, width, height, unavailable, record_property):
    base = os.environ["COMPACT_PREVIEW"]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
        page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=theme)
        records = recovery_records()
        requests = install(page, WORKSPACE, records=records, http_errors={"reviews": 500} if unavailable else {},
                           workspace_name="Sample studio", operating_model="team")
        page.route("**/*", lambda route: guard_route(route, base, records, requests))
        page.goto(f"{base}/workspaces/{WORKSPACE}/overview", wait_until="networkidle")
        body = page.get_by_text(
            "Your review queue could not be confirmed. You can still explore the work below." if unavailable else
            "2 decisions are waiting for your review. Your next step is right here.", exact=True)
        expect(body).to_be_visible()
        expect(page.locator(".overview-project-card")).to_have_count(2)
        measures = body.evaluate("""element => {
            const css = getComputedStyle(element);
            const rgb = color => color.match(/[0-9.]+/g).map(Number);
            let remaining = 1, background = [0, 0, 0];
            for (let node = element; node && remaining > 0; node = node.parentElement) {
                const style = getComputedStyle(node);
                if (style.backgroundImage !== "none") throw Error("Image background requires pixel sampling");
                const [r, g, b, alpha = 1] = rgb(style.backgroundColor);
                for (const [i, channel] of [r, g, b].entries()) background[i] += channel * alpha * remaining;
                remaining *= 1 - alpha;
            }
            if (remaining > 0) throw Error("No opaque status background");
            const [r, g, b, alpha = 1] = rgb(css.color);
            const foreground = [r, g, b].map((c, i) => c * alpha + background[i] * (1 - alpha));
            const weight = [0.2126, 0.7152, 0.0722];
            const luminance = channels => channels.reduce((sum, channel, i) => {
                const c = channel / 255;
                return sum + weight[i] * (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
            }, 0);
            const y = [luminance(foreground), luminance(background)].sort((a,b) => a-b);
            return {fontPx: parseFloat(css.fontSize), contrast: (y[1]+0.05)/(y[0]+0.05),
                    documentWidth: document.documentElement.scrollWidth, viewportWidth: innerWidth};
        }""")
        record_property("status_measurements", json.dumps(measures, sort_keys=True))
        assert not requests, requests
        assert 14 <= measures["fontPx"] <= 16, measures
        assert measures["contrast"] >= 4.5, measures
        assert measures["documentWidth"] <= measures["viewportWidth"], measures
        browser.close()
