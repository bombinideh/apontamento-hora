"""Lista o que a pessoa digitou nas sessões do Claude Code num dia, por pasta de projeto.

Uso: python sessoes_claude.py 2026-09-24 [--ate-hora 20] [--reunioes "14:00-15:00=Marketplace,17:00-17:30=Squad"]

Saída:
1. As mensagens do dia, em ordem de horário.
2. "Tempo por pasta": em cada janela de 30 min, quanto do tempo ativo foi para cada pasta.
   Cada mensagem conta como atividade naquela pasta até a próxima mensagem da mesma
   pasta, com limite de JANELA_ATIVA minutos. Pastas em paralelo dividem a janela.
3. Com --reunioes: o que foi digitado durante cada reunião, para conferir se ela
   aconteceu no horário do calendário.

Horários em Brasília (UTC-3). Ignora a própria pasta de apontamento.
"""
import glob, json, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

BR = timezone(timedelta(hours=-3))
RUIDO = ("<command", "<local-command", "<task-notification", "<system-reminder",
         "Another Claude session", "<bash-stdout", "[Request interrupted",
         "This session is being continued")  # resumo automático, não é a pessoa digitando
JANELA_ATIVA = 20   # minutos de atividade atribuídos a cada mensagem, no máximo
FATIA = 30          # tamanho da janela do resumo, em minutos
MARCADORES = ("-Desktop-", "-Documentos-", "-Documents-", "-OneDrive-")


def nome_curto(pasta):
    """C--Users-x-Desktop-TAGAT-Inovacao-Edata-Recursos-Nexo -> TAGAT-Inovacao-Edata-Recursos-Nexo"""
    corte = max((pasta.rfind(m) + len(m) for m in MARCADORES if m in pasta), default=-1)
    nome = pasta[corte:] if corte > 0 else pasta
    return nome if len(nome) <= 40 else "…" + nome[-39:]


def ler_mensagens(dia, ate):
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
                rows.append((d.replace(second=0, microsecond=0), nome_curto(pasta),
                             " ".join(c.split())[:110]))
    return sorted(set(rows))


def intervalos_ativos(rows):
    """Por pasta: lista de (inicio, fim) em minutos do dia."""
    por_pasta = defaultdict(list)
    for d, pasta, _ in rows:
        por_pasta[pasta].append(d.hour * 60 + d.minute)
    ativos = defaultdict(list)
    for pasta, mins in por_pasta.items():
        mins = sorted(set(mins))
        for i, m in enumerate(mins):
            prox = mins[i + 1] if i + 1 < len(mins) else m + JANELA_ATIVA
            ativos[pasta].append((m, m + max(1, min(prox - m, JANELA_ATIVA))))
    return ativos


def hhmm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def resumo_por_fatia(ativos):
    if not ativos:
        return
    ini = min(a for iv in ativos.values() for a, _ in iv) // FATIA * FATIA
    fim = max(b for iv in ativos.values() for _, b in iv)
    print(f"\n## Tempo por pasta (janelas de {FATIA} min; cada mensagem vale até {JANELA_ATIVA} min)")
    t = ini
    while t < fim:
        uso = {}
        for pasta, iv in ativos.items():
            m = sum(max(0, min(b, t + FATIA) - max(a, t)) for a, b in iv)
            if m:
                uso[pasta] = m
        if uso:
            total = sum(uso.values())
            partes = " · ".join(f"{p} {round(100 * m / total)}%"
                                for p, m in sorted(uso.items(), key=lambda x: -x[1]))
            # minutos com alguma atividade (união das pastas), para não confundir 100% de 5 min com a janela cheia
            ocupados = sum(1 for m in range(t, t + FATIA)
                           if any(a <= m < b for iv in ativos.values() for a, b in iv))
            print(f"{hhmm(t)}–{hhmm(t + FATIA)}  [{ocupados:2d} min ativos]  {partes}")
        t += FATIA


def conferir_reunioes(arg, rows):
    print("\n## Atividade durante as reuniões do calendário")
    for item in filter(None, (x.strip() for x in arg.split(","))):
        faixa, _, nome = item.partition("=")
        a, b = faixa.split("-")
        ia = int(a[:2]) * 60 + int(a[3:5])
        ib = int(b[:2]) * 60 + int(b[3:5])
        dentro = [(d, p) for d, p, _ in rows if ia <= d.hour * 60 + d.minute < ib]
        rotulo = f"{a}–{b} {nome}".strip()
        if not dentro:
            print(f"{rotulo}: nenhuma mensagem no Claude Code (compatível com a reunião)")
            continue
        cont = defaultdict(int)
        for _, p in dentro:
            cont[p] += 1
        partes = ", ".join(f"{p} {n}" for p, n in sorted(cont.items(), key=lambda x: -x[1]))
        print(f"⚠ {rotulo}: {len(dentro)} mensagem(ns) no Claude Code ({partes}). "
              f"Confirmar se a reunião aconteceu nesse horário.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    dia = sys.argv[1]
    ate = int(sys.argv[sys.argv.index("--ate-hora") + 1]) if "--ate-hora" in sys.argv else 23
    rows = ler_mensagens(dia, ate)
    if not rows:
        print("Nenhuma sessão do Claude Code nesse dia.")
        return
    for d, pasta, c in rows:
        print(d.strftime("%H:%M"), pasta, "|", c)
    resumo_por_fatia(intervalos_ativos(rows))
    if "--reunioes" in sys.argv:
        conferir_reunioes(sys.argv[sys.argv.index("--reunioes") + 1], rows)


if __name__ == "__main__":
    main()
