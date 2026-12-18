""""Find it with AI" (D114): the company page copies a request for the
student's own AI assistant to find a person's published address. Kaltstart
itself calls no AI, opens no AI site and guesses no address."""

import re
from pathlib import Path

from tests.api.test_company_page import C1, auth, client, ready, store  # noqa: F401

SCRIPT = (Path(__file__).parents[2] / "src/kaltstart/api/static/app.js").read_text()


def button(page):
    return re.search(r'<button [^>]*data-ai-prompt[^>]*>.*?</button>', page, re.S).group(0)


def test_the_button_copies_a_request_for_any_ai(client):
    ready(client)
    page = client.get("/companies/c1").text
    found = button(page)
    assert 'type="button"' in found and "Find it with AI" in found
    assert f'data-company="{C1.name}"' in found
    assert "paste it in your AI assistant" in page
    assert "Open the link it gives and check the address is really on that page" in page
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
    assert "If you use \"Find it with AI\", the request with the person's name goes to the AI assistant you paste it in" in page.replace("&#34;", '"').replace("&quot;", '"')
