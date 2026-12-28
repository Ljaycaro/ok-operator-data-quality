#!/usr/bin/env bash
# Downloads the Oklahoma Corporation Commission files into data/raw/.
# If a download fails, get the file manually from:
# https://oklahoma.gov/occ/divisions/oil-gas/oil-gas-data
set -e
BASE="https://oklahoma.gov/content/dam/ok/en/occ/documents/og/ogdatafiles"
mkdir -p "$(dirname "$0")/data/raw"
cd "$(dirname "$0")/data/raw"
for f in operator-list.xlsx operator-data-dictionary.xlsx rbdms-wells.csv rbdms-wells-data-dictionary.xlsx; do
  echo "Downloading $f ..."
  curl -L --fail -o "$f" "$BASE/$f"
done
ls -lh
echo "Downloaded on $(date +%Y-%m-%d). Record this date: the OCC may update these files."
