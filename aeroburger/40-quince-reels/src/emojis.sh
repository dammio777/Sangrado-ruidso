#!/bin/bash
# baja los emojis de Apple (160 px) de github.com/iamcal/emoji-data
cd "$(dirname "$0")/../assets/emo"
for e in 1f60e 1f635-200d-1f4ab 1f62c 1f910 1f633 1f924 "$@"; do [ -s $e.png ] || curl -sfL -o $e.png https://raw.githubusercontent.com/iamcal/emoji-data/master/img-apple-160/$e.png || echo falta $e; done
