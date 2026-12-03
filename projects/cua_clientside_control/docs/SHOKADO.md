# Shokado is a core component of the family stack

Recorded after the owner pointed out that she had linked it and it was ignored.

> whhy did you ignore the linked thng this was supposed to be a core component of the moving family structure from notes.txt https://shokado.org/

## What it is, from its own repository

> GPU compiler infrastructure. Shokado does for GPU languages what LLVM does for CPU ones: an IR, a verifier, a linker, an optimizer, code generators, and a VM. It's one C library without dependencies, small enough to vendor, and safe to run on untrusted input.

| | |
|---|---|
| repo | github.com/shokado/shokado |
| language | C |
| stars | 422 |
| size_kb | 4426 |
| default_branch | main |
| tag | 0.1.0-alpha |
| release_assets | none -- it builds from source |
| root | ['Makefile', 'README.md', 'COPYRIGHT', 'SECURITY.md', 'VERSION', 'editors/', 'src/', 'std/', 'test/', 'tools/'] |
| build | ['make', 'make install', 'make unified -> bento.h (stb-style single header)'] |

## The build shape

No release assets. It builds from source with a C compiler:

```sh
make
make install
make unified   # writes the whole library as one header, bento.h, stb-style
```

## The stack it completes

| component | role |
|---|---|
| Shokado | GPU compiler: IR, verifier, linker, optimizer, codegen |
| Bento | the GPU language on top of Shokado |
| dl-openshell | panorama UI shell and window manager |
| gpui | the window and input surface |
| popit-shell 9-slice | the UI framework whose contour the surface keeps |

## Why it is core

a painter model generates frames and reuses a shared encoder's features. A painter model needs a rendering substrate.

gpui gives the window; dl-openshell gives the panorama shell; Shokado compiles the shaders; popit-shell 9-slice gives the contour. Four parts of one stack, and I was building a fifth thing beside it.

## How it matches the register

| family register | Shokado |
|---|---|
| a new framework built primarily in c/c++ | a C library, make, no dependencies |
| no raw html ever again | renders through GPU targets, not a browser |
| small enough to vendor | make unified writes one header |
| trust the platform | it IS the IR, verifier, linker, optimizer -- not a wrapper around one |
| safe on untrusted input | stated as a security property with a bounty |

## The consequence, including the part that is not done

a station's OUTPUT is spectra, but its DISPLAY is a GPU surface. The painter model lives on the GPU side of this stack, which is why the corpus-as-training-data reading and the Shokado link are the same architecture seen from two ends.

The public devkit example must build on Shokado or say plainly that it does not.

**Not done yet:**

- Shokado is not vendored into this office
- it has not been built here
- the example still ships without it
