import argparse
import json
from pydantic import BaseModel
from .extractor import StructFlow


class GenericPageSummary(BaseModel):
    title: str
    summary: str
    key_entities: list[str]
    contact_emails: list[str]


def main():
    parser = argparse.ArgumentParser(
        description="StructFlow CLI: Extract structured JSON from any URL."
    )
    parser.add_argument("url", help="Target URL to extract data from")
    parser.add_argument("--model", default="gpt-4o-mini", help="LLM model name")
    args = parser.parse_args()

    sf = StructFlow(model=args.model)
    result = sf.extract_from_url(args.url, GenericPageSummary)
    print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

