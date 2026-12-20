#!/bin/bash
# Install the Catala toolchain (catala + clerk 1.3.2) into an opam switch.
#
# On a machine with normal network access this is all you need:
#
#   opam switch create catala ocaml-system   # or any OCaml >= 4.14
#   eval $(opam env --switch=catala)
#   opam install catala.1.3.2
#
# The rest of this script is the workaround used in a sandbox whose network
# allowed github.com over git but not opam.ocaml.org, erratique.ch,
# gitlab.inria.fr or GitHub archive downloads. It pins each blocked package to
# the git tag of the same release, and builds menhir from Ubuntu's source
# package. Expect roughly 15 minutes on first install.
set -euo pipefail

export OPAMYES=1
command -v opam >/dev/null || { apt-get update -qq; apt-get install -y -qq opam bubblewrap m4 pkg-config libgmp-dev ninja-build; }

[ -d "${OPAMROOT:-$HOME/.opam}" ] || opam init --disable-sandboxing --bare -n default git+https://github.com/ocaml/opam-repository.git
opam switch list -s | grep -qx catala || opam switch create catala --packages=ocaml-system
eval "$(opam env --switch=catala)"

if [ "${RESTRICTED_NETWORK:-0}" = 1 ]; then
  # menhir* from Ubuntu's source package (gitlab.inria.fr unreachable).
  # apt-get source needs deb-src entries; Ubuntu 24.04 images ship without them.
  src=/etc/apt/sources.list.d/ubuntu.sources
  if [ -f "$src" ] && ! grep -q '^Types:.*deb-src' "$src"; then
    sed -i 's/^Types: deb$/Types: deb deb-src/' "$src" && apt-get update -qq
  fi
  work=$(mktemp -d)
  (cd "$work" && apt-get source -q --download-only menhir && tar xf menhir_*.orig.tar.xz)
  M=$(echo "$work"/menhir-*/)
  # The Debian "+ds" tarball strips the manual, which menhir's install rule expects.
  for f in manual.pdf manual.html manual001.png manual002.png manual003.png; do
    [ -e "$M/doc/$f" ] || echo placeholder > "$M/doc/$f"
  done
  for p in menhir menhirLib menhirSdk menhirCST; do opam pin add -n -k path "$p.20231231" "$M"; done

  pin() { opam pin add -n "$1" "git+$2"; }
  for p in topkg.1.1.1 cmdliner.2.1.2 uutf.1.0.4 uucp.18.0.0 astring.0.8.5 fmt.0.11.0 ptime.1.2.0; do
    pin "$p" "https://github.com/dbuenzli/${p%%.*}#v${p#*.}"
  done
  pin angstrom.0.16.1 https://github.com/inhabitedtype/angstrom#0.16.1
  pin bigstringaf.0.10.0 https://github.com/inhabitedtype/bigstringaf#0.10.0
  pin bindlib.6.0.0 https://github.com/rlepigre/ocaml-bindlib#6.0.0
  pin catala.1.3.2 https://github.com/CatalaLang/catala#1.3.2
  pin cppo.1.8.0 https://github.com/ocaml-community/cppo#v1.8.0
  pin gen.1.1 https://github.com/c-cube/gen#v1.1
  pin json-data-encoding.1.1.1 https://github.com/pirbo/json-data-encoding#1.1.1
  pin ninja_utils.2.0.0 https://github.com/CatalaLang/ninja_utils#2.0.0
  pin ocamlbuild.0.16.1 https://github.com/ocaml/ocamlbuild#0.16.1
  pin ocamlfind.1.9.8 https://github.com/ocaml/ocamlfind#findlib-1.9.8
  pin ocolor.1.3.1 https://github.com/marc-chevalier/ocolor#1.3.1
  pin otoml.1.0.5 https://github.com/dmbaturin/otoml#1.0.5
  pin ppx_derivers.1.2.1 https://github.com/ocaml-ppx/ppx_derivers#1.2.1
  pin re.1.14.0 https://github.com/ocaml/ocaml-re#1.14.0
  pin sexplib0.v0.17.0 https://github.com/janestreet/sexplib0#v0.17.0
  pin ubase.0.20 https://github.com/sanette/ubase#0.20
  pin zarith.1.14 https://github.com/ocaml/Zarith#release-1.14
  # Some packages fetched fine from GitHub release URLs in the sandbox where
  # this was written (crunch, cstruct, hex, ppxlib, sedlex, uri, alcotest).
  # If one of them fails for you, pin it the same way.
fi

opam install catala.1.3.2
catala --version
