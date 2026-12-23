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
| `tests/check_site.py` | contrôles lancés avant chaque mise en ligne |

## Modifier le site

Changer les **deux** pages : elles doivent garder la même structure. Puis :

```sh
python3 tests/check_site.py
python3 -m http.server --directory site   # http://localhost:8000
```

Les liens de téléchargement mènent à la dernière version publiée sur GitHub :
rien à changer ici quand une version sort.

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
