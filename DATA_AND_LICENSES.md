# Data and licenses: study-039

## Data
- All MDPs are synthetic and generated locally by src/prefs.py from fixed seeds (development 1000 to 1019, evaluation 0 to 59). No dataset is downloaded.
- results/ holds only outputs of our own code. They are released under the same MIT license as the code.
- The paper's human-preference dataset (Dataverse) was not used and its license was not checked.

## Paper
Knox, Hatgis-Kessell, Booth, Niekum, Stone and Allievi, "Models of human preference for learning reward functions", arXiv 2206.02231v3, https://arxiv.org/abs/2206.02231v3. Cited, not redistributed.

## Authors' code
https://github.com/Stephanehk/Learning-OA-From-Prefs (commit 2de458b) has no LICENSE file. It was read only in private/ and none of it appears in public files; src/prefs.py is a separate reimplementation.

## Our code and text
MIT, see LICENSE.

## Dependencies
- Python: numpy 2.5.5 (BSD 3-Clause), scipy 1.18.1 (BSD 3-Clause), pytest 9.2.0 (MIT), pinned in environment/uv.lock. Not redistributed.
- Site: Vite (MIT) and TypeScript (Apache License 2.0), pinned in website/package-lock.json. See THIRD_PARTY_NOTICES.md.
