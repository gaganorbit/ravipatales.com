# ravipatales.com

    python3 build.py                                  # build into public/
    python3 -m http.server 8001 --directory public    # preview

- New blog post: copy `posts/_template.md` to `posts/2026-12-15-my-title.md`, edit, build.
- Photo: save as `assets/portrait.jpg`, build.
- Public email: set `EMAIL` in `build.py`.
- Deploy: upload the contents of `public/` to your host and point ravipatales.com at it.

## Publish

Commit your changes, then run `./deploy.sh`.
