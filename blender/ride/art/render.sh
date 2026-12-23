#!/bin/sh
# Draws a sign sheet: sh render.sh delhi 3436
cd "$(dirname "$0")" && "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$(mktemp -d)" --window-size=1024,$2 --screenshot="$PWD/$1.png" "file://$PWD/$1.html"
