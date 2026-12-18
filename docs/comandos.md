# ⌨️ Comandos

> ⬅️ [README](../README.md)

Todo `make` corresponde a comandos `docker`. Rode `make ajuda` para a lista viva.

## Ambiente
| Comando | O que faz |
|---|---|
| `make verificar` | confere Docker, portas e memória antes de subir |
| `make subir` | sobe o object storage, o JupyterLab e a API; carrega na primeira vez |
| `make carregar` | cria os baldes e gera os dados (`args=--limpar` esvazia e refaz) |
| `make status` | onde eu parei? os serviços e o resumo de cada etapa |
| `make enderecos` | mostra os endereços para abrir no navegador |
| `make derruba` | para os containers (mantém os dados) |
| `make limpar` | apaga o object storage deste projeto |
| `make logs s=api` | segue os logs de um serviço |
| `make consertar` | recria os containers (não apaga os dados) |
| `make diagnostico` | junta tudo que o instrutor precisa |

## Provas
| Comando | O que faz |
|---|---|
| `make conferir e=N` | confere a etapa N (0 a 5), item por item |
| `make conferir c=j1` | confere um chamado |
| `make progresso` | o seu placar na trilha |
| `make gabarito e=N` | executa o notebook da etapa N por você |
| `make prever` | manda um pedido de exemplo para a API |
| `make rodar f=chamados/j1.py` | roda um arquivo .py no container |

## Chamados do dia a dia
| Comando | O que faz |
|---|---|
| `make cenarios` | lista os chamados |
| `make cenario c=j1` | abre o chamado j1 |
| `make dica c=j1` | a próxima dica |
| `make cenario c=0` | desfaz os chamados abertos |

## Manutenção
| Comando | O que faz |
|---|---|
| `make notebooks` | gera os notebooks a partir de `scripts/notebooks/` |
| `make testar-trilha` | executa todos os notebooks e confere |
| `make testar-docs` | confere links, comandos e arquivos citados |
| `make testar-cenarios` | abre, reprova e desfaz cada chamado |
