"""Offline HTML and Markdown report rendering."""

from __future__ import annotations

import html
from typing import Any


def render_html(result: dict[str, Any]) -> str:
    audit_rows = "".join(
        f"<tr><th>{html.escape(str(key.replace('_', ' ').title()))}</th>"
        f"<td>{html.escape(str(value))}</td></tr>"
        for key, value in result["audit"].items()
    )
    site_rows = []
    for site in result["sites"]:
        change = site["recent_demand_change_percent"]
        change_text = "Unavailable" if change is None else f"{change:+.1f}%"
        site_rows.append(
            "<tr>"
            f"<td>{html.escape(site['site_id'])}</td>"
            f"<td>{site['screening_score']:.1f}</td>"
            f"<td>{html.escape(site['priority'])}</td>"
            f"<td>{site['anomaly_count']}</td>"
            f"<td>{site['longest_overnight_streak']}</td>"
            f"<td>{change_text}</td>"
            f"<td>{site['total_liters']:,.1f}</td>"
            "</tr>"
        )
    anomaly_rows = []
    for anomaly in result["anomalies"][:100]:
        anomaly_rows.append(
            "<tr>"
            f"<td>{html.escape(anomaly['site_id'])}</td>"
            f"<td>{html.escape(anomaly['timestamp'])}</td>"
            f"<td>{anomaly['liters']:.2f}</td>"
            f"<td>{anomaly['peer_median_liters']:.2f}</td>"
            f"<td>{anomaly['robust_deviation_score']:.2f}</td>"
            "</tr>"
        )
    note_items = "".join(f"<li>{html.escape(note)}</li>" for note in result["notes"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FlowSentry report</title>
<style>
body{{font:16px/1.55 system-ui,sans-serif;max-width:1120px;margin:36px auto;padding:0 20px;color:#172033;background:#f6f8fb}}
h1,h2{{line-height:1.2}}h1{{font-size:2.3rem}}.lead{{color:#526075;max-width:780px}}
.card{{background:#fff;border:1px solid #dce3ed;border-radius:12px;padding:18px 22px;margin:18px 0;overflow:auto}}
table{{border-collapse:collapse;width:100%;font-size:.92rem}}th,td{{padding:9px 10px;border-bottom:1px solid #e8edf3;text-align:left}}
th{{background:#f1f5f9}}code{{background:#edf2f7;padding:2px 5px;border-radius:4px}}.note{{color:#526075}}
</style></head><body>
<h1>FlowSentry</h1><p class="lead">Water-meter screening report. Review site context before acting on a statistical flag.</p>
<section class="card"><h2>Site review queue</h2><table><thead><tr><th>Site</th><th>Score</th><th>Priority</th><th>Anomalies</th><th>Night streak</th><th>Demand change</th><th>Total liters</th></tr></thead>
<tbody>{''.join(site_rows) or '<tr><td colspan="7">No sites found.</td></tr>'}</tbody></table></section>
<section class="card"><h2>Highest usage anomalies</h2><table><thead><tr><th>Site</th><th>Timestamp (UTC)</th><th>Liters</th><th>Peer median</th><th>Deviation score</th></tr></thead>
<tbody>{''.join(anomaly_rows) or '<tr><td colspan="5">No anomaly exceeded the configured threshold.</td></tr>'}</tbody></table></section>
<section class="card"><h2>Input audit</h2><table><tbody>{audit_rows}</tbody></table></section>
<section class="card"><h2>Interpretation</h2><ul>{note_items}</ul><p class="note">A high score prioritizes review. It is not a leak probability or a guaranteed savings estimate.</p></section>
</body></html>"""


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# FlowSentry summary",
        "",
        "This report ranks sites for human review. A statistical flag does not confirm a leak.",
        "",
        "| Site | Score | Priority | Anomalies | Overnight streak | Demand change |",
        "| --- | ---: | --- | ---: | ---: | ---: |",
    ]
    for site in result["sites"]:
        change = site["recent_demand_change_percent"]
        change_text = "—" if change is None else f"{change:+.1f}%"
        lines.append(
            f"| {site['site_id']} | {site['screening_score']:.1f} | {site['priority']} "
            f"| {site['anomaly_count']} | {site['longest_overnight_streak']} | {change_text} |"
        )
    lines.extend(["", "## Input audit", ""])
    lines.extend(f"- {key.replace('_', ' ').title()}: {value}" for key, value in result["audit"].items())
    lines.extend(["", "## Notes", ""])
    lines.extend(f"- {note}" for note in result["notes"])
    return "\n".join(lines) + "\n"
