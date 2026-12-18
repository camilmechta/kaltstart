""""Find their own address" (D114): the company page copies a request for the
student's own AI assistant to find a person's published address. Kaltstart
itself calls no AI, opens no AI site and guesses no address."""

import re
from pathlib import Path

from tests.api.test_company_page import C1, auth, client, ready, store  # noqa: F401

SCRIPT = (Path(__file__).parents[2] / "src/kaltstart/api/static/app.js").read_text()


def button(page):
    return re.search(r'<button [^>]*data-ai-prompt[^>]*>.*?</button>', page, re.S).group(0)


def guide(page):
    return page.split('<div class="find-address"', 1)[1].split("</ol>", 1)[0]


def test_the_page_explains_three_ways_to_find_the_address(client):
    ready(client)
    page = client.get("/companies/c1").text
    steps = guide(page)
    assert "Find their own address" in steps
    assert "A mail to the person gets more replies than one to a shared address." in steps
    assert steps.count("<li") == 3
    found = button(page)
    assert 'type="button"' in found and "Copy a request for AI" in found
    assert f'data-company="{C1.name}"' in found
    assert "Paste it into any AI assistant" in steps
    assert 'href="https://rocketreach.co/"' in steps and 'rel="noopener noreferrer"' in steps
    assert f"Or search their name and {C1.name}" in steps
    assert "Check before you use it." in steps and "Then paste it in the field above." in steps
    assert "If there is none, treat it as a guess." in steps and "verified" not in steps
    assert "chatgpt" not in page.lower()


def test_each_person_carries_name_and_title_for_the_request(client):
    ready(client)
    page = client.get("/companies/c1").text
    assert re.search(r'value="suggested"[^>]*data-name="Anna Muster" data-title="Head of Growth"', page)
    assert re.search(r'<option value="\d+" data-name="Ben Probe" data-title="CTO"', page)


def test_the_request_asks_for_a_published_address_and_no_guess():
    assert "data-ai-prompt" in SCRIPT
    assert "Only give an address that is published on a web page" in SCRIPT
    assert "Do not guess it from a pattern" in SCRIPT
    assert "navigator.clipboard.writeText" in SCRIPT
    assert "chatgpt" not in SCRIPT.lower()


def test_no_ai_is_called_by_the_server():
    root = Path(__file__).parents[2] / "src/kaltstart"
    for path in root.rglob("*.py"):
        text = path.read_text().lower()
        assert "openai" not in text and "anthropic" not in text, path


def test_a_typed_name_counts_even_if_its_option_is_not_ticked():
    # Review 2026-12-18: typing in the field does not tick "A person you found yourself".
    body = SCRIPT.split("function chosenPerson", 1)[1].split("\n  }\n", 1)[0]
    assert body.index('typed_name') < body.index('if (!choice) return null')


def test_privacy_says_the_request_goes_to_the_students_own_assistant(client):
    page = client.get("/privacy").text
    assert "If you look for an address with an AI assistant or RocketReach, the person's name goes to that service: Kaltstart sends it nowhere." in page


def test_the_status_line_stays_in_the_page_for_screen_readers():
    css = (Path(__file__).parents[2] / "src/kaltstart/api/static/app.css").read_text()
    assert "[data-ai-status]:empty" not in css


def test_without_a_clipboard_the_request_is_shown():
    assert "if (!navigator.clipboard)" in SCRIPT
