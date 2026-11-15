#!/usr/bin/env python3
"""Generate the USIPDIP context pack from a git ref (stdlib only; writes two notes, touches nothing else).

    python generate_context.py [--ref master] [--server SHA] [--root PATH] [--out outputs/context-packs]

Writes, inside the vault:
  <out>/implementation-inventory.md   what the CODE contains at <ref>: API routes, tables, migrations head, Celery
                                      tasks and schedule, source registry, lenses, frontend routes; each item compared
                                      with the server commit when --server is given (code level only).
  <out>/documents-manifest.md         every knowledge document: path, type, status, updated, title; plus the groups of
                                      bulk files (handoff briefs, inbox reports, PR descriptions, logs).

It reads the tree of <ref> with `git ls-tree` / `git cat-file`, so it describes `master` even when another branch is
checked out. It proves "the code exists at this commit" and "the code equals / differs from the server commit". It does
NOT prove tests pass, jobs ran or data is complete: those levels are written as not checked.
A file is rewritten only when its body changed (the "generado" line is ignored), so a rerun makes no noise.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


def git(root: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=root, capture_output=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()[:200]}")
    return r.stdout


def find_root(arg: str | None) -> Path:
    if arg:
        return Path(arg).resolve()
    for p in [Path.cwd(), *Path.cwd().parents]:
        if (p / "CLAUDE.md").exists() and (p / "docs" / "notes").is_dir():
            return p
    raise SystemExit("vault root not found: run from the project or pass --root")


class Tree:
    """Read-only view of one git ref."""

    def __init__(self, root: Path, ref: str):
        self.root, self.ref = root, ref
        self.sha = git(root, "rev-parse", "--short", ref).strip()
        self.files = [f for f in git(root, "ls-tree", "-r", "--name-only", ref).split("\n") if f]
        self._cache: dict[str, str] = {}

    def under(self, prefix: str, suffix: str = "") -> list[str]:
        return [f for f in self.files if f.startswith(prefix) and f.endswith(suffix)]

    def read_many(self, paths: list[str]) -> dict[str, str]:
        need = [p for p in paths if p not in self._cache]
        if need:
            inp = "".join(f"{self.ref}:{p}\n" for p in need)
            r = subprocess.run(["git", "cat-file", "--batch"], cwd=self.root, input=inp.encode("utf-8"),
                               capture_output=True)
            data, i = r.stdout, 0
            for p in need:
                nl = data.index(b"\n", i)
                head = data[i:nl].decode("utf-8", "replace").split()
                if len(head) >= 3 and head[1] == "blob":
                    size = int(head[2])
                    body = data[nl + 1: nl + 1 + size]
                    self._cache[p] = body.decode("utf-8", "replace").replace("\r\n", "\n")
                    i = nl + 1 + size + 1
                else:
                    self._cache[p] = ""
                    i = nl + 1
        return {p: self._cache[p] for p in paths}

    def read(self, path: str) -> str:
        return self.read_many([path])[path]


class FsTree:
    """Read-only view of the working tree (notes are edited on whichever branch is checked out)."""

    def __init__(self, root: Path, prefixes: tuple[str, ...], extra: list[str]):
        self.root, self.ref, self.sha = root, "árbol de trabajo", "sin commit"
        files: list[str] = []
        tracked = set(git(root, "ls-files", "--cached", "--others", "--exclude-standard").split("\n"))
        for f in tracked:
            if f and (f.startswith(prefixes) or f in extra or re.match(r"^outputs/[^/]+\.md$", f)) and (root / f).is_file():
                files.append(f)
        self.files = sorted(files)

    def under(self, prefix: str, suffix: str = "") -> list[str]:
        return [f for f in self.files if f.startswith(prefix) and f.endswith(suffix)]

    def read_many(self, paths: list[str]) -> dict[str, str]:
        return {p: (self.root / p).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n") for p in paths}

    def read(self, path: str) -> str:
        return self.read_many([path])[path]


def server_diff(root: Path, server: str | None, ref: str) -> dict[str, str] | None:
    if not server:
        return None
    out = git(root, "diff", "--name-status", server, ref, check=False)
    d: dict[str, str] = {}
    for line in out.split("\n"):
        parts = line.split("\t")
        if len(parts) >= 2:
            d[parts[-1]] = parts[0][0]
    return d


def level(diff: dict[str, str] | None, path: str) -> str:
    if diff is None:
        return "—"
    s = diff.get(path)
    if s is None:
        return "= servidor"
    return {"A": "NO está en el servidor", "M": "cambia tras el servidor", "D": "borrado", "R": "movido"}.get(s, s)


def frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    out: dict[str, str] = {}
    if m:
        for line in m.group(1).split("\n"):
            k = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
            if k:
                out[k.group(1)] = k.group(2).strip().strip("'\"")
    return out


def title_of(text: str, fm: dict[str, str], path: str) -> str:
    t = fm.get("title")
    if not t:
        m = re.search(r"^#\s+(.+)$", text, re.M)
        t = m.group(1).strip() if m else Path(path).stem
    return t.replace("|", "/")[:90]


def write_if_changed(path: Path, body: str) -> str:
    strip = lambda s: re.sub(r"^> generado:.*\n", "", s.replace("\r\n", "\n"), flags=re.M)
    if path.exists() and strip(path.read_text(encoding="utf-8")) == strip(body):
        return "sin cambios"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8", newline="\n")
    return "escrito"


# ------------------------------------------------------------------ inventory
def alembic_heads(t: Tree) -> tuple[int, list[str]]:
    files = t.under("backend/migrations/versions/", ".py")
    revs, downs = set(), set()
    for p, txt in t.read_many(files).items():
        m = re.search(r"^revision(?::\s*\w+)?\s*=\s*['\"]([^'\"]+)['\"]", txt, re.M)
        if m:
            revs.add(m.group(1))
        d = re.search(r"^down_revision(?::[^=\n]+)?\s*=\s*(.+)$", txt, re.M)
        if d:
            downs.update(re.findall(r"['\"]([^'\"]+)['\"]", d.group(1)))
    return len(revs), sorted(revs - downs)


def inventory(t: Tree, server: str | None, root: Path, branch: str, behind: str, rechecked: bool = True) -> str:
    diff = server_diff(root, server, t.ref)
    L: list[str] = []
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    n_mig, heads = alembic_heads(t)
    L += ["---", "title: Inventario de implementación (generado)", "aliases: [Implementation inventory]",
          "tags: [context-pack, generated, status/active]", "type: report", "status: active",
          f"created: 2026-11-15", f"updated: {dt.date.today().isoformat()}",
          f"source: [\"git ref {t.ref} @ {t.sha}\"]", "related: [\"[[outputs/context-packs/AUDITOR-START-HERE]]\", "
          "\"[[outputs/context-packs/documents-manifest]]\"]", "---", "",
          "# Inventario de implementación (generado, no editar a mano)", "",
          f"> generado: {now} por `usipdip-docs/generate_context.py`", "",
          f"- **Qué describe:** el código en `{t.ref}` @ `{t.sha}`. Rama del checkout: `{branch}` ({behind}).",
          f"- **Servidor:** {('commit `' + server + '`; la columna «servidor» compara el archivo con ese commit' + ('' if rechecked else '; **último conocido, no re-comprobado en esta ejecución**')) if server else 'no comprobado (se ejecutó sin --server)'}.",
          "- **Nivel que prueba:** *el código existe* en ese commit y, si hay servidor, *es idéntico o distinto* del desplegado. "
          "**No prueba** que las pruebas pasen, que las tareas se ejecuten ni que los datos estén completos: eso está **sin comprobar** aquí "
          "(véase `outputs/handoffs/latest.md` y `docs/notes/pending.md` para lo medido).",
          "- Si el código y una nota discrepan, manda el código; si discrepan este inventario y el commit actual, regenerar.", ""]

    # API routers
    main_txt = t.read("backend/api/main.py")
    included = set(re.findall(r"include_router\((\w+)\.router", main_txt))
    L += ["## API (FastAPI)", "", "| Router | Prefijo | Endpoints | ¿montado en main? | servidor |", "|---|---|---|---|---|"]
    detail: list[str] = []
    for p in t.under("backend/api/routers/", ".py"):
        name = Path(p).stem
        if name == "__init__":
            continue
        txt = t.read(p)
        pm = re.search(r"APIRouter\((.*?)\)", txt, re.S)
        prefix = ""
        if pm:
            q = re.search(r"prefix\s*=\s*['\"]([^'\"]*)['\"]", pm.group(1))
            prefix = q.group(1) if q else ""
        eps = re.findall(r"^@router\.(get|post|put|patch|delete)\(\s*['\"]([^'\"]*)['\"]", txt, re.M)
        L.append(f"| `{p}` | `{prefix or '/'}` | {len(eps)} | {'sí' if name in included else 'no'} | {level(diff, p)} |")
        if eps:
            detail.append(f"- `{prefix}`: " + ", ".join(f"{m.upper()} {u or '/'}" for m, u in eps))
    L += ["", "<details><summary>Endpoints por router</summary>", ""] + detail + ["", "</details>", ""]

    # Models / tables
    L += ["## Base de datos (modelos SQLAlchemy)", "", f"Migraciones: **{n_mig}**; cabeza(s) de Alembic en el ref: "
          + (", ".join(f"`{h}`" for h in heads) or "no determinada") + ". La versión aplicada en producción se lee en el servidor (no aquí).", "",
          "| Archivo | Tablas | servidor |", "|---|---|---|"]
    total_tables = 0
    for p in t.under("backend/models/", ".py"):
        if p.endswith("__init__.py"):
            continue
        tabs = re.findall(r"__tablename__\s*=\s*['\"]([^'\"]+)['\"]", t.read(p))
        total_tables += len(tabs)
        if tabs:
            L.append(f"| `{p}` | {', '.join(f'`{x}`' for x in tabs)} | {level(diff, p)} |")
    L += ["", f"Total de tablas declaradas: **{total_tables}**.", ""]

    # Celery
    celery = t.read("backend/workers/celery_app.py")
    sched: dict[str, str] = {}
    hits = list(re.finditer(r"['\"]task['\"]\s*:\s*['\"]([^'\"]+)['\"]", celery))
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(celery)
        seg = celery[m.end():end]
        s = re.search(r"['\"]schedule['\"]\s*:\s*(.+?),?\s*\n", seg)
        sched[m.group(1)] = (s.group(1).strip().rstrip(",") if s else "?")[:70]
    L += ["## Tareas Celery", "", "| Tarea | Archivo | Programada (beat) | servidor |", "|---|---|---|---|"]
    ntask = 0
    for p in t.under("backend/workers/", ".py"):
        if "/tasks_" not in p:
            continue
        txt = t.read(p)
        for n in re.findall(r"task\(\s*(?:[^)]*?)name\s*=\s*['\"]([^'\"]+)['\"]", txt, re.S):
            ntask += 1
            L.append(f"| `{n}` | `{Path(p).name}` | {('`' + sched[n] + '`') if n in sched else 'manual'} | {level(diff, p)} |")
    L += ["", f"Tareas: **{ntask}**; entradas de beat: **{len(sched)}**. La hora real de ejecución y si el beat está activo se comprueban en el servidor.", ""]

    # Sources
    reg = t.read("backend/config/source_registry.yaml")
    L += ["## Fuentes registradas (`source_registry.yaml`)", "", "| source_key | Nombre | Restricción | Exportar |", "|---|---|---|---|"]
    for blk in re.split(r"^- source_key:", reg, flags=re.M)[1:]:
        key = blk.split("\n", 1)[0].strip()
        g = lambda f: (re.search(rf"^\s*{f}:\s*(.+)$", blk, re.M) or [None, "?"])[1].strip().strip('"')
        L.append(f"| `{key}` | {g('display_name')} | {g('usage_restriction_code')} | {g('allow_export')} |")
    L += ["", "Que una fuente esté registrada **no** significa que tenga datos: la cobertura se mide en la base (ver `docs/notes/pending.md` y los diagnósticos).", ""]

    # Lenses
    lens = [Path(p).stem for p in t.under("backend/services/lenses/definitions/", ".yaml")]
    L += ["## Lentes de análisis", "", ", ".join(f"`{x}`" for x in lens) or "ninguna", ""]

    # Frontend
    L += ["## Frontend (rutas de `frontend/src/app`)", "", "| Ruta | servidor |", "|---|---|"]
    for p in t.under("frontend/src/app/", "page.tsx"):
        route = "/" + "/".join(s for s in p[len("frontend/src/app/"):].split("/")[:-1] if not (s.startswith("(") and s.endswith(")")))
        L.append(f"| `{route}` | {level(diff, p)} |")
    L.append("")

    # Counts
    top = Counter()
    for f in t.files:
        top["/".join(f.split("/")[:2]) if f.count("/") >= 2 else f.split("/")[0]] += 1
    svc = defaultdict(int)
    for f in t.under("backend/services/"):
        parts = f.split("/")
        svc[parts[2] if len(parts) > 3 else "(raíz)"] += 1
    L += ["## Tamaño y piezas", "",
          f"- Servicios (`backend/services/`, archivos por carpeta): " + ", ".join(f"{k} {v}" for k, v in sorted(svc.items(), key=lambda x: -x[1])[:40]) + ".",
          f"- Scripts de carga y mantenimiento: {len(t.under('backend/scripts/', '.py'))} archivos en `backend/scripts/`.",
          f"- Pruebas: {len(t.under('backend/tests/unit/'))} unitarias y {len(t.under('backend/tests/integration/'))} de integración (archivos); frontend: {len([f for f in t.files if f.startswith('frontend/') and '.test.' in f])} archivos `.test.`; e2e: {len(t.under('frontend/e2e/'))}.",
          f"- CI: " + (", ".join(f"`{Path(f).name}`" for f in t.under(".github/workflows/")) or "ninguno") + ".",
          f"- Ayudas de operación: {len(t.under('infra/scripts/'))} archivos en `infra/scripts/`.", ""]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ manifest
GROUPS = [
    ("outputs/handoffs/tasks/", "encargos a ventanas de tarea (briefs)"),
    ("outputs/handoffs/inbox/done/", "informes de tarea ya leídos"),
    ("raw/logs/", "registros de despliegues y cargas"),
]
KNOW = ("docs/notes/", "wiki/", "outputs/planning/", "outputs/reviews/", "outputs/context-packs/", "outputs/prompt-manuals/",
        "outputs/handoffs/", "raw/imports/")
ROOT_DOCS = ["CLAUDE.md", "PRODUCT.md", "DESIGN.md", "README.md", "docs/PIPELINE_DECISIONS.md", "docs/USIPDIP_Master_Guide_v1.1.docx",
             "index.md", "frontend/AGENTS.md"]


def manifest(t: Tree, root: Path, branch: str, behind: str) -> str:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    grouped = {pfx: [f for f in t.files if f.startswith(pfx)] for pfx, _ in GROUPS}
    md = [f for f in t.files if f.endswith(".md") and (f.startswith(KNOW) or re.match(r"^outputs/[^/]+\.md$", f))
          and not any(f.startswith(p) for p, _ in GROUPS)
          and "/claude-plans/" not in f and not f.endswith("usipdip-audit-bundle.md")
          and not re.search(r"^outputs/pr-.*\.md$", f)]
    texts = t.read_many(md)
    rows, st = [], Counter()
    for f in sorted(md):
        fm = frontmatter(texts[f])
        s = (fm.get("status") or "—").split()[0].strip("'\"")
        st[s] += 1
        rows.append((f, fm.get("type", "—").strip("[]"), s, fm.get("updated") or fm.get("created") or "—", title_of(texts[f], fm, f)))
    L = ["---", "title: Manifiesto de documentos (generado)", "aliases: [Documents manifest]",
         "tags: [context-pack, generated, status/active]", "type: report", "status: active", "created: 2026-11-15",
         f"updated: {dt.date.today().isoformat()}", f"source: [\"{t.ref}, rama {branch}\"]",
         "related: [\"[[outputs/context-packs/AUDITOR-START-HERE]]\", \"[[outputs/context-packs/implementation-inventory]]\", \"[[docs/notes/project-documents-map]]\"]",
         "---", "", "# Manifiesto de documentos (generado, no editar a mano)", "",
         f"> generado: {now} por `usipdip-docs/generate_context.py`", "",
         f"Todos los documentos de conocimiento del **{t.ref}** (checkout: `{branch}`; {behind}; los archivos sin commit también cuentan). Estados según su frontmatter, **sin verificar contra el código**: "
         "para eso, el [[outputs/context-packs/implementation-inventory|inventario]]. Mapa comentado y por tema: [[docs/notes/project-documents-map]]. "
         "Cómo auditar: [[outputs/context-packs/AUDITOR-START-HERE]].", "",
         "**Estados:** " + ", ".join(f"{k} {v}" for k, v in st.most_common()) + f" (total {len(rows)}).", "",
         "## Documentos raíz y guías", ""]
    for f in ROOT_DOCS:
        if f in t.files:
            L.append(f"- `{f}`")
    L.append("- Skills del proyecto (`.claude/skills/`): " + ", ".join(sorted({f.split('/')[2] for f in t.files if f.startswith('.claude/skills/')})) + ".")
    L.append("- Comandos: " + ", ".join(Path(f).stem for f in t.under(".claude/commands/", ".md")) + ".")
    L += ["", "## Grupos de archivos masivos (no se listan uno a uno)", "", "| Carpeta | Qué | Archivos |", "|---|---|---|"]
    for pfx, what in GROUPS:
        L.append(f"| `{pfx}` | {what} | {len(grouped[pfx])} |")
    L.append(f"| `outputs/pr-*.md` | descripciones de PR | {len([f for f in t.files if re.match(r'^outputs/pr-.*\\.md$', f)])} |")
    L.append(f"| `outputs/planning/claude-plans/` | planes de Claude copiados el 5 Oct | {len(t.under('outputs/planning/claude-plans/'))} |")
    L += ["", "## Documentos de conocimiento", "", "| Ruta | Tipo | Estado | Actualizado | Título |", "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
    L += ["", "No incluido a propósito: `raw/private/` (PDFs con licencia, local y fuera de Git), `.env`, claves, volcados y los datos del servidor.", ""]
    return "\n".join(L) + "\n"


def bundle(root: Path, out: Path) -> str:
    """One file for an outside AI that cannot read the repository: guide + inventory + manifest + map."""
    parts = [("Guía del auditor", "AUDITOR-START-HERE.md", out),
             ("Inventario de implementación", "implementation-inventory.md", out),
             ("Manifiesto de documentos", "documents-manifest.md", out),
             ("Mapa de documentos", "project-documents-map.md", root / "docs" / "notes")]
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = [f"# Paquete USIPDIP para auditoría externa (generado {now})", "",
         "Contiene cuatro notas. **No contiene el texto de los documentos que el manifiesto lista**: para auditarlos hace falta "
         "el repositorio (sin `raw/private/`, `.env` ni copias de claves) o que se adjunten los que se quieran revisar.", ""]
    for title, name, folder in parts:
        txt = (folder / name).read_text(encoding="utf-8").replace("\r\n", "\n")
        txt = re.sub(r"^---\n.*?\n---\n", "", txt, count=1, flags=re.S)
        L += [f"\n\n======== {title} ({name}) ========\n", txt]
    return "\n".join(L) + "\n"


def last_known_server(inv: Path) -> str | None:
    """Server commit recorded by the previous run (never contacts the server; the caller says it is not re-checked)."""
    if not inv.exists():
        return None
    m = re.search(r"Servidor:\*\* commit `([0-9a-f]{7,40})`", inv.read_text(encoding="utf-8"))
    return m.group(1) if m else None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref")
    ap.add_argument("--server",
                    help="commit running on the server: pass it from the SessionStart hook block (it does the read-only ssh). "
                         "This script never contacts the server. Omitted: the previous run's value, marked as not re-checked")
    ap.add_argument("--docs", choices=["worktree", "ref"], default="worktree",
                    help="where the documents manifest reads from (default: the working tree, where notes are edited)")
    ap.add_argument("--no-bundle", action="store_true",
                    help="skip usipdip-audit-bundle.md (one file for an outside AI; written on every run by default)")
    ap.add_argument("--root")
    ap.add_argument("--out", default="outputs/context-packs")
    a = ap.parse_args()
    root = find_root(a.root)
    ref = a.ref
    if not ref:
        for c in ("master", "main", "origin/main"):
            if subprocess.run(["git", "rev-parse", "--verify", "-q", c], cwd=root, capture_output=True).returncode == 0:
                ref = c
                break
    if not ref:
        raise SystemExit("no master/main ref found: pass --ref")
    branch = git(root, "branch", "--show-current").strip() or "(detached)"
    behind = git(root, "rev-list", "--count", f"HEAD..{ref}", check=False).strip()
    behind_txt = f"{behind} commits de `{ref}` que esta rama no tiene" if behind not in ("", "0") else f"al día con `{ref}`"
    out = root / a.out
    server, rechecked = a.server, True
    if not server:
        server, rechecked = last_known_server(out / "implementation-inventory.md"), False
    t = Tree(root, ref)
    docs = FsTree(root, KNOW + ("docs/", ".claude/"), ROOT_DOCS) if a.docs != "ref" else t
    r1 = write_if_changed(out / "implementation-inventory.md", inventory(t, server, root, branch, behind_txt, rechecked))
    r2 = write_if_changed(out / "documents-manifest.md", manifest(docs, root, branch, behind_txt))
    r3 = "omitido" if a.no_bundle else write_if_changed(out / "usipdip-audit-bundle.md", bundle(root, out))
    print(f"ref {ref} @ {t.sha}; servidor {server or 'no comprobado'}{'' if rechecked or not server else ' (último conocido)'}; inventario {r1}; manifiesto {r2}; paquete único {r3}")


if __name__ == "__main__":
    main()
