.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara269 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara269 demo

grafico:
	./bin/ara269 grafico assets/grafico.svg

serve:
	./bin/ara269 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara269 grafico /tmp/ara269-grafico-check.svg
	diff assets/grafico.svg /tmp/ara269-grafico-check.svg
	./bin/ara269 demo > /dev/null
	./bin/ara269 analisar exemplo/projetos.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
