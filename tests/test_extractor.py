import os
from unittest.mock import MagicMock, patch
import pytest
from pydantic import BaseModel
from structflow import StructFlow


class SampleCompany(BaseModel):
    name: str
    email: str | None = None


def test_clean_html_strips_noise():
    raw_html = """
    <html>
      <head>
        <style>.hidden { display: none; }</style>
        <script>console.log("tracking");</script>
      </head>
      <body>
        <nav>Home | Pricing | Login</nav>
        <main>
          <h1>Acme Corp</h1>
          <p>Contact: hello@acme.io</p>
        </main>
        <footer>Copyright 2026</footer>
      </body>
    </html>
    """
    cleaned = StructFlow.clean_html(raw_html)

    assert "Acme Corp" in cleaned
    assert "hello@acme.io" in cleaned
    assert "console.log" not in cleaned
    assert "display: none" not in cleaned
    assert "Pricing" not in cleaned
    assert "Copyright 2026" not in cleaned


@patch("structflow.extractor.OpenAI")
def test_extract_from_text_returns_validated_schema(mock_openai_cls):
    expected = SampleCompany(name="Acme Corp", email="hello@acme.io")

    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(parsed=expected))]
    mock_openai_cls.return_value.beta.chat.completions.parse.return_value = mock_response

    sf = StructFlow(api_key="test-key")
    result = sf.extract_from_text("Acme Corp - hello@acme.io", SampleCompany)

    assert isinstance(result, SampleCompany)
    assert result.name == "Acme Corp"
    assert result.email == "hello@acme.io"


@patch("structflow.extractor.httpx.get")
@patch("structflow.extractor.OpenAI")
def test_extract_from_url_fetches_and_cleans_html(mock_openai_cls, mock_httpx_get):
    mock_http_resp = MagicMock()
    mock_http_resp.text = "<html><body><h1>Acme Corp</h1><script>bad()</script></body></html>"
    mock_httpx_get.return_value = mock_http_resp

    expected = SampleCompany(name="Acme Corp", email=None)
    mock_llm_resp = MagicMock()
    mock_llm_resp.choices = [MagicMock(message=MagicMock(parsed=expected))]
    mock_openai_cls.return_value.beta.chat.completions.parse.return_value = mock_llm_resp

    sf = StructFlow(api_key="test-key")
    result = sf.extract_from_url("https://example.com", SampleCompany)

    mock_httpx_get.assert_called_once_with(
        "https://example.com", timeout=15.0, follow_redirects=True
    )
    assert result.name == "Acme Corp"


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set for live integration test",
)
def test_live_extraction_integration():
    sf = StructFlow(model="gpt-4o-mini")
    result = sf.extract_from_text(
        "StructFlow Labs can be reached at contact@structflow.dev.", SampleCompany
    )
    assert "StructFlow" in result.name
    assert result.email == "contact@structflow.dev"