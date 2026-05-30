.PHONY: gen gen-init-py clean help

## Generate protobuf stubs via buf
gen:
	buf generate

## Generate __init__.py files for all packages under src/gen/ecommerce
gen-init-py:
	@bash scripts/gen_init_py.sh

## Run buf generate then rebuild __init__.py files
gen-all: gen gen-init-py

## Remove generated files
clean:
	rm -rf src/gen/ecommerce

help:
	@grep -E '^##' Makefile | sed 's/## //'
