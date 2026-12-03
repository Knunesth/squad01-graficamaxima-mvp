"""Gera os PDFs de apresentação a partir dos arquivos Markdown (que são a fonte).

Uso, na raiz do projeto:  python Documentacao-Geral/pdfs/gerar_pdfs.py
Precisa do Google Chrome ou do Microsoft Edge instalado.
"""
import html, pathlib, re, shutil, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SAIDA = pathlib.Path(__file__).resolve().parent
D = "Documentacao-Geral/docs"
S = "Documentacao-Geral/skills"

PDFS = {
    "01_Projeto_e_Transparencia": ("O projeto", [f"{D}/projeto/DOCUMENTACAO_DO_PROJETO.md", f"{D}/TRANSPARENCIA.md"]),
    "02_Codigo": ("Documentação do código", [f"{D}/projeto/DOCUMENTACAO_DO_CODIGO.md"]),
    "03_Guias": ("Guias de uso, instalação e publicação", [f"{D}/guias/GUIA_DE_USO.md", f"{D}/guias/EXECUCAO_LOCAL.md", "variaveis-de-ambiente/README.md", f"{D}/guias/MUDAR_PARA_CONTA_DA_GRAFICA.md", f"{D}/guias/PUBLICAR.md", f"{D}/guias/DEPLOY.md", f"{D}/guias/WHATSAPP.md"]),
    "04_Testes_e_Relatorios": ("Testes e relatórios", [f"{D}/projeto/TESTES.md", f"{D}/relatorios/RELATORIO_SISTEMA.md", f"{D}/relatorios/RELATORIO_TESTES.md", f"{D}/relatorios/RELATORIO_DESIGN_ACESSIBILIDADE.md", f"{D}/relatorios/DEPLOY_LOG.md", f"{D}/relatorios/BLOCKERS.md", f"{D}/projeto/PRIVACIDADE_RASCUNHO.md"]),
    "05_Prompts_e_Treinamento": ("Prompts e treinamento", [f"{S}/prompts/README.md", *sorted(p.relative_to(RAIZ).as_posix() for p in (RAIZ / S / "prompts").glob("PRM-*.md")), f"{S}/prompts/FALHAS.md", f"{S}/prompts/PROMPT_WINDSURF.md", f"{S}/treinamento/ROTEIRO_DE_ESTUDO.md"]),
}

CSS = """
@page { size: A4; margin: 17mm 15mm; @bottom-center { content: "Gráfica Máxima · " counter(page); font: 9pt sans-serif; color: #6b6f8c; } }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1b1a4b; margin: 0; }
.capa { height: 240mm; display: flex; flex-direction: column; justify-content: center; }
.capa small { letter-spacing: 3px; color: #b5174f; font-weight: 700; }
.capa h1 { font-size: 32pt; border: none; margin: 8px 0; }
.doc { page-break-before: always; }
h1 { font-size: 20pt; color: #4a43a8; border-bottom: 3px solid #4a43a8; padding-bottom: 5px; }
h2 { font-size: 14pt; border-left: 5px solid #b5174f; padding-left: 8px; margin: 20px 0 6px; page-break-after: avoid; }
h3, h4 { font-size: 11.5pt; color: #0b7c99; margin: 14px 0 4px; page-break-after: avoid; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #eeecf8; padding: 1px 3px; border-radius: 3px; overflow-wrap: anywhere; }
pre { background: #eeecf8; border-radius: 6px; padding: 8px 10px; font: 8.5pt Consolas, monospace; white-space: pre-wrap; overflow-wrap: anywhere; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 9pt; }
th, td { border: 1px solid #dad8ee; padding: 4px 6px; text-align: left; vertical-align: top; overflow-wrap: anywhere; }
th { background: #4a43a8; color: #fff; } tr { page-break-inside: avoid; }
blockquote { margin: 8px 0; background: #fff6d6; border-left: 5px solid #f2c230; padding: 6px 10px; }
ul, ol { padding-left: 22px; } a { color: #0b7c99; }
"""


