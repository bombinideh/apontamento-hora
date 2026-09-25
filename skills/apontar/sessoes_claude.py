"""Lista o que a pessoa digitou nas sessões do Claude Code num dia, por pasta de projeto.

Uso: python sessoes_claude.py 2026-09-24 [--ate-hora 20]
Horários em Brasília (UTC-3). Ignora a própria pasta de apontamento.
"""
import glob, json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BR = timezone(timedelta(hours=-3))
RUIDO = ("<command", "<local-command", "<task-notification", "<system-reminder",
         "Another Claude session", "<bash-stdout", "[Request interrupted")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    dia = sys.argv[1]
    ate = int(sys.argv[sys.argv.index("--ate-hora") + 1]) if "--ate-hora" in sys.argv else 23
    rows = []
    for f in glob.glob(str(Path.home() / ".claude" / "projects" / "*" / "*.jsonl")):
        pasta = Path(f).parent.name
        if "apontamento" in pasta.lower():
            continue
        for line in open(f, encoding="utf-8", errors="ignore"):
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get("type") != "user" or not o.get("timestamp") or o.get("isMeta"):
                continue
            c = o.get("message", {}).get("content")
            if isinstance(c, list):
                if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
                    continue
                c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
            if not isinstance(c, str) or c.startswith(RUIDO):
                continue
            d = datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00")).astimezone(BR)
            if d.date().isoformat() == dia and d.hour <= ate:
                rows.append((d, pasta, " ".join(c.split())[:110]))
    if not rows:
        print("Nenhuma sessão do Claude Code nesse dia.")
    for d, pasta, c in sorted(set(rows)):
        print(d.strftime("%H:%M"), pasta[-45:], "|", c)


if __name__ == "__main__":
    main()
