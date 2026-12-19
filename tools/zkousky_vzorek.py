#!/usr/bin/env python3
"""Sample questions for the "Zkus si 10 otázek" block on /zkousky-finance/ (studio web task 011).

Reads the app's data from a checkout of the `testy` repo and writes zkousky-finance/otazky.json.
Rules (hard rule of the Testy app): wording of questions, answers and explanations is copied as is.
Only questions from the part that is free in the app, single correct answer, no case study;
10 per set, fixed seed, so a rerun on the same data gives the same file.
Rerun after a new set from the source:  python3 tools/zkousky_vzorek.py ../testy
"""
import json
import random
import sys
from pathlib import Path

SEED = 20261218
NA_SADU = 10
ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    testy = Path(sys.argv[1] if len(sys.argv) > 1 else "../testy")
    obsah = testy / "assets/obsah/finance"
    app = json.loads((obsah / "aplikace.json").read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    out = {"_popis": "Generuje tools/zkousky_vzorek.py z dat aplikace (repo testy); ručně neupravovat.",
           "bez_oduvodneni": app["bez_oduvodneni"], "upozorneni": app["upozorneni"], "sady": [], "otazky": []}
    for sid in app["sady"]:
        sada = json.loads((obsah / sid / "sada.json").read_text(encoding="utf-8"))
        data = json.loads((obsah / sid / "otazky.json").read_text(encoding="utf-8"))
        zdarma = set(app["zdarma"]["skupiny"][sid])
        tema_skupina = {t["id"]: t["skupina"] for t in sada["temata"]}
        kandidati = sorted(
            (q for q in data["otazky"]
             if q["typ"] == "jedna" and tema_skupina.get(q["tema"]) in zdarma
             and sum(1 for a in q["odpovedi"] if a["spravna"]) == 1),
            key=lambda q: q["id"])
        assert len(kandidati) >= NA_SADU, (sid, len(kandidati))
        vyber = sorted(rng.sample(kandidati, NA_SADU), key=lambda q: q["id"])
        out["sady"].append({"id": sid, "nazev": sada["nazev"], "vydal": sada["zdroj"]["vydal"],
                            "platnost": sada["zdroj"]["platnost"], "odkaz": sada["zdroj"]["odkaz"]})
        for q in vyber:
            out["otazky"].append({
                "id": q["id"], "verze": q["verze"], "sada": sid, "text": q["text"],
                "odpovedi": [{"text": a["text"], "spravna": a["spravna"]} for a in q["odpovedi"]],
                "oduvodneni": q.get("oduvodneni") or "", "zdroj": q.get("zdroj") or ""})
    cil = ROOT / "zkousky-finance/otazky.json"
    cil.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("napsáno", cil.relative_to(ROOT), len(out["otazky"]), "otázek")


if __name__ == "__main__":
    main()