def linha(t):
    codigos = []
    def guarda(m):
        codigos.append(m.group(1)); return f"\x00{len(codigos) - 1}\x00"
    t = re.sub(r"`([^`]+)`", guarda, t)
    t = html.escape(t, quote=False)
    t = re.sub(r"!?\[([^\]]*)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>' if m.group(2).startswith("http") else m.group(1), t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: "<code>" + html.escape(codigos[int(m.group(1))], quote=False) + "</code>", t)


def markdown(md):
    ls, i, out = md.lstrip("\ufeff").splitlines(), 0, []
    item = re.compile(r"^\s*([-*]|\d+\.) (.*)")
    while i < len(ls):
        l = ls[i]
        if l.strip().startswith("```"):
            buf, i = [], i + 1
            recuo = len(l) - len(l.lstrip())
            while i < len(ls) and not ls[i].strip().startswith("```"):
                buf.append(ls[i][recuo:]); i += 1
            out.append("<pre>" + html.escape("\n".join(buf), quote=False) + "</pre>"); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(ls) and ls[i].startswith("|"):
                rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", ls[i].strip().strip("|"))]); i += 1
            t = "<table><tr>" + "".join(f"<th>{linha(c)}</th>" for c in rows[0]) + "</tr>"
            t += "".join("<tr>" + "".join(f"<td>{linha(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(t + "</table>"); continue
        m = re.match(r"^(#{1,5}) (.*)", l)
        if m:
            n = min(len(m.group(1)), 4); out.append(f"<h{n}>{linha(m.group(2))}</h{n}>"); i += 1; continue
        if l.startswith(">"):
            buf = []
            while i < len(ls) and ls[i].startswith(">"):
                buf.append(ls[i][1:].strip()); i += 1
            out.append("<blockquote>" + linha(" ".join(buf)) + "</blockquote>"); continue
        if item.match(l):
            tag = "ol" if re.match(r"^\s*\d", l) else "ul"
            inicio = re.match(r"^\s*(\d+)", l)
            itens = []
            while i < len(ls) and item.match(ls[i]):
                itens.append(item.match(ls[i]).group(2).replace("[ ] ", "☐ ").replace("[x] ", "☑ ")); i += 1
            attr = f' start="{inicio.group(1)}"' if inicio else ""
            out.append(f"<{tag}{attr}>" + "".join(f"<li>{linha(x)}</li>" for x in itens) + f"</{tag}>"); continue
        if l.strip() in ("", "---"):
            i += 1; continue
        buf = [l.strip()]; i += 1
        while i < len(ls) and ls[i].strip() and not re.match(r"^\s*(#|\||```|>|[-*] |\d+\. )", ls[i]):
            buf.append(ls[i].strip()); i += 1
        out.append("<p>" + linha(" ".join(buf)) + "</p>")
    return "\n".join(out)


def navegador():
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", shutil.which("google-chrome"), shutil.which("chromium")):
        if c and pathlib.Path(c).exists():
            return c
    sys.exit("Instale o Google Chrome ou o Microsoft Edge.")


def main():
    exe = navegador()
    with tempfile.TemporaryDirectory() as tmp:
        for nome, (titulo, arquivos) in PDFS.items():
            corpo = f'<div class="capa"><small>GRÁFICA MÁXIMA · SQUAD 15</small><h1>{titulo}</h1><p>Gerado a partir dos arquivos Markdown do repositório.</p></div>'
            for a in arquivos:
                corpo += f'<section class="doc"><p><code>{a}</code></p>{markdown((RAIZ / a).read_text(encoding="utf-8"))}</section>'
            pagina = pathlib.Path(tmp) / f"{nome}.html"
            pagina.write_text(f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title><style>{CSS}</style></head><body>{corpo}</body></html>', encoding="utf-8")
            destino = SAIDA / f"{nome}.pdf"
            destino.unlink(missing_ok=True)
            subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={tmp}/perfil", f"--print-to-pdf={destino}", pagina.as_uri()], check=True, capture_output=True, timeout=180)
            print(destino.name, destino.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
