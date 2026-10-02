"""Cliente mínimo da API do eProject (apontamento de horas).

Configuração pessoal em ~/.claude/apontamento/.env (nunca vai para o git):
    EPROJECT_EMAIL=fulano@tagat.com.br
    EPROJECT_SENHA=...
ou, para quem guarda a senha numa nota do Obsidian (tabela com linhas `E-mail` e `Senha`
dentro de uma seção "## eProject"):
    EPROJECT_CRED_NOTE=C:/Users/fulano/Desktop/Obsidian Vault/TAGAT/Credenciais.md

Uso (passe o caminho SEM barra inicial: o Git Bash transforma "/x" em caminho do Windows):
    python eproject.py login                      testa as credenciais
    python eproject.py historico                  resumo dos seus apontamentos (para montar o perfil)
    python eproject.py projetos [filtro]          lista projetos (id, código, cliente)
    python eproject.py dia 2026-09-24             apontamentos já lançados no dia
    python eproject.py pendentes [dias]           dias úteis incompletos (padrão: últimos 30 dias)
    python eproject.py POST apontamentos lote.json    lança um objeto ou uma lista
    python eproject.py PUT apontamentos/123 item.json edita (body completo)
    python eproject.py DELETE apontamentos/123        apaga
    python eproject.py GET "apontamentos?page=1&limit=10000"
"""
import collections, json, os, re, sys, urllib.request, urllib.error
from pathlib import Path

BASE = "https://eproject-api.tagat.com.br/api/v1"
CONF_DIR = Path.home() / ".claude" / "apontamento"
TOKEN_CACHE = CONF_DIR / ".token"


def _env():
    vals = {}
    f = CONF_DIR / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip('"')
    vals.update({k: v for k, v in os.environ.items() if k.startswith("EPROJECT_")})
    return vals


def _creds():
    env = _env()
    if env.get("EPROJECT_EMAIL") and env.get("EPROJECT_SENHA"):
        return env["EPROJECT_EMAIL"], env["EPROJECT_SENHA"]
    if env.get("EPROJECT_CRED_NOTE"):
        txt = Path(env["EPROJECT_CRED_NOTE"]).read_text(encoding="utf-8")
        sec = txt.split("## eProject", 1)[1].split("\n## ", 1)[0]
        email = re.search(r"\|\s*E-mail\s*\|\s*`([^`]+)`", sec).group(1)
        senha = re.search(r"\|\s*Senha\s*\|\s*`([^`]+)`", sec).group(1)
        return email, senha
    sys.exit(f"Sem credenciais. Crie {CONF_DIR / '.env'} com EPROJECT_EMAIL e EPROJECT_SENHA "
             "(ou EPROJECT_CRED_NOTE apontando para a nota do Obsidian).")


def _req(method, path, body=None, token=None):
    path = "/" + path.lstrip("/")
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    # sem User-Agent de navegador o Cloudflare devolve 403 "error code: 1010"
    r.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36")
    r.add_header("Accept", "application/json")
    r.add_header("Origin", "https://eproject.tagat.com.br")
    if token:
        r.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw


def login():
    email, senha = _creds()
    st, resp = _req("POST", "auth/login", {"email": email, "senha": senha})
    if st >= 300:
        sys.exit(f"Login falhou ({st}): {resp}")
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    TOKEN_CACHE.write_text(resp["data"]["accessToken"])
    return resp["data"]


def call(method, path, body=None):
    tok = TOKEN_CACHE.read_text() if TOKEN_CACHE.exists() else login()["accessToken"]
    st, resp = _req(method, path, body, tok)
    if st == 401:
        st, resp = _req(method, path, body, login()["accessToken"])
    return st, resp


def meus_apontamentos():
    st, resp = call("GET", "apontamentos?page=1&limit=10000")
    if st >= 300:
        sys.exit(f"GET apontamentos falhou ({st}): {resp}")
    return resp["data"]


