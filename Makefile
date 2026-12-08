# The single interface to the repo. README's quickstart, AGENTS.md's verification loop and CI call these targets.
# CI runs `make verify`. Targets marked (local) need ffmpeg, the installed fonts or a long render, and are not run in CI.

PY     ?= $(if $(wildcard .venv/bin/python),$(abspath .venv/bin/python),python3)
SUITES ?=
PYB     = $(PY) -B
F0     ?= 0
F1     ?= 64070
OUT    ?= film.mp4

.PHONY: help setup verify evidence test-aq base-wav verify-sound verify-pops-all sound stills base film film-live film-hd clean

help:
	@grep -E '^[a-z-]+:.*## ' Makefile | sed 's/:.*## /\t/' | expand -t 18

setup: ## create .venv with the pinned packages
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

verify: ## CI: aq checks, gold, captions, pops, timeline; compare with evidence/; check doc numbers
	$(PYB) src/tools/verify.py --check

evidence: ## rewrite the committed ledgers in evidence/ after an intended change (SUITES="sound pops_all" for the local ones)
	$(PYB) src/tools/verify.py --write $(SUITES)

test-aq: ## the model and paper checks alone (32, 37, 41, 28)
	$(PYB) src/tools/verify.py --check aq

sound: ## (local) render src/animatic/sketch.wav on the film's clock
	cd src/animatic && $(PYB) sound.py

base-wav: ## (local) the plates' own track, plates/audio2.py at 22,050 Hz: src/animatic/base.wav (for the port check)
	cd src/plates && $(PYB) audio2.py && ffmpeg -v error -y -i audio2.wav -ar 22050 ../animatic/base.wav && rm audio2.wav

verify-sound: sound $(if $(wildcard src/animatic/base.wav),,base-wav) ## (local) the eight sound checks, ledger evidence/sound.json
	$(PYB) src/tools/verify.py --check sound

verify-pops-all: ## (local, ~8 min) pops over the whole of LOGOS, ledger evidence/pops_all.json
	$(PYB) src/tools/verify.py --check pops_all

stills: ## (local) the README stills in docs/stills/ and evidence/stills.json
	$(PYB) src/tools/stills.py

base: ## (local, ~12 min) the first NOUS as raw frames: src/animatic/base.rgb
	cd src/plates && $(PYB) nous2.py render 0 3600 ../animatic/first_nous_1080.mp4
	cd src/animatic && ffmpeg -v error -y -i first_nous_1080.mp4 -vf scale=640:360,fps=24 -pix_fmt rgb24 -f rawvideo base.rgb

film: ## (local) audience film, 640x360 24 fps, frames F0..F1 to OUT (needs base.rgb)
	cd src/animatic && NOUS_AUDIENCE=1 $(PYB) build.py $(F0) $(F1) $(abspath $(OUT))

film-live: ## (local) as film, with the plates drawn at each frame's true time (for a film to be shown)
	cd src/animatic && NOUS_LIVE=1 NOUS_AUDIENCE=1 $(PYB) build.py $(F0) $(F1) $(abspath $(OUT))

film-hd: ## (local) 1920x1080 60 fps, plates live; whole film is F1=160176
	cd src/animatic && $(PYB) render_hd.py $(F0) $(F1) $(abspath $(OUT))

clean: ## remove caches, partial renders and temporary files
	find . -path ./.venv -prune -o \( -name __pycache__ -o -name '*.pyc' -o -name '*.part.mp4' -o -name '*.tmp' -o -name .DS_Store \) -print0 | xargs -0 rm -rf
