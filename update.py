"""Gets the newest table from steamroll.eu and writes the files in this repository. A GitHub Action runs it every day."""
import json
import urllib.request
from collections import Counter
from pathlib import Path

SITE = "https://steamroll.eu"


def get(path):
    request = urllib.request.Request(SITE + path, headers={"User-Agent": "companies-using-ai"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return answer.read()


raw = get("/data/companies-using-ai.json")
data = json.loads(raw)
rows = data["companies"]
total = data["totals"]
# A broken download must never replace a good table.
assert len(rows) >= 40 and total["companies"] == len(rows) and all(r["company"] and r["story"].startswith(SITE) for r in rows)
table = get("/data/companies-using-ai.csv")
assert table.decode("utf-8-sig").startswith("company,")


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ")


def counts(values):
    return "\n".join(f"| {cell(name)} | {n} |" for name, n in sorted(Counter(values).items(), key=lambda item: (-item[1], item[0])))


readme = f"""# Companies using AI

{total["companies"]} real companies, what AI does there, what came of it and who says so. Every row links to its sources. [steamroll](https://steamroll.eu), a daily news site about AI in business, collects them and adds new ones as they are published.

- {total["in_use"]} have AI in use, {total["test"]} are testing it and {total["stopped"]} have stopped.
- Only {total["result_from_outside_source"]} of {total["companies"]} have a result from an outside source, such as a court or the press. For the rest, it comes from the company itself or from the supplier of the AI.

We choose stories that are worth reading, so these numbers describe our stories, not all companies. See them as charts, in six languages: [AI in business: the numbers](https://steamroll.eu/ai-statistics).

Updated {data["updated"][:10]}.

## Files

- [companies-using-ai.csv](companies-using-ai.csv) opens in Excel. Lists in one cell are separated by semicolons.
- [companies-using-ai.json](companies-using-ai.json) has the same rows and the totals.

The newest version is always at https://steamroll.eu/data/companies-using-ai.csv and https://steamroll.eu/data/companies-using-ai.json.

The same table is on [GitHub](https://github.com/steamroll-eu/companies-using-ai) and [Hugging Face](https://huggingface.co/datasets/steamroll-eu/companies-using-ai). Both are updated every day.

## Ask it from your AI assistant

Connect Claude, ChatGPT or another assistant to `https://steamroll.eu/mcp` and ask which companies use AI, for what and what came of it. It is an MCP server, free, without an account, and it only reads. How to add it: [Ask steamroll from your AI](https://steamroll.eu/ai-connector).

| Column | What it says |
|---|---|
| `company`, `industry`, `country` | Who uses the AI, and where it is used |
| `sells` | Products or services, to companies (B2B) or people (B2C) |
| `departments` | Where in the company the AI helps |
| `status` | `In use`, `Test` or `Stopped` |
| `what_ai_does`, `tool` | The task and the tool |
| `result`, `result_said_by` | What came of it, and who says so |
| `news_date` | The day of the news |
| `story`, `sources` | The story on steamroll.eu, and the sources behind it |

## All companies

| Company | Country | Status | What AI does | Result so far |
|---|---|---|---|---|
{chr(10).join(f"| [{cell(r['company'])}]({r['story']}) | {cell(r['country'])} | {r['status']} | {cell(r['what_ai_does'])} | {cell(r['result'])} |" for r in rows)}

## By department

One company can be in several departments.

| Department | Companies |
|---|---|
{counts(d for r in rows for d in r["departments"])}

## Use it

Free for articles, presentations, research and apps, also commercial ones. Name steamroll and link to https://steamroll.eu/ai-statistics. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Found a mistake, or know a company that belongs here? Write to hello@steamroll.eu.
"""

Path("companies-using-ai.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
Path("companies-using-ai.csv").write_bytes(table)
Path("README.md").write_text(readme, encoding="utf-8")
print(len(rows), "companies")
