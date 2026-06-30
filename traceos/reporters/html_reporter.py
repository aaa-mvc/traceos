"""HTML reporter — generates self-contained report.html via Jinja2."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Template

from traceos.reporters.json_reporter import generate_json_report


# ── Self-contained HTML template ──────────────────────
# No external CSS/JS. No React/Next.js. Opens offline.

REPORT_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Trace Report: {{ config.name }}</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
       background: #f5f5f5; color: #333; padding: 24px; max-width: 960px; margin: 0 auto; }
h1 { font-size: 24px; margin-bottom: 4px; }
h2 { font-size: 18px; margin: 24px 0 12px; border-bottom: 2px solid #2196F3; padding-bottom: 4px; }
.subtitle { color: #666; font-size: 14px; margin-bottom: 24px; }
.card { background: #fff; border-radius: 8px; padding: 16px; margin-bottom: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
.metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }
.metric { text-align: center; padding: 16px; background: #f0f7ff; border-radius: 6px; }
.metric .value { font-size: 28px; font-weight: bold; color: #2196F3; }
.metric .label { font-size: 12px; color: #666; margin-top: 4px; text-transform: uppercase; }
.metric.success .value { color: #4CAF50; }
table { width: 100%; border-collapse: collapse; margin: 8px 0; }
th, td { padding: 8px 12px; text-align: left; border-bottom: 1px solid #eee; font-size: 13px; }
th { font-weight: 600; color: #666; font-size: 11px; text-transform: uppercase; }
.event-row { font-size: 12px; }
.event-type { font-family: monospace; font-size: 11px; color: #555; }
.event-time { color: #999; }
.status-ok { color: #4CAF50; }
.status-fail { color: #f44336; }
.config-block { background: #fafafa; border-radius: 4px; padding: 12px;
                font-family: monospace; font-size: 12px; overflow-x: auto;
                max-height: 400px; overflow-y: auto; white-space: pre-wrap; }
.empty { color: #999; font-style: italic; padding: 16px; text-align: center; }
</style>
</head>
<body>

<h1>Trace Report</h1>
<p class="subtitle">
  <strong>{{ config.name }}</strong> &mdash;
  Run: <code>{{ run_id }}</code> &mdash;
  Plugin: {{ plugin }} &mdash;
  {{ created_at }}
</p>

<!-- Summary -->
<h2>Summary</h2>
<div class="card">
  <div class="metrics">
    <div class="metric{% if summary.success_rate and summary.success_rate > 0.8 %} success{% endif %}">
      <div class="value">{{ "%.1f"|format(summary.success_rate * 100) if summary.success_rate is not none else '-' }}%</div>
      <div class="label">Success Rate</div>
    </div>
    <div class="metric">
      <div class="value">{{ summary.num_episodes }}</div>
      <div class="label">Episodes</div>
    </div>
    <div class="metric">
      <div class="value">{{ summary.num_success }}</div>
      <div class="label">Successful</div>
    </div>
    <div class="metric">
      <div class="value">{{ summary.num_events }}</div>
      <div class="label">Events</div>
    </div>
  </div>
</div>

<!-- Evaluation -->
{% if evaluation %}
<h2>Evaluation</h2>
<div class="card">
  <table>
    <tr><th>Task</th><td>{{ evaluation.get('task_name', '-') }}</td></tr>
    <tr><th>Success Rate</th><td>{{ "%.1f"|format(evaluation.get('success_rate', 0) * 100) }}%</td></tr>
    <tr><th>Episodes</th><td>{{ evaluation.get('num_episodes', 0) }}</td></tr>
    <tr><th>Successful</th><td>{{ evaluation.get('num_success', 0) }}</td></tr>
    {% for key, val in evaluation.get('metrics', {}).items() %}
    <tr><th>{{ key }}</th><td>{{ val }}</td></tr>
    {% endfor %}
  </table>
</div>
{% endif %}

<!-- Event Timeline -->
{% if events and events.timeline %}
<h2>Event Timeline ({{ events.total }} events)</h2>
<div class="card">
  <table>
    <tr><th>#</th><th>Event</th><th>Timestamp</th></tr>
    {% for evt in events.timeline %}
    <tr class="event-row">
      <td>{{ loop.index }}</td>
      <td class="event-type">{{ evt.event_type }}</td>
      <td class="event-time">{{ evt.timestamp[:19] }}</td>
    </tr>
    {% endfor %}
  </table>
</div>
{% endif %}

<!-- Failure Analysis -->
{% if evaluation and evaluation.get('per_episode') %}
<h2>Episode Details</h2>
<div class="card">
  <table>
    <tr><th>Episode</th><th>Result</th><th>Duration (s)</th></tr>
    {% for ep in evaluation.per_episode %}
    <tr>
      <td>{{ ep.get('episode_id', loop.index) }}</td>
      <td class="{% if ep.get('success') %}status-ok{% else %}status-fail{% endif %}">
        {{ 'SUCCESS' if ep.get('success') else 'FAILED' }}
      </td>
      <td>{{ "%.1f"|format(ep.get('duration_s', 0)) }}</td>
    </tr>
    {% endfor %}
  </table>
</div>
{% endif %}

<!-- Config Snapshot -->
{% if config %}
<h2>Config Snapshot</h2>
<div class="card">
  <div class="config-block">{{ config_json }}</div>
</div>
{% endif %}

<footer style="text-align: center; color: #999; font-size: 12px; margin-top: 48px; padding: 16px;">
  Generated by TraceOS Trace Report v0.1.0
</footer>

</body>
</html>"""


def generate_html_report(run_dir: Path) -> str:
    """Generate a self-contained HTML report from a Run's artifacts.

    Args:
        run_dir: Path to outputs/<run-id>/

    Returns:
        HTML string.
    """
    import json

    data = generate_json_report(run_dir)
    config = data.get("config", {})
    plugin = config.get("dataset", {}).get("plugin", config.get("metadata", {}).get("project", "-"))

    created_at = ""
    if data.get("events", {}).get("timeline"):
        created_at = data["events"]["timeline"][0].get("timestamp", "")[:19]

    template = Template(REPORT_TEMPLATE)
    return template.render(
        run_id=data["run_id"],
        config=config,
        config_json=json.dumps(config, indent=2),
        plugin=plugin,
        created_at=created_at,
        summary=data.get("summary", {}),
        evaluation=data.get("evaluation"),
        events=data.get("events"),
    )


def write_html_report(run_dir: Path, output_path: Path | None = None) -> Path:
    """Generate and write the HTML report.

    Returns the path to the written file.
    """
    html = generate_html_report(run_dir)
    dest = output_path or (Path(run_dir) / "report.html")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    return dest
