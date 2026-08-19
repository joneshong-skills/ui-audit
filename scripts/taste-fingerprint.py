#!/usr/bin/env python3
"""
taste-fingerprint.py — Design fingerprint extraction and similarity analysis.

Extracts design tokens (fonts, colors, spacing, border-radius, layout patterns)
from CSS/Tailwind source files, computes a fingerprint hash, and compares against
the historical fingerprint database to detect AI-homogeneous design patterns.

Usage:
  python3 taste-fingerprint.py extract <file-or-dir>    # extract fingerprint
  python3 taste-fingerprint.py compare <file-or-dir>    # compare against DB
  python3 taste-fingerprint.py save <file-or-dir> --project <name>  # extract + save
  python3 taste-fingerprint.py history                  # show fingerprint history
  python3 taste-fingerprint.py --json ...               # JSON output

Exit codes:
  0 = unique design (similarity < 0.7)
  1 = high similarity detected (>= 0.7)
  2 = error
"""

import argparse
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

DB_DIR = os.path.expanduser("~/.claude/data/taste-fingerprints")
INDEX_PATH = os.path.join(DB_DIR, "index.json")
FP_DIR = os.path.join(DB_DIR, "fingerprints")

# --- Typography Cliches ---

FONT_WARN = {
    "inter", "roboto", "arial", "helvetica", "system-ui", "sans-serif",
    "open sans", "lato", "montserrat", "poppins",
}

FONT_OVERUSED = {
    "space grotesk", "space mono", "dm sans", "plus jakarta sans",
}

# --- Color Cliches ---

COLOR_CLICHE_PATTERNS = [
    # Purple gradient (AI default)
    (r"#7[cC]3[aA][eE][dD]|#4[fF]46[eE]5|#6366[fF]1|#8B5CF6", "Purple/indigo gradient (AI cliche)"),
    # Blue-purple hero + grey body
    (r"#3B82F6.*#6366F1|#6366F1.*#3B82F6", "Blue-purple combo (AI default)"),
    # Pure black/white with single accent
    (r"(?:#000000|#ffffff).*(?:#000000|#ffffff)", "Pure black/white (consider warm neutrals)"),
]

# --- Layout Patterns ---

LAYOUT_KEYWORDS = {
    "grid": "css-grid",
    "flex": "flexbox",
    "grid-cols": "tailwind-grid",
    "columns": "multi-column",
    "float": "legacy-float",
    "absolute": "positioned",
    "sticky": "sticky-layout",
}


def extract_colors(content: str) -> list[str]:
    """Extract hex colors from CSS/Tailwind content."""
    hex_pattern = r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"
    colors = re.findall(hex_pattern, content)
    # Normalize to lowercase 6-char
    normalized = []
    for c in colors:
        c = c.lower()
        if len(c) == 4:  # #abc → #aabbcc
            c = f"#{c[1]*2}{c[2]*2}{c[3]*2}"
        normalized.append(c)
    return list(dict.fromkeys(normalized))  # dedupe, preserve order


def extract_fonts(content: str) -> list[str]:
    """Extract font family references from CSS content."""
    patterns = [
        r"font-family:\s*['\"]?([^;'\"]+)",
        r"fontFamily:\s*['\"]([^'\"]+)",
        r"font-\[([^\]]+)\]",  # Tailwind arbitrary: font-[family]
    ]
    fonts = []
    for pat in patterns:
        for match in re.findall(pat, content, re.IGNORECASE):
            for f in match.split(","):
                f = f.strip().strip("'\"").lower()
                if f and f not in ("inherit", "initial", "unset"):
                    fonts.append(f)
    return list(dict.fromkeys(fonts))


def extract_spacing(content: str) -> dict:
    """Extract spacing system hints."""
    # Check for 4px or 8px base system
    gap_vals = re.findall(r"(?:gap|padding|margin)[-:]?\s*(\d+)(?:px|rem)", content)
    vals = [int(v) for v in gap_vals if int(v) > 0]
    if not vals:
        return {"base": "unknown", "values": []}
    # Detect base unit
    base = 8 if sum(1 for v in vals if v % 8 == 0) > len(vals) * 0.5 else 4
    return {"base": f"{base}px", "values": sorted(set(vals))[:10]}


def extract_border_radius(content: str) -> dict:
    """Extract border-radius values."""
    patterns = [
        r"border-radius:\s*(\d+(?:px|rem|%))",
        r"rounded-(\w+)",  # Tailwind
    ]
    values = []
    for pat in patterns:
        values.extend(re.findall(pat, content))
    return {"values": list(dict.fromkeys(values))[:8]}


