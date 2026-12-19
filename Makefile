# Local workflow. Needs only python3 (standard library).
PYTHON ?= python3
PORT ?= 8000

.PHONY: build serve clean

# Build _site/ from content.md, template.html and static/.
build:
	$(PYTHON) build.py

# Build, serve _site/ on $(PORT), and rebuild whenever a source file changes.
serve:
	$(PYTHON) build.py --serve $(PORT)

clean:
	rm -rf _site
