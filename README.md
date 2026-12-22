# openbga.github.io

The project finder for [OpenBGA](https://openbga.org/), served at <https://openbga.github.io/>. The
organization's own website is <https://openbga.org/>, from the `openbga.org` repository. It holds a landing page for the nine OpenBGA projects, a
`robots.txt`, a `sitemap.xml` that covers the landing page and every project site, and a
`404.html`. The projects are OpenBGA Environmental LIMS, OpenBGA QM LIMS, OpenBGA Toxicology
LIMS, OpenBGA Biorepository, OpenBGA Interface Engine, OpenBGA Lab Ops, OpenBGA Veterinary LIMS,
OpenBGA Pathology LIMS and OpenBGA Clinical Research LIMS. Each project publishes its own site
from its own repository at `https://openbga.github.io/<repo>/`. This repository holds only the
organization site.

Are you looking for support? Contact [bgasoft.com](https://bgasoft.com/).

## Publishing

GitHub Pages serves the `main` branch from the repository root, with no build step. Merging a
pull request into `main` publishes it. Project sites are unaffected because GitHub serves them
from the repositories named after them, under this host.

Files are plain static assets: `index.html` (styles inline, no external fonts or frameworks),
`404.html`, `favicon.png`, `apple-touch-icon.png`, `img/`, `robots.txt`, `sitemap.xml` and `scripts/generate_sitemap.py`.

## Regenerating the sitemap

Rerun the script when a project site gains, loses or renames a public HTML page (a new
roadmap or documentation page, for example), when a project site is added or removed, and
after any change to the list of projects:

```sh
python3 scripts/generate_sitemap.py
```

It needs Python 3 and no third-party packages. It crawls the live site of each project, follows
internal links that stay under the project's path, keeps pages that return 200 and are not
marked `noindex`, and rewrites `sitemap.xml`. Use `--check` to print the URLs without writing.
Review the diff, then open a pull request. When a project is added, add its repository name to
`PROJECTS` in the script and a card to `index.html`.

## Licence

No licence file is included for this site. The projects it describes are released under
AGPL-3.0-only in their own repositories.