def _cmd_historico():
    d = meus_apontamentos()
    if not d:
        print("Nenhum apontamento ainda.")
        return
    print(f"{len(d)} apontamentos, de {min(x['dt_inicaponhora'] for x in d)[:10]} a {max(x['dt_inicaponhora'] for x in d)[:10]}\n")
    c = collections.Counter((x["projeto"]["id_cliente"], x["id_projeto"], x["projeto"]["nm_projeto"], x["projeto"].get("gn_codiexteproj")) for x in d)
    print("Projetos (id_cliente, id_projeto, nome, código): qtd")
    for k, n in c.most_common():
        print(" ", k, n)
    c = collections.Counter((x["tarefa"]["id_tarefa"], x["tarefa"]["nm_tarefa"]) for x in d)
    print("\nAtividades (id_tarefa, nome): qtd")
    for k, n in c.most_common():
        print(" ", k, n)
    print("\nLocal:", dict(collections.Counter(x["fl_locaaponhora"] for x in d)))
    from datetime import date
    por_dia = collections.defaultdict(collections.Counter)
    for dia, loc in {(x["dt_inicaponhora"][:10], x["fl_locaaponhora"]) for x in d}:
        por_dia[date.fromisoformat(dia).weekday()][loc] += 1
    print("Local por dia da semana (qtd de dias):")
    for wd in range(7):
        if por_dia[wd]:
            print(f"  {['seg','ter','qua','qui','sex','sáb','dom'][wd]}: {dict(por_dia[wd])}")
    print("Banco de horas:", dict(collections.Counter(x["fl_bancaponhora"] for x in d)))
    print("Início mais comum:", collections.Counter(x["dt_inicaponhora"][11:16] for x in d).most_common(3))
    print("Fim mais comum:", collections.Counter(x["dt_finaaponhora"][11:16] for x in d).most_common(3))
    print("\nÚltimos 10:")
    for x in sorted(d, key=lambda x: x["dt_inicaponhora"])[-10:]:
        print(" ", x["dt_inicaponhora"][:16], x["dt_finaaponhora"][11:16], x["projeto"]["nm_projeto"], "|", x["tarefa"]["nm_tarefa"], "|", x["gn_codirefe"] or "-", "|", x["gn_descaponhora"])


def _cmd_projetos(filtro=""):
    st, resp = call("GET", "projetos?page=1&limit=10000")
    for p in sorted(resp["data"], key=lambda p: (p["cliente"]["nm_cliente"], p["nm_projeto"])):
        linha = f"id_cliente={p['id_cliente']:<4} id_projeto={p['id_projeto']:<5} [{p['gn_codiexteproj']}] {p['nm_projeto']}  ({p['cliente']['nm_cliente']})"
        if filtro.lower() in linha.lower():
            print(linha)


def _cmd_dia(data):
    d = [x for x in meus_apontamentos() if x["dt_inicaponhora"].startswith(data)]
    if not d:
        print(f"Nada lançado em {data}.")
    for x in sorted(d, key=lambda x: x["dt_inicaponhora"]):
        print(x["id_aponhora"], x["dt_inicaponhora"][11:16], x["dt_finaaponhora"][11:16], x["projeto"]["nm_projeto"],
              x["tarefa"]["nm_tarefa"], x["fl_locaaponhora"], x["gn_codirefe"] or "-", "|", x["gn_descaponhora"], "|", x["fl_stataponhora"])


def _cmd_pendentes(janela=30):
    from datetime import date, datetime, timedelta
    meta = float(login()["user"].get("qn_horadiausua") or 8)
    horas, blocos = collections.defaultdict(float), collections.defaultdict(list)
    for x in meus_apontamentos():
        i = datetime.fromisoformat(x["dt_inicaponhora"][:19])
        f = datetime.fromisoformat(x["dt_finaaponhora"][:19])
        horas[i.date()] += (f - i).total_seconds() / 3600
        blocos[i.date()].append(f"{i:%H:%M}-{f:%H:%M}")
    hoje = date.today()
    pend = []
    for n in range(janela, -1, -1):
        d = hoje - timedelta(days=n)
        if d.weekday() >= 5:
            continue
        h = horas.get(d, 0)
        if h < meta - 0.01:
            pend.append(d)
            tag = "HOJE (em andamento)" if d == hoje else ("vazio" if h == 0 else "incompleto")
            print(f"{d} {['seg','ter','qua','qui','sex'][d.weekday()]}  {h:4.1f}h de {meta:g}h  {tag}  {' '.join(sorted(blocos.get(d, [])))}")
    if not pend:
        print(f"Tudo em dia nos últimos {janela} dias.")
    print("\n(feriados e ausências aparecem como pendentes se não tiverem apontamento de Feriado/Pausa)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "login":
        u = login()["user"]
        print(f"OK: {u['nm_usuario']} (id_usuario={u['id_usuario']}, {u['nm_departamento']}, {u['qn_horadiausua']}h/dia)")
    elif a[0] == "historico":
        _cmd_historico()
    elif a[0] == "projetos":
        _cmd_projetos(a[1] if len(a) > 1 else "")
    elif a[0] == "pendentes":
        _cmd_pendentes(int(a[1]) if len(a) > 1 else 30)
    elif a[0] == "dia":
        _cmd_dia(a[1])
    else:
        method, path = a[0].upper(), a[1]
        body = json.loads(Path(a[2]).read_text(encoding="utf-8")) if len(a) > 2 else None
        for item in (body if isinstance(body, list) else [body]):
            st, resp = call(method, path, item)
            label = f"{item['dt_inicaponhora'][:16]}-{item['dt_finaaponhora'][11:16]} " if item else ""
            print(st, label + json.dumps(resp, ensure_ascii=False)[:300 if item else None])
