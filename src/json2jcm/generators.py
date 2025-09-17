from __future__ import annotations
import html
from typing import Any, Iterable

FULL = "\u3000"  # fullwidth space (U+3000)
ARROW = "▶"      # static arrow placed inside <summary> text

def _iter_items(d: dict, sort_keys: bool) -> Iterable[tuple[str, Any]]:
    """Iterate dict items, optionally sorted by key for stable output."""
    return sorted(d.items()) if sort_keys else d.items()

def _is_primitive(v: Any) -> bool:
    return isinstance(v, (str, int, float, bool)) or v is None

def _fmt_primitive(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)

def _branch_prefix(stack_open: list[bool]) -> str:
    segs: list[str] = []
    for has_more in stack_open[:-1]:
        segs.append("│" + FULL if has_more else FULL + FULL)
    return "".join(segs)

def _connector(is_last: bool) -> str:
    return "└─ " if is_last else "├─ "

def to_jira_details_html(
    data: Any,
    *,
    sort_keys: bool = False
) -> str:
    def render_node(
        key: str | None,
        value: Any,
        stack_open: list[bool],
        is_last: bool
    ) -> str:
        branch = _branch_prefix(stack_open)
        conn = _connector(is_last)

        if _is_primitive(value):
            label = f"{html.escape(key)}: " if key else ""
            val = html.escape(_fmt_primitive(value))
            return f"{branch}{conn}{label}<code>{val}</code>"

        if isinstance(value, dict):
            children = list(_iter_items(value, sort_keys))
            header = f"{branch}{conn}<details><summary>{ARROW} [OBJ] {html.escape(key or 'root')} ({len(children)})</summary>"

            if not children:
                body = f"{branch}{FULL+FULL}└─ (empty object)"
                close = f"{branch}{FULL+FULL}</details>"
                return "\n".join([header, body, close])

            lines: list[str] = [header]
            for idx, (k, v) in enumerate(children):
                last = (idx == len(children) - 1)
                child_stack = stack_open + [not is_last]
                lines.append(render_node(k, v, child_stack, last))
            close = f"{branch}{FULL+FULL}</details>"
            lines.append(close)
            return "\n".join(lines)

        if isinstance(value, list):
            header = f"{branch}{conn}<details><summary>{ARROW} [ARR] {html.escape(key or 'root')} [{len(value)}]</summary>"

            if not value:
                body = f"{branch}{FULL+FULL}└─ (empty array)"
                close = f"{branch}{FULL+FULL}</details>"
                return "\n".join([header, body, close])

            lines: list[str] = [header]
            for idx, item in enumerate(value):
                last = (idx == len(value) - 1)
                child_key = f"{key}[{idx}]" if key else f"[{idx}]"
                child_stack = stack_open + [not is_last]
                lines.append(render_node(child_key, item, child_stack, last))
            close = f"{branch}{FULL+FULL}</details>"
            lines.append(close)
            return "\n".join(lines)

        label = f"{html.escape(key)}: " if key else ""
        val = html.escape(_fmt_primitive(str(value)))
        return f"{branch}{conn}{label}<code>{val}</code>"

    return render_node(None, data, [False], True)
