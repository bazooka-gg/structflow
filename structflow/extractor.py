import os
from typing import Type, TypeVar
from bs4 import BeautifulSoup
import httpx
from openai import OpenAI
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class StructFlow:
    """Lightweight HTML/text to Pydantic JSON extractor."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str = "gpt-4o-mini",
    ):
        self.client = OpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            base_url=base_url,
        )
        self.model = model

    @staticmethod
    def clean_html(raw_html: str) -> str:
        """Strip scripts, styles, and navigation noise to minimize token usage."""
        soup = BeautifulSoup(raw_html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "footer", "nav"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return "\n".join(line for line in text.splitlines() if line.strip())

    def extract_from_text(self, content: str, schema: Type[T]) -> T:
        """Extract structured data matching a Pydantic schema from raw text."""
        completion = self.client.beta.chat.completions.parse(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "Extract the requested fields accurately from the provided content. Return null for missing optional fields.",
                },
                {"role": "user", "content": content},
            ],
            response_format=schema,
        )
        return completion.choices[0].message.parsed

    def extract_from_url(self, url: str, schema: Type[T], timeout: float = 15.0) -> T:
        """Fetch a web page, clean the HTML, and extract structured data."""
        response = httpx.get(url, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
        cleaned_text = self.clean_html(response.text)
        return self.extract_from_text(cleaned_text, schema)

