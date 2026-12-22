#!/bin/bash
# Check S736_2.FactsThatMatter against S736_2.GeneralProhibitions on random
# answers: see tools/facts_that_matter/check.ml. Needs the Catala toolchain
# (tools/setup_catala.sh), and nothing else. Always the same random numbers.
set -euo pipefail
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

clerk build -b ocaml --build-dir="$TMP/_build" --target-dir="$TMP/_targets" \
  > "$TMP/log" 2>&1 || { cat "$TMP/log"; exit 1; }
cp -r "$TMP/_targets/ocaml/ear" "$TMP/_targets/ocaml/libcatala" tools/facts_that_matter "$TMP/"

# The countries, the facts, and every ECCN the code names with "entry of" or
# "paragraph of", are read from the model, so that a new one is tested without
# a change here.
constructors() { # file, module: each constructor with its name
  echo "[|"
  sed -n "/^module $2 :/,/^end/s/^ *| \([A-Za-z0-9]*\)\$/  (\1, \"\1\");/p" "$TMP/ear/$1.mli"
  echo "|]"
}
{
  echo "let countries = Supp1_740_country_groups.Country.$(constructors Supp1_740_country_groups Country)"
  echo "let rs_facts = S742_6.Fact.$(constructors S742_6 Fact)"
  echo "let ns_facts = S736_2.NsOnlyFact.$(constructors S736_2 NsOnlyFact)"
  echo "let named = Ear_types.ProductGroup.["
  cat ear/part_734/s734_4.catala_en ear/part_738/s738_4.catala_en ear/part_742/s742_4.catala_en ear/part_742/s742_6.catala_en |
    grep -oE "(entry|paragraph) of [0-9]+, (T\.)?ProductGroup\.[A-E], [0-9]+(, [0-9]+)*" | sort -u |
    sed -E 's/^[a-z]+ of ([0-9]+), (T\.)?ProductGroup\.([A-E]), ([0-9]+)(, ([0-9]+))?$/  (\1, \3, \4, [\6]);/'
  echo "]"
} > "$TMP/facts_that_matter/pools.ml"

echo '(lang dune 3.0)
(package (name ear-ala) (allow_empty))' > "$TMP/dune-project"
cd "$TMP"
dune build --root . --profile release ./facts_that_matter/check.exe
./_build/default/facts_that_matter/check.exe "$@"
