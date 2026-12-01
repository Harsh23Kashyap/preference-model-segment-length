# Third-party notices: study-039

## Unslop
The interface review in website/UNSLOP_REVIEW.md follows the Unslop skill and its signs list (references/signs.md) by Damir Sokolovsky (https://heydamir.design/unslop), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text is copied into the site; the review applies its checklist.

## Build tools
The website is built with Vite and TypeScript (npm devDependencies in website/package.json, versions pinned in website/package-lock.json), both under the MIT license (Vite) and the Apache License 2.0 (TypeScript). Their code is not shipped in website/dist/ beyond the bundler's generated output.

## Paper and code
Knox et al., arXiv 2206.02231v3, is cited, not redistributed. The authors' repository has no license and none of its code is used in public files (SOURCES.md).

## Python dependencies
numpy 2.5.5 and scipy 1.18.1 (BSD 3-Clause) and pytest 9.2.0 (MIT) are installed by uv from environment/uv.lock. None of their code is copied into this package.
