"""Desenha assets/contribuicoes-{claro,escuro}.svg com as contribuições do último ano.

Só usa números que o GitHub já mostra no perfil. As contribuições privadas entram
quando "Private contributions" está ligado nas configurações do perfil.
"""
import json, os, pathlib, sys, urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
TEMAS = {
    "claro": dict(fundo="#f3f5fa", borda="#e2e7f3", linha="#d3dbee", tinta="#1f3fbf", mudo="#5a6482"),
    "escuro": dict(fundo="#0c1633", borda="#26345f", linha="#33457f", tinta="#9db4ff", mudo="#a9b6dc"),
}
CONSULTA = """query($login:String!){user(login:$login){createdAt contributionsCollection{
restrictedContributionsCount contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def buscar():
    corpo = json.dumps({"query": CONSULTA, "variables": {"login": os.environ["LOGIN"]}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", corpo,
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        resposta = json.load(r)
    if resposta.get("errors"):
        sys.exit(f"Erro do GitHub: {resposta['errors']}")
    usuario = resposta["data"]["user"]
    c = usuario["contributionsCollection"]
    if not c["restrictedContributionsCount"]:
        print("::warning::Contribuições privadas desligadas no perfil. Mantive a imagem anterior.")
        sys.exit(0)
    cal = c["contributionCalendar"]
    return cal["totalContributions"], [[(d["date"], d["contributionCount"]) for d in s["contributionDays"]] for s in cal["weeks"]], usuario["createdAt"][:4]


def n(x):
    return f"{x:,}".replace(",", ".")


def desenhar(total, semanas, desde, cor, fonte):
    melhor = max(sum(q for _, q in s) for s in semanas)
    itens = [(n(total), "contribuições em 12 meses"), (n(melhor), "na melhor semana"), (str(desde), "ano de entrada no GitHub")]
    p = []
    for x, (valor, rotulo) in zip((52, 500, 900), itens):
        if x > 52:
            p.append(f'<path d="M{x-48} 44V156" stroke="{cor["linha"]}" stroke-width="2"/>')
        p.append(f'<text class="h" x="{x}" y="106" fill="{cor["tinta"]}">{valor}</text>'
                 f'<text class="t" x="{x+2}" y="148" fill="{cor["mudo"]}">{rotulo}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 200" role="img" aria-label="{n(total)} contribuições em 12 meses, {n(melhor)} na melhor semana, no GitHub desde {desde}">
<style>{fonte}.h{{font:800 78px Hanken,"Segoe UI",sans-serif;letter-spacing:-.03em}}.t{{font:600 25px Hanken,"Segoe UI",sans-serif}}</style>
<rect x="1" y="1" width="1278" height="198" rx="20" fill="{cor["fundo"]}" stroke="{cor["borda"]}" stroke-width="2"/>
{"".join(p)}
</svg>
'''


def main():
    if len(sys.argv) > 1:  # prévia local: arquivo com {"total", "semanas", "desde"}
        d = json.loads(pathlib.Path(sys.argv[1]).read_text())
        total, semanas, desde = d["total"], d["semanas"], d["desde"]
    else:
        total, semanas, desde = buscar()
    fonte = (RAIZ / "scripts" / "fonte.css").read_text()
    for nome, cor in TEMAS.items():
        (RAIZ / "assets" / f"contribuicoes-{nome}.svg").write_text(desenhar(total, semanas, desde, cor, fonte), encoding="utf-8", newline="\n")
    print(f"{n(total)} contribuições")


if __name__ == "__main__":
    main()
