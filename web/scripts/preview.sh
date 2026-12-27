#!/usr/bin/env bash
# Static preview that can be hosted from any folder (relative links, no names starting with "_")
set -e; cd "$(dirname "$0")/.."; RELATIVE=1 npx next build; rm -rf preview; cp -r out preview; cd preview
find . -name '*.txt' -delete; rm -rf 404.html _not-found*; mv _next xnext; find xnext -name '_*Manifest.js' -delete; find . -type d -empty -delete
grep -rl '_next' . --include=*.html --include=*.js --include=*.css | xargs sed -i 's/_next/xnext/g'
