#!/usr/bin/env python3
"""Lightweight static validation for the standalone HTML application."""
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"FIC-1001", "LIC-1001", "PIC-1001", "TIC-1001"}

def check_html_scripts(path: Path) -> int:
    html = path.read_text(encoding="utf-8")
    blocks = re.findall(r"<script\b([^>]*)>(.*?)</script\s*>", html, flags=re.I | re.S)
    checked = 0
    for attrs, source in blocks:
        if re.search(r"\bsrc\s*=", attrs, flags=re.I):
            continue
        if re.search(r"""type\s*=\s*["']importmap["']""", attrs, flags=re.I):
            continue
        suffix = ".mjs" if re.search(r"""type\s*=\s*["']module["']""", attrs, flags=re.I) else ".js"
        with tempfile.NamedTemporaryFile("w", suffix=suffix, encoding="utf-8", delete=False) as tmp:
            tmp.write(source)
            temp_path = Path(tmp.name)
        try:
            subprocess.run(["node", "--check", str(temp_path)], check=True)
        finally:
            temp_path.unlink(missing_ok=True)
        checked += 1
    if checked == 0:
        raise SystemExit(f"No inline JavaScript checked in {path}")
    print(f"PASS {path.name}: {checked} inline script(s)")
    return checked

def main() -> None:
    count = check_html_scripts(ROOT / "index.html")
    count += check_html_scripts(ROOT / "pid.html")
    metadata = json.loads((ROOT / "data/control-loops.json").read_text(encoding="utf-8"))
    tags = {item["tag"] for item in metadata["loops"]}
    if tags != EXPECTED:
        raise SystemExit(f"Unexpected controller tag register: {sorted(tags)}")
    print(f"PASS control-loops.json: {len(tags)} controller records")
    pid_html = (ROOT / "pid.html").read_text(encoding="utf-8")
    for required in ("HIST_KEY", "HIST_MAX", "historianSample", "exportHistorianCsv", "historyBtn", "localStorage", "flowFactor", "speedPct", "opening", "opRange"):
        if required not in pid_html:
            raise SystemExit(f"Missing historian feature marker: {required}")
    print("PASS historian: bounded local history, sampling, UI and CSV export markers")
    thermo = json.loads((ROOT / "data/thermo-lite.json").read_text(encoding="utf-8"))
    if thermo.get("mode") != "training-estimate-only" or "Q_kW" not in thermo.get("formula", ""):
        raise SystemExit("Invalid thermo-lite metadata or duty formula")
    for required in ("thermoReport", "thermoPanel", "CP_KJ_KG_K", "Estimated thermal duty", "تقدير تدريبي فقط"):
        if required not in pid_html:
            raise SystemExit(f"Missing thermo-lite feature marker: {required}")
    print("PASS thermo-lite: metadata, nominal flow estimates, assumed Cp and training-only labels")
    symbols = json.loads((ROOT / "data/isa-symbols.json").read_text(encoding="utf-8"))
    keys = {item["key"] for item in symbols["symbols"]}
    expected_symbols = {"pump", "comp", "valve", "cv", "psv", "tank", "col", "hx", "furn", "sph"}
    if keys != expected_symbols or symbols.get("scope") != "simplified-training-legend":
        raise SystemExit("Unexpected P&ID symbol legend register")
    for required in ("renderIsaLegend", "isaBtn", "isaBox", "SYMBOL LEGEND", "not a complete or certified ISA-5.1"):
        if required not in pid_html:
            raise SystemExit(f"Missing P&ID legend UI marker: {required}")
    print(f"PASS P&ID legend: {len(keys)} bilingual training symbol records and UI markers")
    if "const art=[" not in pid_html or "viewBox=" not in pid_html or "0 0 52 46" not in pid_html:
        raise SystemExit("Missing SVG symbol previews in P&ID legend")
    print("PASS P&ID legend: inline SVG preview set")
    for required in ("renderRegister", "registerBtn", "registerBox", "ROW-", "Not provided", "Signal Relationships", "FIC-1001", "LIC-1001", "PIC-1001", "TIC-1001", "Conceptual"):
        if required not in pid_html:
            raise SystemExit(f"Missing line/signal register marker: {required}")
    print("PASS line and signal register: derived row IDs, missing-spec labels and four conceptual loop relationships")
    instrument_index = json.loads((ROOT / "data/instrument-index.json").read_text(encoding="utf-8"))
    instrument_tags = {item["tag"] for item in instrument_index["records"]}
    if instrument_tags != EXPECTED or instrument_index.get("scope") != "training-controller-instrument-index":
        raise SystemExit(f"Unexpected instrument index: {sorted(instrument_tags)}")
    for item in instrument_index["records"]:
        if item.get("range") != "Not provided" or item.get("ioChannel") != "Not assigned" or item.get("controlSystem") != "Not mapped to PLC/DCS":
            raise SystemExit(f"Unverified I/O assumptions must remain unset: {item['tag']}")
    for required in ("Instrument Index", "I/O Register", "Not assigned", "Not mapped"):
        if required not in pid_html and required not in json.dumps(instrument_index):
            raise SystemExit(f"Missing instrument index / I/O register marker: {required}")
    print("PASS instrument index and I/O register: four known loops, no invented ranges or physical I/O assignments")
    equipment = json.loads((ROOT / "data/equipment-datasheets.json").read_text(encoding="utf-8"))
    equipment_tags = {item["tag"] for item in equipment["records"]}
    if len(equipment_tags) != 71 or equipment.get("scope") != "conceptual-equipment-register":
        raise SystemExit(f"Unexpected conceptual equipment register: {len(equipment_tags)} tags")
    for item in equipment["records"]:
        for field in ("designPressure", "designTemperature", "material", "designCode", "vendorData"):
            if item.get(field) != "Not provided":
                raise SystemExit(f"Unverified mechanical data must remain unset: {item['tag']} {field}")
    for required in ("Equipment Register", "mode==='equipment'", "Simulated process values", "Not provided"):
        if required not in pid_html:
            raise SystemExit(f"Missing equipment register UI marker: {required}")
    print(f"PASS equipment register: {len(equipment_tags)} tags, simulated values separated from missing design data")
    rotating = json.loads((ROOT / "data/rotating-equipment-performance.json").read_text(encoding="utf-8"))
    rotating_tags = {item["tag"] for item in rotating["records"]}
    if len(rotating_tags) != 23 or rotating.get("scope") != "conceptual-rotating-equipment-simulation":
        raise SystemExit(f"Unexpected rotating equipment register: {len(rotating_tags)} tags")
    for item in rotating["records"]:
        for field in ("ratedFlow", "ratedHead", "ratedPressureRatio", "ratedSpeed", "motorPower", "efficiency", "vendorCurveOrMap"):
            if item.get(field) != "Not provided":
                raise SystemExit(f"Unverified rotating-equipment rating must remain unset: {item['tag']} {field}")
    for required in ("Pump & Compressor Performance", "mode==='rotating'", "data-speed-tag", "Not provided", "NPSHr"):
        if required not in pid_html:
            raise SystemExit(f"Missing rotating-equipment register marker: {required}")
    print(f"PASS rotating equipment register: {len(rotating_tags)} tags, no invented performance ratings")
    if count < 2:
        raise SystemExit("Expected both application scripts to be checked")

if __name__ == "__main__":
    main()
