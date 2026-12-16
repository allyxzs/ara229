.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara229 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara229 demo

grafico:
	./bin/ara229 grafico assets/grafico.svg

serve:
	./bin/ara229 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara229 grafico /tmp/grafico-229.svg
	diff assets/grafico.svg /tmp/grafico-229.svg
	./bin/ara229 demo > /dev/null
	./bin/ara229 mediar exemplo/caso-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
