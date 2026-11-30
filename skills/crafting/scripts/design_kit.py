#!/usr/bin/env python3
"""Design workspace helper for the crafting skill.

Commands (run from the project root; --dir defaults to .design):
  init  --surfaces web,ios     create the workspace files that do not exist yet
  log   --tool T --note N      price a research call and refuse it when over budget (exit 2)
  spend                        show research spend against the budget
  check                        verify journeys, that every touchpoint has every required state, the
                               Angle section of BRIEF.md, a numeric budget on every interaction of an
                               interactive surface, a solving reference (or explorations) per
                               interactive touchpoint, a quality-pass file, and a critic pass; once
                               touchpoints.json names a "build", also a measurement for every budget,
                               the build sections of the quality pass, and the claims audit (exit 1 on gaps)
  claims                       audit HANDOFF.md, quality-pass.md and reply.md: every line that claims
                               "every", "met", "measured", "verified", "tested", "passes",
                               "independent" or "no P0/P1" cites a file that exists (exit 1 on gaps)
  tools PATH                   lint an MCP tool list: each tool has a description with a "Not for"
                               clause, an inputSchema, and all four annotation hints (exit 1 on gaps)
  reply PATH                   lint a reply draft: at most three questions, one decision each, each
                               with "I recommend" (exit 1 on gaps)

Standard library only. Makes no network calls.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# Interactive surfaces share the core states; static media (print, social, documents, and so on)
# have no loading or error moment, so their "states" are the variants that must be designed.
CORE_STATES = ("ideal", "empty", "loading", "error")
SURFACE_STATES = {
    # Terminal
    "cli": CORE_STATES + ("non-tty", "no-color", "json"),
    "tui": CORE_STATES + ("narrow-terminal", "no-color", "keyboard-focus"),
    # Screens
    "web": CORE_STATES + ("keyboard-focus", "narrow", "dark"),
    "ios": CORE_STATES + ("offline", "large-text", "dark"),
    "android": CORE_STATES + ("offline", "large-text", "dark"),
    "macos": CORE_STATES + ("keyboard-focus", "narrow-window", "dark"),
    "windows": CORE_STATES + ("keyboard-focus", "narrow-window", "dark"),
    # Ambient
    "watch": CORE_STATES + ("glance", "always-on", "large-text"),
    "tv": CORE_STATES + ("focus", "safe-area", "large-text"),
    "car": CORE_STATES + ("driving", "night", "voice-only"),
    "spatial": CORE_STATES + ("gaze-focus", "immersive", "large-text"),
    "kiosk": CORE_STATES + ("idle", "timeout", "reach-range"),
    "device": CORE_STATES + ("setup", "offline", "firmware-update"),
    # Conversation and messaging
    "chat": CORE_STATES + ("streaming", "tool-call", "interrupted"),
    "voice": CORE_STATES + ("no-match", "no-input", "barge-in"),
    "notification": ("ideal", "grouped", "actioned", "dark"),
    "email": ("ideal", "dark", "images-off", "narrow", "plain-text"),
    "sms": ("ideal", "long-message", "opt-out"),
    # Agents
    "api": CORE_STATES + ("validation-error", "rate-limited", "auth-error"),
    "mcp": CORE_STATES + ("validation-error", "auth-error", "large-result"),
    "a2a": CORE_STATES + ("input-required", "cancelled", "auth-error"),
    "webhook": ("ideal", "retry", "signature-failure", "replay"),
    "agent-docs": ("ideal", "ambiguity", "outdated"),
    # Social, physical, and media
    "social": ("ideal", "square", "vertical", "link-preview", "sound-off", "safe-zone"),
    "print": ("ideal", "bleed", "grayscale", "long-copy", "preflight"),
    "packaging": ("ideal", "dieline", "shelf-distance", "regulatory-panel", "preflight"),
    "signage": ("ideal", "viewing-distance", "low-light", "sequence", "tactile"),
    "presentation": ("ideal", "projector", "handout", "speaker-notes"),
    "video": ("ideal", "sound-off", "vertical", "thumbnail"),
    "document": ("ideal", "print", "screen-reader", "long-content"),
    "dataviz": CORE_STATES + ("color-blind", "dense", "table-alternative"),
}
SURFACES = tuple(SURFACE_STATES)
INTERACTION_FIELDS = ("trigger", "feedback", "motion", "reduced_motion")
# Surfaces where a person acts and waits: their interactions carry a time budget and get a quality pass
# (reference/quality-bar.md).
INTERACTIVE_SURFACES = ("cli", "tui", "web", "ios", "android", "macos", "windows", "watch", "tv", "car",
                        "spatial", "kiosk", "device", "chat", "voice")
BUDGET = re.compile(r"\d+(\.\d+)?\s*(ms|s|sec|seconds?|min|minutes?)\b")
# A touchpoint that fetches over the network also designs what happens when a fetch fails after one
# succeeded, when it succeeds with nothing in it, and when it fails with nothing cached
# (reference/states.md, "Failure").
NETWORK_STATES = ("error-after-success", "empty-response", "cold-error")
RESULTS = ("met", "missed")
# Once something runs, the quality pass records these build checks (reference/quality-bar.md).
AT_SECTION = "## Keyboard and assistive technology"
AT_CHECKS = ("axe", "focus after", "skip link", "errors", "contrast", "zoom", "names")
DETAILS_SECTION = "## Interaction details"
MIN_EXPLORATIONS = 3

# Parallel Task API, USD per run (docs.parallel.ai pricing, 2026-10-24). "-fast" variants cost the same.
TASK_PRICES = {"lite": 0.005, "base": 0.01, "core": 0.025, "core2x": 0.05, "pro": 0.10,
               "ultra": 0.30, "ultra2x": 0.60, "ultra4x": 1.20, "ultra8x": 2.40}
# Parallel Search list prices, USD per call or per URL; the OAuth free tier may make these $0.
SEARCH_PRICES = {"parallel-search.web_search": 0.005, "parallel-search.web_fetch": 0.001}
PAID_TASK_TOOLS = ("parallel-task.createDeepResearch", "parallel-task.createTaskGroup")
DEFAULT_BUDGET = {"usd": 0.30, "firecrawl_credits": 15, "mobbin_searches": 10}
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def fail(message, code=1):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def read_json(path):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        fail(f"{path} does not exist; run init first")
    except json.JSONDecodeError as error:
        fail(f"{path} is not valid JSON: {error}")


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def required_states(surface):
    return SURFACE_STATES[surface]


def cmd_init(args):
    surfaces = [s.strip() for s in args.surfaces.split(",") if s.strip()]
    unknown = [s for s in surfaces if s not in SURFACES]
    if not surfaces or unknown:
        fail(f"--surfaces must list some of {', '.join(SURFACES)}; got {args.surfaces!r}")
    root = Path(args.dir)
    for sub in ("research/img", "mockups", "board"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    created = []
    touchpoints = root / "touchpoints.json"
    if not touchpoints.exists():
        write_json(touchpoints, {"surfaces": surfaces, "journeys": [], "touchpoints": []})
        created.append(touchpoints)
    ledger = root / "ledger.json"
    if not ledger.exists():
        write_json(ledger, {"budget": dict(DEFAULT_BUDGET), "entries": []})
        created.append(ledger)
    for path in created:
        print(f"created {path}")
    print("required states per touchpoint:")
    for surface in surfaces:
        print(f"  {surface}: {', '.join(required_states(surface))}")


def totals(entries):
    result = {"usd": 0.0, "firecrawl_credits": 0, "mobbin_searches": 0}
    for entry in entries:
        result["usd"] += entry.get("usd", 0)
        result["firecrawl_credits"] += entry.get("credits", 0)
        result["mobbin_searches"] += entry.get("mobbin_searches", 0)
    result["usd"] = round(result["usd"], 4)
    return result


def price(args):
    if args.count < 1:
        fail("--count must be at least 1")
    entry = {"tool": args.tool, "count": args.count, "usd": 0.0, "credits": 0, "mobbin_searches": 0}
    if args.tool in PAID_TASK_TOOLS:
        processor = re.sub(r"-fast$", "", args.processor or "")
        if processor not in TASK_PRICES:
            fail(f"{args.tool} needs --processor, one of {', '.join(TASK_PRICES)} (optionally -fast)")
        entry["processor"] = args.processor
        entry["usd"] = round(TASK_PRICES[processor] * args.count, 4)
    elif args.tool in SEARCH_PRICES:
        entry["usd"] = round(SEARCH_PRICES[args.tool] * args.count, 4)
    elif args.tool.startswith("firecrawl."):
        entry["credits"] = args.credits if args.credits is not None else args.count
    elif args.tool.startswith("mobbin.search_"):
        entry["mobbin_searches"] = args.count
    return entry


def cmd_log(args):
    path = Path(args.dir) / "ledger.json"
    ledger = read_json(path)
    entry = price(args)
    budget = {**DEFAULT_BUDGET, **ledger.get("budget", {})}
    after = totals(ledger.get("entries", []) + [entry])
    over = [key for key in budget if after[key] > budget[key] + 1e-9]
    if over and not args.approved:
        details = ", ".join(f"{key} {after[key]} > {budget[key]}" for key in over)
        fail(f"over budget ({details}); ask the user, then rerun with --approved", code=2)
    entry.update(note=args.note, at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if over:
        entry["approved_over_budget"] = True
    ledger.setdefault("entries", []).append(entry)
    write_json(path, ledger)
    print(f"logged {args.tool}: ${entry['usd']:.3f}, {entry['credits']} credits, "
          f"{entry['mobbin_searches']} Mobbin searches; total ${after['usd']:.3f} of ${budget['usd']:.2f}")


def cmd_spend(args):
    ledger = read_json(Path(args.dir) / "ledger.json")
    budget = {**DEFAULT_BUDGET, **ledger.get("budget", {})}
    spent = totals(ledger.get("entries", []))
    print(f"Parallel (USD): ${spent['usd']:.3f} of ${budget['usd']:.2f}")
    print(f"Firecrawl credits: {spent['firecrawl_credits']} of {budget['firecrawl_credits']}")
    print(f"Mobbin searches: {spent['mobbin_searches']} of {budget['mobbin_searches']}")
    print(f"Logged calls: {len(ledger.get('entries', []))}")


ANGLE_FIELDS = ("Moment before:", "Moment after:", "Tell a friend:", "Category default:",
                "Touchpoint question:", "Angles considered:", "Chosen angle:")
MIN_ANGLES = 8
VERDICT = re.compile(r"^\W*verdict\W*:", re.IGNORECASE | re.MULTILINE)


def check_angle(brief):
    if "## Angle" not in brief:
        return ["BRIEF.md: missing the '## Angle' section (see reference/angle.md)"]
    section = brief.split("## Angle", 1)[1].split("\n## ", 1)[0]
    gaps = [f"BRIEF.md Angle: missing {field!r}" for field in ANGLE_FIELDS if field not in section]
    if "Angles considered:" in section:
        listed = section.split("Angles considered:", 1)[1].split("Chosen angle:", 1)[0]
        count = len(re.findall(r"^\s*[-*] \S", listed, re.MULTILINE))
        if count < MIN_ANGLES:
            gaps.append(f"BRIEF.md Angle: {count} angles considered; write at least {MIN_ANGLES}")
    return gaps


def has_critic_pass(root):
    return any(VERDICT.search(path.read_text()) for path in (root / "critique").glob("*.md"))


# Published image assets ship with alt text and the words that go out with them (caption, forward
# message, story overlay), so every non-skipped state records both.
PUBLISHED_SURFACES = ("social",)
PUBLISHED_FIELDS = (("alt", "alt text"), ("copy", "post copy"))


def check_measured(tid, name, interaction):
    """Once a build runs, every budget has a fast and a throttled time and a result, or a reason."""
    if str(interaction.get("not_measurable", "")).strip():
        return []
    where = f"{tid}: interaction {name}"
    measured = interaction.get("measured")
    if not isinstance(measured, dict):
        return [f"{where} needs \"measured\": {{\"fast\": ..., \"throttled\": ...}} or a \"not_measurable\" reason"]
    gaps = [f"{where}: measured.{net} needs a number and unit" for net in ("fast", "throttled")
            if not BUDGET.search(str(measured.get(net, "")))]
    result = interaction.get("result")
    if result not in RESULTS:
        gaps.append(f"{where}: result must be one of {', '.join(RESULTS)}")
    elif result == "missed" and not str(interaction.get("stop", "")).strip():
        gaps.append(f"{where}: a missed budget blocks handoff; fix it or name the stop that accepted it (\"stop\")")
    return gaps


def section(text, heading):
    if heading not in text:
        return None
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def check_quality_pass_build(text):
    gaps = []
    at = section(text, AT_SECTION)
    if at is None:
        gaps.append(f"quality-pass.md: missing '{AT_SECTION}' for the build (see reference/quality-bar.md)")
    else:
        gaps.extend(f"quality-pass.md {AT_SECTION[3:]}: no line for {check!r}" for check in AT_CHECKS
                    if check not in at.lower())
    if section(text, DETAILS_SECTION) is None:
        gaps.append(f"quality-pass.md: missing '{DETAILS_SECTION}', each applicable row graded on the build")
    return gaps


def check_explorations(root):
    path = root / "research" / "explorations.md"
    if not path.is_file():
        return [f"a touchpoint has reference \"none\": save research/explorations.md with at least "
                f"{MIN_EXPLORATIONS} working prototypes (see reference/quality-bar.md)"]
    parts = re.split(r"^## ", path.read_text(), flags=re.MULTILINE)[1:]
    used = [part for part in parts if re.search(r"^Main task:", part, re.MULTILINE | re.IGNORECASE)]
    if len(used) < MIN_EXPLORATIONS:
        return [f"research/explorations.md: {len(used)} prototypes with a 'Main task:' line; "
                f"use at least {MIN_EXPLORATIONS} for the main task"]
    return []


def check_touchpoints(root):
    data = read_json(root / "touchpoints.json")
    gaps = []
    built = bool(str(data.get("build", "")).strip())
    unsolved = False
    surfaces = data.get("surfaces", [])
    for surface in surfaces:
        if surface not in SURFACES:
            gaps.append(f"unknown surface {surface!r} in surfaces")
    touchpoints = data.get("touchpoints", [])
    if not touchpoints:
        gaps.append("no touchpoints defined")
    seen, covered, skipped = set(), 0, 0
    for index, touchpoint in enumerate(touchpoints):
        tid = touchpoint.get("id", f"#{index}")
        if not isinstance(tid, str) or not ID.match(tid):
            gaps.append(f"{tid}: id must match {ID.pattern}")
        if tid in seen:
            gaps.append(f"{tid}: duplicate id")
        seen.add(tid)
        surface = touchpoint.get("surface")
        if surface not in SURFACES:
            gaps.append(f"{tid}: surface must be one of {', '.join(SURFACES)}")
            continue
        if surfaces and surface not in surfaces:
            gaps.append(f"{tid}: surface {surface} is not listed in surfaces")
        if not str(touchpoint.get("job", "")).strip():
            gaps.append(f"{tid}: missing job")
        states = touchpoint.get("states", {})
        interactive = surface in INTERACTIVE_SURFACES
        if interactive:
            reference = str(touchpoint.get("reference", "")).strip()
            if not reference:
                gaps.append(f"{tid}: needs \"reference\": the reference that solves it, or \"none\"")
            unsolved = unsolved or reference.lower() == "none"
        required = required_states(surface)
        if interactive and touchpoint.get("networked"):
            required += NETWORK_STATES
        for state in required:
            if state not in states:
                gaps.append(f"{tid}: missing required state {state!r} (mock it or add a skip reason)")
        for state, spec in states.items():
            spec = spec if isinstance(spec, dict) else {}
            if str(spec.get("skip", "")).strip():
                skipped += 1
            elif not spec.get("mockup"):
                gaps.append(f"{tid}.{state}: needs a mockup path or a skip reason")
            elif not (root / spec["mockup"]).is_file():
                gaps.append(f"{tid}.{state}: mockup {spec['mockup']} not found under {root}")
            else:
                covered += 1
            if surface in PUBLISHED_SURFACES and not str(spec.get("skip", "")).strip():
                for field, label in PUBLISHED_FIELDS:
                    if not str(spec.get(field, "")).strip():
                        gaps.append(f"{tid}.{state}: needs {label} (\"{field}\") for this asset")
        for position, interaction in enumerate(touchpoint.get("interactions", [])):
            name = interaction.get("id", f"#{position}")
            for field in INTERACTION_FIELDS:
                if not str(interaction.get(field, "")).strip():
                    gaps.append(f"{tid}: interaction {name} is missing {field}")
            if interactive and not BUDGET.search(str(interaction.get("budget", ""))):
                gaps.append(f"{tid}: interaction {name} needs a budget with a number and unit (\"100 ms\")")
            if interactive and built:
                gaps.extend(check_measured(tid, name, interaction))
    for surface in surfaces:
        if surface in SURFACES and not any(t.get("surface") == surface for t in touchpoints):
            gaps.append(f"surface {surface} has no touchpoints")
    for index, journey in enumerate(data.get("journeys", [])):
        jid = journey.get("id", f"#{index}")
        for field in ("actor", "goal"):
            if not str(journey.get(field, "")).strip():
                gaps.append(f"journey {jid}: missing {field}")
        steps = journey.get("steps", [])
        if not steps:
            gaps.append(f"journey {jid}: no steps")
        for step in steps:
            if step not in seen:
                gaps.append(f"journey {jid}: step {step!r} is not a touchpoint id")
    brief = root / "BRIEF.md"
    if brief.is_file():
        gaps.extend(check_angle(brief.read_text()))
    if unsolved:
        gaps.extend(check_explorations(root))
    interactive = any(t.get("interactions") and t.get("surface") in INTERACTIVE_SURFACES for t in touchpoints)
    quality_pass = root / "quality-pass.md"
    if interactive and not quality_pass.is_file():
        gaps.append("no quality pass: save .design/quality-pass.md (see reference/quality-bar.md)")
    elif interactive and built:
        gaps.extend(check_quality_pass_build(quality_pass.read_text()))
    if built:
        gaps.extend(audit_claims(root))
    if touchpoints and not has_critic_pass(root):
        gaps.append("no critic pass: save .design/critique/<round>-critic.md with a 'Verdict:' line "
                    "(see reference/critic.md)")
    return gaps, len(touchpoints), covered, skipped


CLAIM_FILES = ("HANDOFF.md", "quality-pass.md", "reply.md")
CLAIM = re.compile(r"\b(every|met|measured|verified|tested|pass(es|ed)?|independent(ly)?|no P[01])\b",
                   re.IGNORECASE)
CITATION = re.compile(r"`([^`\s]+)`|\]\(([^)\s]+)\)")


def claim_blocks(text):
    """Paragraphs, list items (with continuation lines) and whole tables; headings and code skipped."""
    blocks, current, kind, fenced = [], None, None, False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            fenced, current = not fenced, None
            continue
        if fenced or not stripped or stripped.startswith("#"):
            current = None
            continue
        if stripped.startswith("|"):
            new_kind = "table"
        elif re.match(r"^(?:[-*]|\d+[.)])\s+\S", stripped):
            new_kind = "item"
        else:
            new_kind = "text"
        continues = current is not None and (new_kind == kind or (kind == "item" and new_kind == "text"
                                                                   and line.startswith((" ", "\t"))))
        if continues and not (new_kind == "item" and kind == "item"):
            current.append(stripped)
        else:
            current, kind = [stripped], new_kind
            blocks.append(current)
    return [" ".join(block) for block in blocks]


def cited_paths(block):
    for match in CITATION.finditer(block):
        target = (match.group(1) or match.group(2)).split("#", 1)[0]
        if target.startswith(("http://", "https://")):
            yield target, True
        elif "/" in target or re.search(r"\.[A-Za-z0-9]{1,5}$", target):
            yield target, None


def audit_claims(root):
    gaps = []
    for name in CLAIM_FILES:
        path = root / name
        if not path.is_file():
            continue
        for block in claim_blocks(path.read_text()):
            if not CLAIM.search(block):
                continue
            excerpt = block[:70]
            paths = list(cited_paths(block))
            if not paths:
                gaps.append(f"{name}: claim cites no file: {excerpt!r}")
            for target, is_url in paths:
                if not is_url and not any((base / target).exists() for base in (root, root.parent)):
                    gaps.append(f"{name}: cited {target} does not exist: {excerpt!r}")
    return gaps


def cmd_claims(args):
    gaps = audit_claims(Path(args.dir))
    for gap in gaps:
        print(f"gap: {gap}")
    print(f"{len(gaps)} gaps")
    sys.exit(1 if gaps else 0)


def cmd_check(args):
    gaps, count, covered, skipped = check_touchpoints(Path(args.dir))
    for gap in gaps:
        print(f"gap: {gap}")
    print(f"{count} touchpoints, {covered} states mocked, {skipped} skipped with reasons, {len(gaps)} gaps")
    sys.exit(1 if gaps else 0)


TOOL_HINTS = ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint")


def lint_tools(data):
    tools = data.get("tools", data) if isinstance(data, dict) else data
    if not isinstance(tools, list) or not tools:
        return ["no tools found (expected a list or an object with a \"tools\" list)"]
    gaps = []
    for index, tool in enumerate(tools):
        name = tool.get("name", f"#{index}")
        if not re.search(r"\bnot for\b", str(tool.get("description", "")), re.IGNORECASE):
            gaps.append(f"{name}: description needs a 'Not for X; use Y' clause")
        if not isinstance(tool.get("inputSchema"), dict):
            gaps.append(f"{name}: missing inputSchema")
        annotations = tool.get("annotations") or {}
        for hint in TOOL_HINTS:
            if not isinstance(annotations.get(hint), bool):
                gaps.append(f"{name}: annotations.{hint} must be true or false")
    return gaps


def reply_blocks(text):
    """Split Markdown into list items (with their continuation lines) and other non-empty lines."""
    blocks, current = [], None
    for line in text.splitlines():
        if re.match(r"^\s*(?:[-*]|\d+[.)])\s+\S", line):
            current = [line.strip()]
            blocks.append(current)
        elif current is not None and line.startswith((" ", "\t")) and line.strip():
            current.append(line.strip())
        else:
            current = None
            if line.strip() and not line.lstrip().startswith(("#", "!", "|", "```")):
                blocks.append([line.strip()])
    return [" ".join(block) for block in blocks]


def lint_reply(text):
    prose = re.sub(r"```.*?```|`[^`]*`", "", text, flags=re.DOTALL)
    questions = [block for block in reply_blocks(prose) if "?" in block]
    gaps = []
    if len(questions) > 3:
        gaps.append(f"{len(questions)} questions; ask at most three and record the rest as defaults")
    for block in questions:
        excerpt = block[:70]
        if block.count("?") > 1:
            gaps.append(f"one question per decision: {excerpt!r}")
        if not re.search(r"\brecommend", block, re.IGNORECASE):
            gaps.append(f"question without 'I recommend ... because ...': {excerpt!r}")
    return gaps


def cmd_reply(args):
    gaps = lint_reply(Path(args.path).read_text())
    for gap in gaps:
        print(f"gap: {gap}")
    print(f"{len(gaps)} gaps")
    sys.exit(1 if gaps else 0)


def cmd_tools(args):
    gaps = lint_tools(read_json(Path(args.path)))
    for gap in gaps:
        print(f"gap: {gap}")
    print(f"{len(gaps)} gaps")
    sys.exit(1 if gaps else 0)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", default=".design", help="design workspace directory (default .design)")
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="create workspace files that do not exist yet")
    init.add_argument("--surfaces", required=True, help=f"comma-separated: {', '.join(SURFACES)}")
    init.set_defaults(func=cmd_init)

    log = commands.add_parser("log", help="price and record a research call before making it")
    log.add_argument("--tool", required=True, help="module.function, e.g. parallel-task.createDeepResearch")
    log.add_argument("--processor", help="Parallel Task processor, e.g. pro, base, lite-fast")
    log.add_argument("--count", type=int, default=1, help="runs, rows, searches, or URLs (default 1)")
    log.add_argument("--credits", type=int, help="Firecrawl credits (default: --count)")
    log.add_argument("--note", required=True, help="the question this call answers")
    log.add_argument("--approved", action="store_true", help="the user approved going over budget")
    log.set_defaults(func=cmd_log)

    spend = commands.add_parser("spend", help="show research spend against the budget")
    spend.set_defaults(func=cmd_spend)

    check = commands.add_parser("check", help="verify state coverage; exit 1 on gaps")
    check.set_defaults(func=cmd_check)

    claims = commands.add_parser("claims", help="audit claims in the handoff files; exit 1 on gaps")
    claims.set_defaults(func=cmd_claims)

    tools = commands.add_parser("tools", help="lint an MCP tool list; exit 1 on gaps")
    tools.add_argument("path", help="tools.json: a list of tools or an object with a tools list")
    tools.set_defaults(func=cmd_tools)

    reply = commands.add_parser("reply", help="lint a reply draft; exit 1 on gaps")
    reply.add_argument("path", help="the reply draft, e.g. .design/reply.md")
    reply.set_defaults(func=cmd_reply)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
