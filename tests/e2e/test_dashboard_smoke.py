import json
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

playwright = pytest.importorskip("playwright.sync_api")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def dashboard_url():
    port = _free_port()
    root = Path(__file__).resolve().parents[2]
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(root),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(2)
    try:
        yield f"http://127.0.0.1:{port}/dashboard"
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def test_dashboard_i18n_rtl_and_mocked_query(dashboard_url):
    with playwright.sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        page.route(
            "**/ask",
            lambda route: route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps(
                    {
                        "question": "Show the top 7 languages by speakers",
                        "category": "language",
                        "area": "India",
                        "year": 2011,
                        "count": 1,
                        "data": [{"language": "HINDI", "speakers": 528347193}],
                    }
                ),
            ),
        )

        page.goto(dashboard_url, wait_until="networkidle")

        # Switch to Kashmiri and Sindhi -> RTL
        page.select_option("#language-select", "ks")
        assert page.get_attribute("html", "dir") == "rtl"

        page.select_option("#language-select", "sd")
        assert page.get_attribute("html", "dir") == "rtl"

        # Switch to Hindi -> LTR & subtitle changes
        page.select_option("#language-select", "hi")
        assert page.get_attribute("html", "dir") == "ltr"
        assert "जनसंख्या" in page.text_content("[data-i18n='app.subtitle']")

        # Run a suggested query (mocked /ask)
        page.locator(".sample-btn").first.click()
        page.wait_for_selector("#hero-kpi-card:not(.hidden)")
        assert "52,83,47,193" in page.text_content("#hero-metric")

        browser.close()
