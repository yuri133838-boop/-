from __future__ import annotations

from app.extractor import extract_required_info, html_to_text


def test_html_to_text_removes_script_and_style() -> None:
    html = """
    <html>
      <head><style>.a { color: red; }</style></head>
      <body>
        <script>console.log("hidden")</script>
        <h1>Terms</h1>
        <p>Payment terms apply.</p>
      </body>
    </html>
    """
    text = html_to_text(html)
    assert "hidden" not in text
    assert "color: red" not in text
    assert "Payment terms apply." in text


def test_extract_required_info_returns_ranked_matches() -> None:
    text = "\n".join(
        [
            "Section A: commission and payment details are described here.",
            "Section B: prohibited actions are listed in this part.",
            "Section C: payment schedule and payment timing are fixed.",
        ]
    )
    requirements = {
        "fees": ["commission", "payment"],
        "prohibited_actions": ["prohibited"],
    }
    result = extract_required_info(text, requirements, top_k=2)
    assert len(result["fees"]) == 2
    assert result["fees"][0].score >= result["fees"][1].score
    assert "prohibited actions" in result["prohibited_actions"][0].snippet
