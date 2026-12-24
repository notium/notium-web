"""Annonce une version publiée : python3 tool/announce.py notium 2.1.0

Lancé par la dernière étape des workflows « Windows » de Notium et de Notium
BG, une fois tous les fichiers de la release en ligne. Écrit le numéro dans
site/latest/<application>.txt, l'envoie dans main, puis attend de le lire sur
notium.org. Sans dépendance.

Un numéro plus petit que celui déjà en ligne n'est jamais écrit. Relancer la
commande est sans danger.
"""

import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ("notium", "notium-bg")
URL = "https://notium.org/latest/{}.txt"
PUSH_ATTEMPTS = 5
WAIT_SECONDS = 15 * 60
POLL_SECONDS = 20


def parse(text):
    """Le numéro x.y.z contenu dans text, en nombres, ou None."""
    match = re.fullmatch(r"(\d{1,6})\.(\d{1,6})\.(\d{1,6})", text, re.ASCII)
    return tuple(map(int, match.groups())) if match else None


def write(root, product, version):
    """Écrit version. Rend False si ce numéro, ou un plus grand, y est déjà."""
    file = Path(root) / "site" / "latest" / f"{product}.txt"
    if file.exists():
        current = parse(file.read_text(encoding="utf-8").strip())
        if current is None:
            raise SystemExit(f"{file.name} ne contient pas un numéro de version")
        if current >= parse(version):
            return False
    file.write_text(version + "\n", encoding="utf-8", newline="\n")
    return True


def git(root, *arguments, check=True):
    return subprocess.run(["git", "-C", str(root), *arguments], check=check)


def push(root, product, version):
    """Rend False s'il n'y avait rien à écrire.

    Si main a avancé entre-temps (l'autre application, une modification du
    site), recommence depuis sa dernière version.
    """
    for _ in range(PUSH_ATTEMPTS):
        git(root, "fetch", "origin", "main")
        git(root, "checkout", "--force", "--detach", "FETCH_HEAD")
        if not write(root, product, version):
            return False
        git(root, "add", f"site/latest/{product}.txt")
        git(root, "commit", "-m", f"Dernière version : {product} {version}")
        if git(root, "push", "origin", "HEAD:main", check=False).returncode == 0:
            return True
    raise SystemExit("le numéro n'a pas pu être envoyé dans notium-web")


def read_online(product):
    # L'adresse exacte que lisent les applications, sans rien y ajouter.
    with urllib.request.urlopen(URL.format(product), timeout=20) as answer:
        return parse(answer.read(1024).decode("utf-8").split("\n")[0].strip())


def wait_online(product, version, read=read_online, wait=WAIT_SECONDS):
    """Attend que le site donne version, ou une version plus récente."""
    end = time.monotonic() + wait
    while True:
        try:
            online = read(product)
        except (OSError, ValueError) as error:
            print(f"pas encore lisible : {error}", flush=True)
            online = None
        if online is not None and online >= parse(version):
            return
        if time.monotonic() >= end:
            raise SystemExit(f"{URL.format(product)} n'annonce pas {version}")
        time.sleep(min(POLL_SECONDS, wait))


def main(arguments):
    if len(arguments) != 2 or arguments[0] not in PRODUCTS or not parse(arguments[1]):
        raise SystemExit("usage : announce.py notium|notium-bg x.y.z")
    product, version = arguments
    if not push(ROOT, product, version):
        print("Le site contient déjà ce numéro, ou un plus grand.")
    wait_online(product, version)
    print(f"{URL.format(product)} annonce {version} ou une version plus récente.")


if __name__ == "__main__":
    main(sys.argv[1:])
