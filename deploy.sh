#!/bin/sh
# Build the site and publish public/ to the gh-pages branch.
set -e
cd "$(dirname "$0")"
python3 build.py
touch public/.nojekyll
url=$(git remote get-url origin)
name=$(git config user.name); email=$(git config user.email)
cd public
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$email" commit -qm "Deploy site"
git push -qf "$url" gh-pages
rm -rf .git
