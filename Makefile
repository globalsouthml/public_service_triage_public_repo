PYTHON ?= python3
PYTHON_FIG ?= /opt/anaconda3/bin/python3

.PHONY: validate-samples validate-linked-samples score-samples report-samples compare-samples test-prompt-rendering bootstrap-localized-drafts bootstrap-english-reference-localization-packets bootstrap-tanzania-english-reference-expansion bootstrap-tanzania-reference-localization-packets build-scaleup-collaborator-packet build-scaleup-multilingual-v1-bundle freeze-scaleup-results finalize-reviewed-human-eval export-localization-sheets export-review-sheets paper-figures paper paper-clean

validate-samples:
	$(PYTHON) scripts/validate_records.py --kind service_cards --path templates/service_cards.sample.jsonl
	$(PYTHON) scripts/validate_records.py --kind benchmark_items --path templates/benchmark_items.sample.jsonl
	$(PYTHON) scripts/validate_records.py --kind predictions --path templates/predictions.sample.jsonl

validate-linked-samples:
	$(PYTHON) scripts/validate_dataset.py --service-cards templates/service_cards.sample.jsonl --benchmark templates/benchmark_items.sample.jsonl

score-samples:
	$(PYTHON) scripts/score_triage.py --gold templates/benchmark_items.sample.jsonl --predictions templates/predictions.sample.jsonl --output results/tables/sample_metrics.json

report-samples:
	$(PYTHON) scripts/render_experiment_report.py --gold templates/benchmark_items.sample.jsonl --predictions templates/predictions.sample.jsonl --output results/reports/sample_report.md --title "Sample Triage Report"

compare-samples:
	$(PYTHON) scripts/compare_prediction_runs.py --gold templates/benchmark_items.sample.jsonl --original templates/predictions.sample.jsonl --counterpart templates/predictions.sample.jsonl --output-json results/tables/sample_compare.json --output-md results/reports/sample_compare.md --title "Sample Comparison"

test-prompt-rendering:
	$(PYTHON) scripts/test_prompt_rendering.py

bootstrap-localized-drafts:
	$(PYTHON) scripts/bootstrap_localized_drafts.py --service-cards data/service_cards/service_cards.en_source_draft.jsonl --benchmark data/pilot/pilot_items.en_seed.jsonl --output-dir data

bootstrap-english-reference-localization-packets:
	$(PYTHON) scripts/bootstrap_english_reference_localization_packets.py

bootstrap-tanzania-english-reference-expansion:
	$(PYTHON) scripts/bootstrap_english_reference_expansion.py --blueprint data/pilot/pilot_blueprint.tz_en_reference_expansion.json --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --output-jsonl data/pilot/pilot_items.tz_en_reference_stub.jsonl --output-csv data/pilot/pilot_items.tz_en_reference_sheet.csv

bootstrap-tanzania-reference-localization-packets:
	$(PYTHON) scripts/bootstrap_tanzania_reference_localization_packets.py

build-scaleup-collaborator-packet:
	$(PYTHON) scripts/build_scaleup_collaborator_packet.py

build-scaleup-multilingual-v1-bundle:
	$(PYTHON) scripts/build_scaleup_multilingual_v1_bundle.py

freeze-scaleup-results:
	$(PYTHON) scripts/freeze_scaleup_results.py

finalize-reviewed-human-eval:
	$(PYTHON) scripts/freeze_scaleup_results.py

export-localization-sheets:
	$(PYTHON) scripts/export_localization_sheet.py --input data/pilot/pilot_items.si_stub.jsonl --output data/pilot/pilot_items.si_sheet.csv
	$(PYTHON) scripts/export_localization_sheet.py --input data/pilot/pilot_items.ta_stub.jsonl --output data/pilot/pilot_items.ta_sheet.csv

export-review-sheets:
	$(PYTHON) scripts/export_localization_sheet.py --input data/pilot/pilot_items.si_draft.jsonl --output data/pilot/pilot_items.si_review_sheet.csv
	$(PYTHON) scripts/export_localization_sheet.py --input data/pilot/pilot_items.ta_draft.jsonl --output data/pilot/pilot_items.ta_review_sheet.csv

paper:
	@if command -v tectonic >/dev/null 2>&1; then \
		cd paper && mkdir -p .tectonic-cache && TECTONIC_CACHE_DIR=$$(pwd)/.tectonic-cache tectonic --keep-logs --keep-intermediates main.tex; \
	elif command -v latexmk >/dev/null 2>&1; then \
		cd paper && latexmk -pdf -interaction=nonstopmode main.tex; \
	elif command -v pdflatex >/dev/null 2>&1; then \
		cd paper && pdflatex -interaction=nonstopmode main.tex; \
		cd paper && pdflatex -interaction=nonstopmode main.tex; \
	else \
		echo "No LaTeX compiler found. Install Tectonic, latexmk, or pdflatex to compile the paper."; \
		exit 1; \
	fi

paper-figures:
	cd paper && mkdir -p .mplconfig .fontconfig && MPLCONFIGDIR=$$(pwd)/.mplconfig XDG_CACHE_HOME=$$(pwd)/.fontconfig $(PYTHON_FIG) make_figures.py

paper-clean:
	rm -f paper/*.aux paper/*.bbl paper/*.bcf paper/*.blg paper/*.fdb_latexmk paper/*.fls paper/*.log paper/*.out paper/*.pdf paper/*.run.xml paper/*.synctex.gz paper/*.toc
