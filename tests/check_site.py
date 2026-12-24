"""Contrôles du site, sans dépendance : python3 tests/check_site.py

- aucune ressource (police, image, style, script) ne vient d'un autre site ;
- aucun script ;
- chaque lien interne mène à un fichier ou à une ancre qui existe ;
- les pages française et anglaise ont la même structure ;
- chaque fichier de site/latest/ ne contient qu'un numéro de version.
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
PAGES = [SITE / "index.html", SITE / "en" / "index.html"]
# Balises <link> qui déclarent une adresse sans rien charger.
DECLARATIVE = {"canonical", "alternate"}
# Lus par les applications installées : ces adresses ne changent jamais.
LATEST = {"notium.txt", "notium-bg.txt"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.ids, self.links, self.resources = [], set(), [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a.get("class")))
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a":
            self.links.append(a["href"])
        elif tag == "link" and a["rel"] not in DECLARATIVE:
            self.resources.append(a["href"])
        for name in ("src", "srcset", "poster", "data"):
            if a.get(name):
                self.resources.append(a[name])


def is_external(url):
    return re.match(r"(?:[a-z][a-z0-9+.-]*:|//)", url, re.I) is not None


def main():
    errors, structures = [], []
    for path in PAGES:
        name = path.relative_to(SITE)
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        structures.append(page.tags)
        if any(tag == "script" for tag, _ in page.tags):
            errors.append(f"{name} : contient un script")
        for url in page.resources:
            if is_external(url):
                errors.append(f"{name} : ressource externe {url}")
        for url in page.links + page.resources:
            if is_external(url):
                if not url.startswith("https://"):
                    errors.append(f"{name} : lien non sécurisé {url}")
                continue
            file, _, anchor = url.partition("#")
            target = (path.parent / file).resolve()
            if file in ("", ".", "./"):
                target = path
            elif target.is_dir():
                target /= "index.html"
            if not target.is_file():
                errors.append(f"{name} : lien cassé {url}")
            if anchor and anchor not in page.ids:
                errors.append(f"{name} : ancre absente {url}")
    if structures[0] != structures[1]:
        errors.append("les pages française et anglaise n'ont pas la même structure")

    css = (SITE / "style.css").read_text(encoding="utf-8")
    for url in re.findall(r"url\([\"']?([^\"')]+)", css):
        if is_external(url):
            errors.append(f"style.css : ressource externe {url}")
        elif not (SITE / url).is_file():
            errors.append(f"style.css : fichier absent {url}")
    if "@import" in css:
        errors.append("style.css : @import interdit")

    latest = {file.name: file for file in (SITE / "latest").iterdir()}
    if set(latest) != LATEST:
        errors.append(f"latest/ : fichiers attendus {sorted(LATEST)}")
    for name, file in latest.items():
        if not re.fullmatch(rb"\d+\.\d+\.\d+\n", file.read_bytes()):
            errors.append(f"latest/{name} : doit contenir seulement un numéro x.y.z")

    print("\n".join(errors) or "Site correct.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
