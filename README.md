# StructFlow

**StructFlow** is a lightweight, open-source Python library and CLI tool that converts unstructured HTML and raw text into strictly typed **Pydantic JSON** schemas using LLMs.

Built for developers creating Playwright scrapers, n8n/Make automation workflows, and data pipelines who want to replace brittle CSS/XPath selectors with resilient, schema-validated extraction.

## Features

- **Zero-brittle selectors:** Extract structured data even when target website layouts change.
- **Token-efficient HTML cleaning:** Automatically strips `<script>`, `<style>`, `<svg>`, and navigation boilerplate before calling the API.
- **Strict Pydantic validation:** Guaranteed type-safe JSON outputs ready for databases or webhooks.
- **CLI & Python SDK:** Use it directly in scripts or pipe JSON output in terminal/automation workflows.

## Installation

```bash
git clone [https://github.com/bazooka-gg/structflow.git](https://github.com/bazooka-gg/structflow.git)
cd structflow
pip install -e .