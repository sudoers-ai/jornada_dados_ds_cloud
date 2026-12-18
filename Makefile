# ==========================================================================
# Liga Sudoers - Cloud para Data Science e IA - atalhos
#
#   make ajuda      lista tudo
#
# Todo `make` corresponde a comandos `docker` (veja docs/comandos.md).
#
# Dois atalhos acompanham a trilha inteira:
#   make status          onde eu parei?  (os servicos e o resumo de cada etapa)
#   make conferir e=N    fiz certo?      (uma etapa, item por item)
# ==========================================================================
.DEFAULT_GOAL := ajuda
SHELL := /bin/bash
DC    := docker compose
NO_JUPYTER := $(DC) exec -T jupyter
PY    := $(NO_JUPYTER) python -W ignore

# os containers rodam com o seu usuario (os notebooks salvos ficam seus)
export UID := $(shell id -u)
export GID := $(shell id -g)

$(shell [ -f .env ] || cp .env.example .env 2>/dev/null)
-include .env
export PORTA_JUPYTER PORTA_API PORTA_MINIO PORTA_MINIO_CONSOLE

# --- familia de imagens e momento dos dados (peca comum: nao editar liga.mk) ---
# Este curso le arquivos (nao tem banco): o "banco" do liga.mk e o servico de
# uso unico liga-dados, que regera dados/ no restaurar-momento; e o momento
# instalado vem do arquivo dados/MOMENTO.json.
LIGA_SERVICO_BANCO := liga-dados
LIGA_CMD_MOMENTO    = sed -n 's/.*"momento"[^"]*"\([^"]*\)".*/\1/p' dados/MOMENTO.json 2>/dev/null
include liga.mk

.PHONY: guarda-apagar ajuda verificar subir carregar status enderecos derruba limpar logs consertar diagnostico \
        conferir progresso gabarito prever notebooks rodar testar-trilha testar-docs \
        cenario dica cenarios testar-cenarios testar-sem-solucao testar-com-solucao

ajuda:  ## mostra esta ajuda
	@echo ""
	@echo "  Liga Sudoers - Cloud para Data Science e IA"
	@echo "  ---------------------------------------------------------------"
	@grep -hE '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[1m%-16s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  Etapas do make conferir e=N: 0 ambiente, 1 dados no storage, 2 que servico,"
	@echo "  3 privacidade, 4 implantacao, 5 a escolha"
	@echo "  Chamados do dia a dia (depois da trilha): make cenarios"
	@echo ""

# ---------------------------------------------------------------- ambiente
verificar:   ## confere Docker, portas e memoria ANTES de subir
	@bash scripts/verificar.sh

subir: .liga.lock liga-aviso  ## sobe o object storage, o JupyterLab e a API; carrega na primeira vez
	$(DC) up -d minio jupyter api
	@echo "aguardando os containers ficarem prontos..."
	@bash scripts/esperar.sh
	@$(NO_JUPYTER) bash carga/carregar.sh
	@$(MAKE) --no-print-directory enderecos
	@echo "  Primeira vez? Continue em trilha/01_dados_no_storage/README.md"
	@echo "  Voltando?     make status mostra onde voce parou"
	@echo ""

carregar:    ## cria os baldes e gera os dados (args=--limpar esvazia e refaz)
	@bash scripts/esperar.sh
	@$(NO_JUPYTER) bash carga/carregar.sh $(args)

status:      ## onde eu parei? os servicos e o que ja foi feito em cada etapa
	@bash scripts/status.sh

enderecos:   ## mostra os enderecos para abrir no navegador
	@echo ""
	@echo "  JupyterLab              http://localhost:$${PORTA_JUPYTER:-9181}"
	@echo "  API do modelo           http://localhost:$${PORTA_API:-9182}/docs"
	@echo "  object storage console  http://localhost:$${PORTA_MINIO_CONSOLE:-9192}  (usuario sudoers / senha sudoers-liga-123)"
	@echo ""

derruba:     ## para os containers (MANTEM os dados e o seu trabalho)
	$(DC) down

limpar:      ## para tudo e APAGA o object storage (os notebooks continuam na pasta)
	@SIM=$(SIM) bash scripts/limpar.sh

logs:        ## segue os logs de um servico (make logs s=api)
	$(DC) logs -f $(s)

consertar:   ## recria os containers (NAO apaga os dados)
	$(DC) up -d --force-recreate minio jupyter api
	@bash scripts/esperar.sh

diagnostico: ## junta tudo que o instrutor precisa para te ajudar
	@bash scripts/diagnostico.sh

