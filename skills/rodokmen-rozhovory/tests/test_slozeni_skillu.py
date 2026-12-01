"""Složení skillu: ve `scripts/` jsou jen vyjmenované moduly a nic v nich neoslovuje autora ani interní práci."""
import re
from pathlib import Path

import lib

SKILL = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"

OCEKAVANE = {"lib.py", "banka.py", "denik_kvality.py", "jmena_auto.py", "mluvci.py", "oprava_jmen.py", "otisky.py",
             "plaud_mcp.py", "plaud_mluvci.py", "stranka_hlasu.py", "vynechani.py", "whisper_jmena.py", "regrese_mluvci.py",
             "telefon.py", "prepis_slova.py", "rozdel_mluvci.py"}

# Vzor se skládá z kousků, aby text tohoto souboru sám nevyhověl kontrole slov ani sobě.
VZOR = re.compile(r"\bMar" + r"(ek|k)(?!down)" + "|" + r"\bpor" + r"ad(a|y|u|ě|ou)\b" + "|" + "/Us" + "ers/")
PRIPONY = {".py", ".md", ".txt", ".sh"}


def test_ve_scripts_jsou_jen_vyjmenovane_moduly():
    assert {p.name for p in SCRIPTS.glob("*.py")} == OCEKAVANE


def test_lib_ma_jedinou_verejnou_funkci():
    assert [n for n in dir(lib) if not n.startswith("_") and callable(getattr(lib, n))
            and getattr(lib, n).__module__ == "lib"] == ["atomic_write_text"]


def test_zadny_soubor_neoslovuje_autora_ani_praci():
    tento = Path(__file__).resolve()
    nalezy = []
    for soubor in sorted(SKILL.rglob("*")):
        if not soubor.is_file() or soubor.suffix not in PRIPONY or soubor.resolve() == tento:
            continue
        for cislo, radek in enumerate(soubor.read_text(encoding="utf-8").splitlines(), start=1):
            if VZOR.search(radek):
                nalezy.append(f"{soubor.relative_to(SKILL)}:{cislo}: {radek.strip()}")
    assert nalezy == []
