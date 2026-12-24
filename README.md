# Site de Notium

Le site vitrine de [Notium](https://github.com/notium/notium) et de
[Notium BG](https://github.com/notium/notium-bg), prévu à l'adresse
<https://notium.org>.

Deux pages HTML et une feuille de style, sans script, sans cookie et sans
aucune ressource chargée depuis un autre site.

| Fichier | Contenu |
|---|---|
| `site/index.html` | page en français |
| `site/en/index.html` | page en anglais |
| `site/style.css` | mise en forme des deux pages |
| `site/fonts/`, `site/images/` | police, photo, icône, images de partage |
| `site/latest/` | numéro de la dernière version de chaque application |
| `tool/announce.py` | change ce numéro quand une version est publiée |
| `tests/` | contrôles lancés avant chaque mise en ligne |

## Modifier le site

Changer les **deux** pages : elles doivent garder la même structure. Puis :

```sh
python3 tests/check_site.py
python3 -m http.server --directory site   # http://localhost:8000
```

Les liens de téléchargement mènent à la dernière version publiée sur GitHub :
rien à changer ici quand une version sort.

## Numéro de la dernière version

Notium et Notium BG lisent une fois par jour
<https://notium.org/latest/notium.txt> et
<https://notium.org/latest/notium-bg.txt>. **Ne jamais déplacer ces fichiers** :
les versions déjà installées continueront à les lire.

Le numéro change tout seul : à la fin de la publication d'une version, le
workflow « Windows » de chaque application lance `tool/announce.py`, qui écrit
dans `main`. Il utilise une clé d'accès par application, à créer une seule
fois :

```sh
ssh-keygen -t ed25519 -N '' -C 'annonce notium' -f notium-annonce
```

1. Dans ce dépôt, *Settings → Deploy keys → Add deploy key* : coller le contenu
   de `notium-annonce.pub` et cocher *Allow write access*.
2. Dans le dépôt de l'application, *Settings → Secrets and variables → Actions →
   New repository secret* : nom `ANNOUNCE_KEY`, valeur le contenu de
   `notium-annonce`.
3. Supprimer les deux fichiers.

Recommencer avec une autre clé pour Notium BG : GitHub refuse la même clé deux
fois.

## Mise en ligne

`.github/workflows/pages.yml` met le site en ligne à chaque fusion dans `main`.
À régler une seule fois dans le dépôt : *Settings → Pages → Source → GitHub
Actions*.

Pour l'adresse notium.org, *Settings → Pages → Custom domain*, et chez le
fournisseur du nom de domaine :

| Type | Nom | Valeur |
|---|---|---|
| A | `@` | `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153` |
| CNAME | `www` | `notium.github.io` |

## Ressources tierces

| Ressource | Auteur | Licence |
|---|---|---|
| Photo des tournesols, recadrée | [gtknj](https://www.flickr.com/photos/ogachin/3965388197) | CC BY 2.0 |
| Police IBM Plex Sans 1.1.0 | IBM Corp. | OFL 1.1, `site/fonts/OFL.txt` |
| Icônes Material du téléphone | Google | Apache 2.0, `licenses/Apache-2.0.txt` |

## Licence

Copyright © 2026 les auteurs de Notium.

Le code et les textes du site sont distribués sous la licence **CeCILL v2.1**
(texte dans [`LICENSE`](LICENSE), version anglaise ; les versions française et
anglaise font également foi, voir <https://cecill.info>).

**Le nom « Notium » et le logo (la vague, sous toutes ses formes) ne sont pas
couverts par cette licence : tous droits réservés.** Ils peuvent servir à
désigner Notium, par exemple dans un article, et être redistribués avec une
copie non modifiée du site. Une version modifiée doit porter un autre nom et un
autre logo.

*The name “Notium” and the logo (the wave, in all its forms) are not covered by
the CeCILL license: all rights reserved. They may be used to refer to Notium and
redistributed with unmodified copies. Modified versions must use another name
and another logo.*

Les ressources tierces ci-dessus conservent leur propre licence.
