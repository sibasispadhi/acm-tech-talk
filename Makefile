.PHONY: help install sim charts serve deck deck-pdf all clean

PY := .venv/bin/python
UV := uv pip install --index-url https://pypi.ci.artifacts.walmart.com/artifactory/api/pypi/external-pypi/simple --allow-insecure-host pypi.ci.artifacts.walmart.com

help:
	@echo "Retry-Storm Demo — Makefile targets:"
	@echo "  make install     — create venv and install package"
	@echo "  make sim         — run simulator for all 3 policies (writes experiments/results/*.json)"
	@echo "  make charts      — regenerate static PNGs for slides (charts/output/*.png)"
	@echo "  make serve       — start local HTTP server, open both HTML dashboards"
	@echo "  make deck        — render Marp deck to HTML (needs npx)"
	@echo "  make deck-pdf    — render Marp deck to PDF (needs npx + Chromium)"
	@echo "  make deck-preview — render each slide as a PNG for review"
	@echo "  make all         — sim + charts + deck"
	@echo "  make clean       — delete generated artifacts"

install:
	uv venv --index-url https://pypi.ci.artifacts.walmart.com/artifactory/api/pypi/external-pypi/simple --allow-insecure-host pypi.ci.artifacts.walmart.com
	$(UV) -e .

sim:
	$(PY) -m retry_storm.cli --policy all

charts: sim
	$(PY) charts/generate_static.py

serve:
	$(PY) dashboard/serve.py

deck:
	npx --yes @marp-team/marp-cli@latest deck/slides.md --theme deck/theme.css --html --allow-local-files --output deck/slides.html

deck-pdf:
	npx --yes @marp-team/marp-cli@latest deck/slides.md --theme deck/theme.css --pdf --allow-local-files --output deck/slides.pdf

deck-preview:
	npx --yes @marp-team/marp-cli@latest deck/slides.md --theme deck/theme.css --images png --allow-local-files --output deck/preview
	@for f in deck/preview.0*; do [ -f "$$f" ] && mv "$$f" "$${f}.png"; done
	@echo "Wrote deck/preview.*.png"

all: sim charts deck

clean:
	rm -rf experiments/results/*.json charts/output/*.png deck/slides.html deck/slides.pdf
