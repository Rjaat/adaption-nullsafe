"""Prompt templates shared by data building and evaluation."""
from __future__ import annotations

import json

SYSTEM_PROMPT = """You are a contract-review assistant. Extract the requested clauses from the contract the user provides.

Rules:
- Return ONE JSON object and nothing else.
- Use exactly the keys given. Every key must be present.
- If a clause is not stated in the document, its value MUST be null.
- If a clause is stated, its value is {"text": "<span>"} where <span> is copied verbatim from the document.
- Never guess, infer a typical value, or copy text from unrelated/related-document sections.
- A nearby mention of a clause in another document, an exhibit describing a different deal, or a generic template is NOT this contract's clause.
"""


def user_prompt(contract_text: str, schema: dict) -> str:
    fields = [
        {"key": key, "question": spec["question"]}
        for key, spec in schema["fields"].items()
    ]
    keys = ", ".join(key for key in schema["fields"])
    return (
        f"Extract these clauses: {json.dumps(fields, ensure_ascii=False)}\n\n"
        f"Return a JSON object with exactly these keys: {keys}.\n\n"
        f"CONTRACT:\n{contract_text}"
    )


def messages(contract_text: str, schema: dict) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt(contract_text, schema)},
    ]


def flattened_instruction(contract_text: str, schema: dict) -> str:
    """System + user prompt as one string, for instruction/response SFT files."""
    return SYSTEM_PROMPT + "\n\n" + user_prompt(contract_text, schema)
