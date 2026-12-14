SHELL := /bin/bash
# tamanhos do dataset: S para desenvolver, M no CI de PR, L no bench semanal (ADR 0002)
S := 1000000
M := 5000000
L := 20000000
XL := 50000000
TAMANHO ?= M
N ?= 7
export LAB_DSN ?= postgresql://lab:lab@localhost:5433/lab
PSQL = psql "$(LAB_DSN)" -X -q -v ON_ERROR_STOP=1

.PHONY: help up down dados case bench report baseline compare custo-escrita whatif test lint

help:          ## lista os alvos
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*##/\t/'

up:            ## sobe o Postgres 16 com a config fixa (docker/postgresql.conf)
	docker compose up -d --build --wait

down:          ## derruba e apaga o volume
	docker compose down -v

dados:         ## gera o dataset (TAMANHO=S|M|L|XL)
	$(PSQL) -v linhas=$($(TAMANHO)) -f datasets/gerar.sql

case:          ## esqueleto de caso novo: make case NAME=13-hash-index
	python -m harness novo $(NAME)

bench:         ## mede todos os casos (CASOS="01 02" para filtrar, N execuções por variante)
	python -m harness run -n $(N) $(if $(CASOS),-c $(CASOS))

report:        ## results/report.md com a tabela antes/depois
	python -m harness report

baseline:      ## grava baselines/<TAMANHO>/ a partir do último bench (revise o diff!)
	python -m harness baseline

compare:       ## falha se o plano do after ou o speedup regrediu contra a baseline
	python -m harness compare

custo-escrita: ## caso 06 com pgbench: TPS de INSERT com 0..6 índices
	python -m harness.custo_escrita

whatif:        ## HypoPG: o planejador usaria os índices do setup? (CASOS="02")
	python -m harness whatif $(if $(CASOS),-c $(CASOS))

test:          ## testes do harness (não precisam de banco)
	python -m unittest discover -s tests -q

lint:          ## ruff no harness
	ruff check harness tests
