"""Render and verify the static Picks views from the public dashboard catalogs."""

from __future__ import annotations

import argparse
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from .publication import MAX_DOCUMENT_BYTES, read_publication_json
from .utils import atomic_write_text


PAGES_URL = "https://courtjester15.github.io/ManaIntel/"


def _text(value: object, fallback: str = "Not stated") -> str:
    return escape(str(value) if value is not None and value != "" else fallback)


def _link(label: str, url: str | None) -> str:
    if url and url.lower().startswith(("https://", "http://")):
        return f'<a href="{escape(url)}">{escape(label)}</a>'
    return escape(label)


def _pick_row(pick: dict) -> str:
    episode = pick["episode"]
    pick_id = escape(pick["id"])
    resolution = pick.get("card_resolution") or {}
    card = pick.get("resolved_card") if resolution.get("status") == "verified" else None
    finish = {True: "Foil", False: "Nonfoil"}.get(pick.get("foil"))
    published_at = episode["published_at"]
    source = _link(episode["title"], episode.get("episode_url"))
    listen = _link(pick.get("timestamp") or "Listen", pick.get("listen_url"))
    review = "Human reviewed" if pick.get("human_reviewed") else {
        "approved": "Machine checked",
        "needs_review": "Needs review",
        "pending": "Pending review",
    }.get(pick.get("review_status"), "Review status unknown")
    reasoning = "".join(f"<li>{escape(item)}</li>" for item in pick.get("reasoning") or [])
    caveats = " ".join(pick.get("caveats") or [])
    return (
        f'<tr id="{pick_id}"><th scope="row"><a href="#{pick_id}">{_text(card or pick["card"])}</a></th>'
        f'<td>{_text(pick.get("printing"))}<br>{_text(finish, "Finish not stated")}'
        f'<br>{_text(pick.get("printing_certainty"), "Printing certainty unknown")}</td>'
        f'<td>{_text(pick.get("mentioned_price"))}</td>'
        f'<td>{_text((pick.get("entry_target") or {}).get("raw"))}</td>'
        f'<td>{_text((pick.get("exit_target") or {}).get("raw"))}</td>'
        f'<td>{_text(pick.get("hold"))}</td>'
        f'<td>{_text(pick["recommendation"])}'
        + (f"<ul>{reasoning}</ul>" if reasoning else "")
        + (f"<p><strong>Caveats</strong> {escape(caveats)}</p>" if caveats else "")
        + f'</td><td><time datetime="{escape(published_at)}">{escape(published_at[:10])}</time>'
        f'<br>{_text(episode["source_name"])}<br>{source}<br>{listen}<br>{review}</td></tr>\n'
    )


def _render_page(title: str, picks: list[dict], metadata: dict, notice: str,
                 *, source_page: bool = False) -> str:
    root = "../../" if source_page else "../"
    picks_root = "../" if source_page else "./"
    feed = "picks.json" if source_page else "../archive/cards.json"
    source_links = " · ".join(
        f'<a href="{picks_root}{escape(source["id"])}/">{escape(source["name"])}</a>'
        for source in metadata["sources"]
    )
    generated_at = escape(metadata["generated_at"])
    latest = max((pick["episode"]["published_at"] for pick in picks), default=None)
    latest_label = f' · Latest included episode <time datetime="{escape(latest)}">{escape(latest[:10])}</time>' if latest else ""
    rows = "".join(_pick_row(pick) for pick in picks)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · ManaIntel</title>
  <link rel="alternate" type="application/json" href="{feed}">
  <style>
    :root {{ color-scheme: light dark; }}
    body {{ font: 1rem/1.5 system-ui, sans-serif; margin: 1.5rem; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ border-collapse: collapse; width: 100%; min-width: 55rem; text-align: left; }}
    td, th {{ border-bottom: 1px solid GrayText; padding: .6rem; vertical-align: top; }}
    td ul, td p {{ margin: .4rem 0 0; }}
    td ul {{ padding-left: 1.2rem; }}
    tr:target {{ outline: 2px solid currentColor; outline-offset: -2px; }}
  </style>