def detect_layout_pattern(content: str) -> str:
    """Detect dominant layout approach."""
    counts = {}
    for keyword, pattern_name in LAYOUT_KEYWORDS.items():
        count = len(re.findall(r"\b" + re.escape(keyword) + r"\b", content, re.IGNORECASE))
        if count > 0:
            counts[pattern_name] = count

    if not counts:
        return "unknown"
    return max(counts, key=counts.get)


def check_typography_cliches(fonts: list[str]) -> list[dict]:
    """Check fonts against cliche lists."""
    findings = []
    for f in fonts:
        if f in FONT_WARN:
            findings.append({
                "dimension": "T2",
                "severity": "WARN",
                "description": f"Font '{f}' is an AI default — provide pairing rationale",
            })
        if f in FONT_OVERUSED:
            findings.append({
                "dimension": "T2",
                "severity": "WARN",
                "description": f"Font '{f}' is overused in AI outputs — consider alternatives",
            })
    if not fonts:
        findings.append({
            "dimension": "T2",
            "severity": "FAIL",
            "description": "No custom fonts defined — only system fonts detected",
        })
    return findings


def check_color_cliches(content: str, colors: list[str]) -> list[dict]:
    """Check color palette against known cliches."""
    findings = []
    for pattern, desc in COLOR_CLICHE_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            findings.append({
                "dimension": "T3",
                "severity": "WARN",
                "description": desc,
            })

    # Check for missing color system
    css_var_colors = re.findall(r"--[\w-]*color[\w-]*:", content, re.IGNORECASE)
    tailwind_colors = re.findall(r"(?:bg|text|border)-(?:primary|secondary|accent)", content)
    if not css_var_colors and not tailwind_colors and len(colors) > 3:
        findings.append({
            "dimension": "T3",
            "severity": "WARN",
            "description": "Colors used without a defined system (no CSS vars or Tailwind config)",
        })

    return findings


def compute_fingerprint(content: str, project: str = "unknown") -> dict:
    """Compute a design fingerprint from CSS/style content."""
    colors = extract_colors(content)
    fonts = extract_fonts(content)
    spacing = extract_spacing(content)
    border_radius = extract_border_radius(content)
    layout = detect_layout_pattern(content)

    fp_data = {
        "fonts": fonts[:5],
        "colors": colors[:10],
        "layout_pattern": layout,
        "spacing_system": spacing["base"],
        "border_radius": border_radius["values"],
    }

    # Stable hash from sorted canonical form
    canonical = json.dumps(fp_data, sort_keys=True)
    fp_hash = hashlib.sha256(canonical.encode()).hexdigest()[:16]

    return {
        "id": str(uuid.uuid4()),
        "project": project,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "fonts": fonts[:5],
        "colors": colors[:10],
        "layout_pattern": layout,
        "spacing_system": spacing["base"],
        "border_radius": border_radius["values"],
        "hash": fp_hash,
    }


def similarity_score(fp1: dict, fp2: dict) -> float:
    """Compute similarity between two fingerprints (0.0 - 1.0)."""
    scores = []

    # Font similarity (Jaccard)
    f1 = set(fp1.get("fonts", []))
    f2 = set(fp2.get("fonts", []))
    if f1 or f2:
        scores.append(len(f1 & f2) / max(len(f1 | f2), 1))

    # Color similarity (Jaccard on normalized hex)
    c1 = set(fp1.get("colors", []))
    c2 = set(fp2.get("colors", []))
    if c1 or c2:
        scores.append(len(c1 & c2) / max(len(c1 | c2), 1))

    # Layout match (binary)
    if fp1.get("layout_pattern") and fp2.get("layout_pattern"):
        scores.append(1.0 if fp1["layout_pattern"] == fp2["layout_pattern"] else 0.0)

    # Spacing match (binary)
    if fp1.get("spacing_system") and fp2.get("spacing_system"):
        scores.append(1.0 if fp1["spacing_system"] == fp2["spacing_system"] else 0.0)

    # Border radius similarity (Jaccard)
    r1 = set(fp1.get("border_radius", []))
    r2 = set(fp2.get("border_radius", []))
    if r1 or r2:
        scores.append(len(r1 & r2) / max(len(r1 | r2), 1))

    return sum(scores) / max(len(scores), 1)


def load_index() -> list[dict]:
    """Load fingerprint index."""
    if not os.path.isfile(INDEX_PATH):
        return []
    with open(INDEX_PATH, "r") as f:
        return json.load(f)


def save_to_db(fp: dict) -> str:
    """Save fingerprint to DB. Returns the fingerprint ID."""
    os.makedirs(FP_DIR, exist_ok=True)

    # Save full fingerprint
    fp_path = os.path.join(FP_DIR, f"{fp['id']}.json")
    with open(fp_path, "w") as f:
        json.dump(fp, f, indent=2)

    # Update index
    index = load_index()
    index.append({
        "id": fp["id"],
        "project": fp["project"],
        "timestamp": fp["timestamp"],
        "hash": fp["hash"],
    })
    with open(INDEX_PATH, "w") as f:
        json.dump(index, f, indent=2)

    return fp["id"]