# ---------------------------------------------------------------- provas
conferir:    ## fiz certo? uma etapa (e=3) ou um chamado (c=j1)
	@if [ -n "$(c)" ]; then \
	   bash scripts/cenario.sh conferir "$(c)"; \
	 else \
	   bash scripts/conferir.sh "$(e)"; \
	 fi

progresso:   ## o seu placar: o que ja esta pronto na trilha
	@bash scripts/esperar.sh
	@$(PY) -m liga.progresso

gabarito:    ## executa por voce o notebook de uma etapa (make gabarito e=4)
	@test -n "$(e)" || (echo "uso: make gabarito e=<numero da etapa>" && exit 1)
	@bash scripts/esperar.sh
	@$(PY) -m liga.gabarito $(e)

prever:      ## manda um pedido de exemplo para a API (etapa 4)
	@curl -s -X POST http://localhost:$${PORTA_API:-9182}/prever \
	  -H 'Content-Type: application/json' -d @api/pedido_exemplo.json; echo

rodar:       ## roda um arquivo .py no container, como no notebook (make rodar f=chamados/j1.py)
	@test -n "$(f)" || (echo "uso: make rodar f=chamados/j1.py" && exit 1)
	@bash scripts/esperar.sh
	@$(PY) -c "import runpy, sys; sys.argv = ['$(f)']; runpy.run_path('$(f)', run_name='__main__')"

# -------------------------------------------------------------- manutencao
notebooks:   ## (manutencao) gera notebooks/*.ipynb a partir de scripts/notebooks/*.txt
	@$(NO_JUPYTER) python scripts/gerar_notebooks.py

testar-trilha: ## (manutencao) executa todos os notebooks, em ordem, e confere
	@$(PY) tests/testar_trilha.py $(args)

testar-docs: ## (manutencao) sentinela da familia + links, comandos make e arquivos citados
	@python3 checar_familia.py .
	@python3 tests/conferir_docs.py
	@$(MAKE) --no-print-directory conferir-videos

# ---------------------------------------------------------- chamados do dia a dia
cenario:     ## abre um chamado do dia a dia (make cenario c=j1); c=0 desfaz os abertos
	@test -n "$(c)" || (echo "uso: make cenario c=j1   (c=0 desfaz os abertos; a lista: make cenarios)" && exit 1)
	@bash scripts/cenario.sh abrir "$(c)"

dica:        ## a proxima dica de um chamado (make dica c=j1)
	@test -n "$(c)" || (echo "uso: make dica c=j1" && exit 1)
	@bash scripts/cenario.sh dica "$(c)"

cenarios:    ## os chamados do dia a dia: abertos, resolvidos e as dicas vistas
	@bash scripts/cenario.sh listar

testar-cenarios: ## (manutencao) abre, reprova e desfaz cada chamado; s=PASTA testa tambem as solucoes
	@bash scripts/esperar.sh
	@rm -rf saida/solucoes; if [ -n "$(s)" ]; then mkdir -p saida && cp -r "$(s)" saida/solucoes; fi
	@$(NO_JUPYTER) python -W ignore tests/testar_cenarios.py $(if $(s),--solucoes saida/solucoes); r=$$?; rm -rf saida/solucoes; exit $$r

# -------------------------------------------------------- provas (publico/privado)
# Guarda: a prova publica apaga e refaz o seu trabalho (chamados/) para testar do zero.
# So roda no CI (CI=true) ou com SIM=1; sem isso explica e sai sem apagar nada.
guarda-apagar:
	@if [ "$${CI:-}" = "true" ] || [ "$(SIM)" = "1" ]; then exit 0; fi; \
	  echo "Esta prova apaga e refaz chamados/."; \
	  echo "Nada foi apagado. Rode só numa cópia de teste, com SIM=1 (make testar-sem-solucao SIM=1)."; \
	  exit 1

testar-sem-solucao: guarda-apagar subir ## (prova publica) etapas e chamados reprovam sem nada feito + docs
	@bash scripts/esperar.sh
	@$(PY) tests/testar_sem_solucao.py
	@$(MAKE) --no-print-directory testar-cenarios
	@$(MAKE) --no-print-directory testar-docs

testar-com-solucao: subir ## (prova privada) aplica SOLUCOES=<pasta>: solucoes aprovam, erradas reprovam
	@test -n "$(SOLUCOES)" || (echo "uso: make testar-com-solucao SOLUCOES=<pasta das solucoes>" && exit 1)
	@test -d "$(SOLUCOES)" || { echo "A pasta de soluções não existe: $(SOLUCOES)"; exit 1; }
	@$(MAKE) --no-print-directory testar-trilha
	@$(MAKE) --no-print-directory testar-cenarios s=$(SOLUCOES)
	@$(MAKE) --no-print-directory testar-docs
