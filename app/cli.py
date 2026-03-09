from __future__ import annotations

import argparse
import json

from app.extractor import load_and_extract
from app.main import DEFAULT_REQUIREMENTS


def parse_requirement(raw: str) -> tuple[str, list[str]]:
    if ":" not in raw:
        raise ValueError("Requirement must be in format name:keyword1,keyword2")
    name, keyword_blob = raw.split(":", 1)
    keywords = [k.strip() for k in keyword_blob.split(",") if k.strip()]
    if not name.strip() or not keywords:
        raise ValueError("Requirement must include a name and at least one keyword")
    return name.strip(), keywords


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch a terms URL and extract snippets by requirement keywords."
    )
    parser.add_argument("url", help="Terms page URL")
    parser.add_argument(
        "--requirement",
        action="append",
        default=[],
        help="Custom requirement format: name:keyword1,keyword2",
    )
    parser.add_argument("--top-k", type=int, default=3, help="Number of snippets per requirement")
    parser.add_argument(
        "--insecure",
        action="store_true",
        help="Disable SSL certificate verification (for restricted environments).",
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    requirements = DEFAULT_REQUIREMENTS.copy()
    if args.requirement:
        requirements = {}
        for raw in args.requirement:
            name, keywords = parse_requirement(raw)
            requirements[name] = keywords

    result = load_and_extract(
        args.url,
        requirements,
        top_k=args.top_k,
        verify_ssl=not args.insecure,
    )
    serialized_results = {
        name: [{"snippet": match.snippet, "score": match.score} for match in matches]
        for name, matches in result["results"].items()
    }
    result["results"] = serialized_results
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