def read_target(path: str) -> str:
    """Read CSS/style content from file or directory."""
    path = os.path.expanduser(path)
    style_extensions = {".css", ".scss", ".less", ".tsx", ".jsx", ".vue", ".svelte", ".html"}

    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    if os.path.isdir(path):
        content_parts = []
        for root, _dirs, files in os.walk(path):
            if "node_modules" in root or ".git" in root:
                continue
            for fname in files:
                if os.path.splitext(fname)[1].lower() in style_extensions:
                    fpath = os.path.join(root, fname)
                    try:
                        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                            content_parts.append(f.read())
                    except OSError:
                        pass
        return "\n".join(content_parts)

    return ""


def main():
    parser = argparse.ArgumentParser(description="Design fingerprint tool")
    parser.add_argument("command", choices=["extract", "compare", "save", "history"])
    parser.add_argument("path", nargs="?", help="File or directory to analyze")
    parser.add_argument("--project", default="unknown", help="Project name")
    parser.add_argument("--json", action="store_true", help="JSON output")
    args = parser.parse_args()

    if args.command == "history":
        index = load_index()
        if args.json:
            print(json.dumps(index, indent=2))
        else:
            print(f"# Design Fingerprint History ({len(index)} entries)\n")
            print("| # | Project | Date | Hash |")
            print("|---|---------|------|------|")
            for i, entry in enumerate(index[-20:], 1):
                date = entry["timestamp"][:10]
                print(f"| {i} | {entry['project']} | {date} | {entry['hash']} |")
        sys.exit(0)

    if not args.path:
        parser.error("path is required for extract/compare/save")

    content = read_target(args.path)
    if not content:
        print(f"Error: No style content found in {args.path}", file=sys.stderr)
        sys.exit(2)

    fp = compute_fingerprint(content, args.project)

    if args.command == "extract":
        # Extract and report fingerprint + cliche findings
        typo_findings = check_typography_cliches(fp["fonts"])
        color_findings = check_color_cliches(content, fp["colors"])
        all_findings = typo_findings + color_findings

        if args.json:
            print(json.dumps({"fingerprint": fp, "findings": all_findings}, indent=2))
        else:
            print(f"# Design Fingerprint: {args.project}\n")
            print(f"**Fonts**: {', '.join(fp['fonts']) or 'none detected'}")
            print(f"**Colors**: {', '.join(fp['colors'][:6]) or 'none detected'}")
            print(f"**Layout**: {fp['layout_pattern']}")
            print(f"**Spacing**: {fp['spacing_system']}")
            print(f"**Border Radius**: {', '.join(fp['border_radius']) or 'none detected'}")
            print(f"**Hash**: {fp['hash']}\n")

            if all_findings:
                print("## Taste Findings\n")
                for f in all_findings:
                    print(f"- [{f['dimension']}] [{f['severity']}] {f['description']}")
        sys.exit(0)

    elif args.command == "compare":
        # Compare against historical fingerprints
        index = load_index()
        similarities = []
        for entry in index:
            fp_path = os.path.join(FP_DIR, f"{entry['id']}.json")
            if os.path.isfile(fp_path):
                with open(fp_path, "r") as f:
                    stored = json.load(f)
                score = similarity_score(fp, stored)
                similarities.append({
                    "id": entry["id"],
                    "project": entry["project"],
                    "date": entry["timestamp"][:10],
                    "similarity": round(score, 3),
                })

        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        top = similarities[:5]
        high_sim = [s for s in top if s["similarity"] >= 0.7]

        if args.json:
            print(json.dumps({"fingerprint": fp, "comparisons": top, "high_similarity": len(high_sim) > 0}, indent=2))
        else:
            print(f"# Similarity Analysis\n")
            if not similarities:
                print("No historical fingerprints to compare against.")
            else:
                print("| # | Project | Date | Similarity |")
                print("|---|---------|------|------------|")
                for i, s in enumerate(top, 1):
                    flag = " **HIGH**" if s["similarity"] >= 0.7 else ""
                    print(f"| {i} | {s['project']} | {s['date']} | {s['similarity']:.1%}{flag} |")

                if high_sim:
                    print(f"\n**WARNING**: {len(high_sim)} design(s) show >= 70% similarity. Consider diversifying.")

        sys.exit(1 if high_sim else 0)

    elif args.command == "save":
        fp_id = save_to_db(fp)
        if args.json:
            print(json.dumps({"saved": True, "id": fp_id, "fingerprint": fp}, indent=2))
        else:
            print(f"Fingerprint saved: {fp_id}")
            print(f"Project: {fp['project']}, Hash: {fp['hash']}")
        sys.exit(0)


if __name__ == "__main__":
    main()
