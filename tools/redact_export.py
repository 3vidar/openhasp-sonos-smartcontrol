#!/usr/bin/env python3
"""
Redact common sensitive values from Home Assistant / openHASP exports.

Usage:
  python redact_export.py /path/to/input_folder /path/to/output_folder

What it does (best-effort):
- Replaces IPv4 addresses with "<IP_ADDRESS>"
- Replaces JSON fields like wifi.ssid, wifi.pass, mqtt.host/user/pass with placeholders
- Leaves structure intact so you can diff/commit safely

NOTE: Always review the output before publishing.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

IP_RE = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")

def redact_text(s: str) -> str:
    return IP_RE.sub("<IP_ADDRESS>", s)

def redact_json(obj):
    # openHASP style config.json
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == "wifi" and isinstance(v, dict):
                v = dict(v)
                if "ssid" in v: v["ssid"] = "YOUR_WIFI_SSID"
                if "pass" in v: v["pass"] = "YOUR_WIFI_PASSWORD"
            if k == "mqtt" and isinstance(v, dict):
                v = dict(v)
                if "host" in v: v["host"] = "YOUR_MQTT_BROKER_IP_OR_HOST"
                if "user" in v: v["user"] = "YOUR_MQTT_USERNAME"
                if "pass" in v: v["pass"] = "YOUR_MQTT_PASSWORD"
            if k in {"password","token","access_token","api_key","client_secret"}:
                v = "<REDACTED>"
            out[k] = redact_json(v)
        return out
    if isinstance(obj, list):
        return [redact_json(x) for x in obj]
    if isinstance(obj, str):
        return redact_text(obj)
    return obj

def process_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)

    if src.suffix.lower() == ".json":
        try:
            data = json.loads(src.read_text(encoding="utf-8"))
            data = redact_json(data)
            dst.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            return
        except Exception:
            # fall back to text redaction
            pass

    # YAML / JSONL / TXT / CMD, etc.
    try:
        txt = src.read_text(encoding="utf-8", errors="replace")
        dst.write_text(redact_text(txt), encoding="utf-8")
    except Exception:
        shutil.copy2(src, dst)

def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip())
        return 2

    in_dir = Path(sys.argv[1]).expanduser().resolve()
    out_dir = Path(sys.argv[2]).expanduser().resolve()

    if not in_dir.exists():
        print(f"Input folder not found: {in_dir}")
        return 1

    if out_dir.exists():
        print(f"Output folder already exists: {out_dir}\nRefusing to overwrite.")
        return 1

    for p in in_dir.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(in_dir)
        process_file(p, out_dir / rel)

    print(f"Redacted export written to: {out_dir}")
    print("Please review files before publishing.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
