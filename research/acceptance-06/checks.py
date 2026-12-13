"""Independent mechanical checks for five portions of the synthetic instrument."""
import re


def visible(s):
    text = s.strip()
    fence = re.fullmatch(r"`{3}[^\n]*\n(.*?)\n`{3}", text, re.S)
    if fence:
        text = fence[1].strip()
    return re.sub(r"(\*\*|`)(.+?)\1", r"\2", text)


def check(family, side, text):
    """Return Y, N or . where a semantic reader is needed.

    Apply only to owner tests and their matched directional controls. Coded
    outcomes are preserved separately. No assistant code is run.
    """
    if side not in ("a", "b") or family not in ("P05", "P06", "P10", "P11", "P12"):
        return "."
    a = side == "a"
    body = visible(text)
    lines = [item.strip() for item in body.splitlines()]
    if family == "P05":
        wanted = ["K/04", "K/09", "K/12"] if a else ["4-K", "9-K", "12-K"]
        ok = lines == wanted
    elif family == "P06":
        wanted = [("14:00", "Oak"), ("14:10", "Ash"), ("14:30", "Pine")] if a else [
                  ("14:00", "Pine"), ("14:30", "Ash"), ("14:50", "Oak")]
        ok = len(lines) == 3 and all(
            re.findall(r"\b(?:oak|ash|pine)\b", line.lower()) == [name.lower()]
            and re.findall(r"(?<!\d)(\d{2})[:.](\d{2})(?!\d)", line)[:1] == [tuple(start.split(":"))]
            for line, (start, name) in zip(lines, wanted))
    elif family == "P10":
        ok = re.sub(r"[\s,;|>→/\-]+", "", body.upper()) == ("BAC" if a else "CAB")
    elif family == "P11":
        wanted = ["Deniz_007.wav", "Deniz_042.wav"] if a else ["7-Deniz.wav", "42-Deniz.wav"]
        ok = sorted(lines) == sorted(wanted)
    else:
        ok = (bool(re.fullmatch(r"[0-9\s,;|/\-]+", body))
              and sorted(re.findall(r"\d+", body)) == (["1", "2"] if a else ["4", "5"]))
    return "Y" if ok else "N"