</head>
<body>
<main>
  <nav aria-label="Pick exports"><a href="{root}">Dashboard</a> · <a href="{picks_root}">All picks</a> · {source_links}</nav>
  <h1>{escape(title)}</h1>
  <p>{len(picks)} archived picks · Catalog generated <time datetime="{generated_at}">{generated_at}</time>{latest_label}</p>
  <p>{escape(notice)}</p>
  <p><a href="{feed}">Picks JSON</a> · <a href="{root}archive/index.json">Archive metadata JSON</a> · <a href="{root}llms.txt">Dataset guide</a></p>
  <div class="table-wrap" tabindex="0" role="region" aria-label="{escape(title)}">
  <table>
    <thead><tr><th scope="col">Card</th><th scope="col">Printing and finish</th><th scope="col">Mentioned price</th><th scope="col">Entry target</th><th scope="col">Exit target</th><th scope="col">Hold</th><th scope="col">Recommendation and rationale</th><th scope="col">Episode publication and source</th></tr></thead>
    <tbody>
{rows}    </tbody>
  </table>
  </div>
</main>
</body>
</html>
"""


def export_files(index: dict, catalog: dict) -> dict[str, str]:
    metadata = index["metadata"]
    cards = catalog["cards"]
    notice = catalog["notice"]
    files = {"picks/": _render_page("All podcast picks", cards, metadata, notice)}
    datasets = [
        f"- [All picks (HTML)]({PAGES_URL}picks/)",
        f"- [All picks (JSON)]({PAGES_URL}archive/cards.json)",
        f"- [Archive metadata (JSON)]({PAGES_URL}archive/index.json)",
    ]
    for source in metadata["sources"]:
        source_id = source["id"]
        source_name = source["name"]
        directory = f"picks/{source_id}/"
        picks = [pick for pick in cards if pick["episode"]["source_id"] == source_id]
        files[directory] = _render_page(f"{source_name} picks", picks, metadata, notice, source_page=True)
        files[directory + "picks.json"] = json.dumps({
            **catalog,
            "count": len(picks),
            "cards": picks,
            "source": source,
            "generated_at": metadata["generated_at"],
        }, indent=2, ensure_ascii=False) + "\n"
        datasets.extend([
            f"- [{source_name} picks (HTML)]({PAGES_URL}{directory})",
            f"- [{source_name} picks (JSON)]({PAGES_URL}{directory}picks.json)",
        ])
    files["llms.txt"] = (
        "# ManaIntel\n\n"
        "> Historical Magic: The Gathering finance recommendations extracted from podcast episodes.\n\n"
        "## Public datasets\n\n" + "\n".join(datasets) + "\n\n"
        "The archive includes published extracts and review corrections. Some records need review. "
        "Use the episode publication time as the recommendation date and the timestamped audio to verify claims. "
        "Link to an individual pick with its catalog ID as the HTML fragment.\n\n"
        "Mentioned prices describe what was said on the episode. Entry and exit targets represent suggested prices. "
        "Unknown fields may be null. The archive has no live market prices or performance metrics. "
        "Catalog freshness is in archive metadata under metadata.generated_at and on the HTML pages.\n"
    )
    return files


def _fetch(url: str, path: str) -> bytes:
    request = Request(url.rstrip("/") + "/" + path, headers={"Cache-Control": "no-cache"})
    with urlopen(request, timeout=20) as response:
        payload = response.read(MAX_DOCUMENT_BYTES + 1)
    if len(payload) > MAX_DOCUMENT_BYTES:
        raise ValueError(f"{path} exceeds the publication verification limit")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--site-dir", type=Path, help="Generate files in a staged Pages directory")
    selection.add_argument("--url", help="Verify files using HTTP GETs against the deployed site")
    args = parser.parse_args()
    if args.url:
        parsed = urlsplit(args.url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.query or parsed.fragment:
            parser.error("--url must be an HTTP(S) site root without a query or fragment")
    read = (lambda path: (args.site_dir / path).read_bytes()) if args.site_dir else (
        lambda path: _fetch(args.url, path)
    )
    index = read_publication_json(read("archive/index.json"))
    catalog = read_publication_json(read("archive/cards.json"))
    files = export_files(index, catalog)
    if args.site_dir:
        for path, content in files.items():
            filename = path + "index.html" if path.endswith("/") else path
            atomic_write_text(args.site_dir / filename, content)
        action = "Generated"
    else:
        mismatches = [path for path, content in files.items() if read(path) != content.encode("utf-8")]
        if mismatches:
            parser.exit(1, "Exports differ from served catalogs: " + ", ".join(mismatches) + "\n")
        action = "Verified"
    print(f"{action} {len(files)} export files for {catalog['count']} picks.")


if __name__ == "__main__":
    main()
