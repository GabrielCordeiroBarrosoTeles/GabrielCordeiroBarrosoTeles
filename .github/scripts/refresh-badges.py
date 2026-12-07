"""Baixa os badges dinâmicos listados em profile/badges.tsv e salva no repositório.

Imagens servidas pelo próprio repo não passam pelo camo do GitHub, que dá timeout
quando o shields.io demora. Se um download falhar, o SVG anterior é mantido.
Badges "endpoint" são montados direto a partir do JSON local (sem esperar o raw do GitHub).
"""
import json
import subprocess
import urllib.parse

def static_url_from_endpoint(url: str) -> str:
    query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    json_url = query["url"][0]
    local_json = json_url.split("/main/", 1)[1]
    data = json.load(open(local_json, encoding="utf-8"))
    params = {
        "label": data.get("label", ""),
        "message": data["message"],
        "color": data.get("color", "blue"),
        "style": query.get("style", ["flat-square"])[0],
    }
    if data.get("namedLogo"):
        params["logo"] = data["namedLogo"]
    if data.get("logoColor"):
        params["logoColor"] = data["logoColor"]
    return "https://img.shields.io/static/v1?" + urllib.parse.urlencode(params)

def download(url: str, path: str) -> bool:
    tmp = path + ".tmp"
    for _ in range(5):
        result = subprocess.run(["curl", "-sfL", "--max-time", "30", "-o", tmp, url])
        if result.returncode == 0:
            subprocess.run(["mv", tmp, path], check=True)
            return True
    subprocess.run(["rm", "-f", tmp])
    return False

failures = 0
for line in open("profile/badges.tsv", encoding="utf-8").read().splitlines():
    if not line.strip():
        continue
    path, url = line.split("\t", 1)
    source = static_url_from_endpoint(url) if "/endpoint?" in url else url
    ok = download(source, path)
    print(("ok   " if ok else "FAIL ") + path)
    failures += 0 if ok else 1
# Falha isolada não derruba o job: o SVG anterior continua valendo.
print(f"{failures} falha(s)")
