# ☁️ Liga Sudoers — Cloud para Data Science e IA

<!-- JORNADA_NOME: pendente -->

> Parte da **Jornada de Dados**. Depois de treinar o antifraude no
> [`jornada_dados_ml`](https://github.com/sudoers-ai/jornada_dados_ml), aqui ele
> sai da sua máquina: os dados vão para o **object storage**, o ambiente vira
> **container** e o modelo passa a responder **atrás de um endereço**.
>
> Este repositório é **autocontido**: não depende de nenhum outro, nem de conta,
> cartão ou nuvem de verdade. Você só precisa de Docker e `make`.

Bem-vindo ao módulo **Cloud** do Mapa do Cientista de Dados. A história é simples:
o modelo do cientista da Liga **só roda no notebook dele**, e o próximo treino
precisa de uma máquina que a Liga não tem. Esta disciplina é sobre levar o
trabalho para a nuvem — sem depender de nenhuma máquina em particular.

---

## 🎯 O que você vai aprender

Não é "como treinar um modelo" (o modelo aqui é simples e fixo). É **como tirar
o trabalho da sua máquina e colocá-lo na nuvem**, com as decisões que vêm junto:

| Conceito | A pergunta que ele responde |
|---|---|
| **Object storage (S3)** | "Onde o dado mora, para rodar em qualquer máquina?" |
| **Custo na nuvem** | "Máquina ligada o tempo todo ou sob demanda?" |
| **Privacidade (LGPD)** | "O dado pessoal precisa estar no ambiente de análise?" |
| **Implantação** | "Como o modelo responde atrás de um endereço?" |
| **Arquitetura** | "Que plano atende custo, desempenho e segurança?" |

> O armazenamento aqui é o **MinIO**, mas o código é o mesmo do **Amazon S3**: a
> biblioteca `boto3`, um endereço, uma chave e um segredo. Trocar o MinIO por um
> balde de verdade na AWS seria trocar só essas quatro coisas.

---

## 🧭 Como a disciplina funciona

1. **Cada etapa é um notebook guiado** no JupyterLab (Python + boto3). Você roda
   célula por célula.
2. **Toda etapa termina com uma prova.** `make conferir e=N` olha o **estado** do
   ambiente — os objetos nos baldes do object storage e a resposta da API — e diz,
   item por item, se a etapa está completa.
3. **Dois comandos dizem onde você está.** `make status` mostra o resumo de cada
   etapa e qual é a próxima; `make conferir e=N` confere a etapa `N`.
4. **Travou?** Toda etapa tem gabarito: `make gabarito e=N` executa o notebook por
   você e deixa o ambiente no ponto.

---

## ✅ Pré-requisitos

* [ ] **Docker** e **Docker Compose v2**
* [ ] **`make`** — todos os comandos da trilha começam com ele
* [ ] ~4 GB de RAM livres e ~6 GB de disco (as ferramentas da Jornada já vêm prontas na imagem)
* [ ] Um navegador (o JupyterLab abre nele)

> **Você não precisa instalar Python, Jupyter, MinIO nem conta de nuvem.** Tudo
> roda dentro de containers, na sua máquina.

### 🪟 Estou no Windows (a maioria da turma)

Siga primeiro o guia **[Preparando o Windows](./docs/windows.md)** (WSL2, Docker
Desktop e `make`). Depois, continue do passo [3. Confira o terreno](#3-confira-o-terreno).

> ⚠️ No Windows, **todos os comandos da trilha são digitados no terminal do Ubuntu
> (WSL)**, nunca no PowerShell. O JupyterLab você abre no navegador do Windows.

### 🐧 Estou no Linux ou no Mac

Além do Docker, falta só o `make`:

| Sistema | Como instalar |
|---|---|
| Ubuntu / Debian | `sudo apt update && sudo apt install make` |
| Fedora | `sudo dnf install make` |
| Mac | `xcode-select --install` |

---

## ▶️ Começando em 5 minutos

### 1. Baixe o repositório

```bash
cd ~
git clone https://github.com/sudoers-ai/jornada_dados_ds_cloud.git
cd jornada_dados_ds_cloud
```

### 2. Confira se você tem o `make`

```bash
make --version
```

### 3. Confira o terreno

```bash
make verificar
```

Ele confere o Docker, as portas (9181, 9182, 9191 e 9192) e a memória.

### 4. Instale as ferramentas e suba o ambiente

```bash
make instalar
```

```bash
make subir
```

`make instalar` baixa as ferramentas prontas da Jornada (só na primeira vez;
depois ficam guardadas no seu computador). `make subir` sobe o object storage,
o JupyterLab e a API, cria os baldes e gera os dados da Liga na sua máquina. No
fim, mostra os endereços.

> Se um dia aparecer "há versão nova", é porque a Jornada melhorou as
> ferramentas. Enquanto você estiver no meio de um chamado, nada muda. Quando
> quiser atualizar, feche os chamados abertos e rode `make atualizar`.

### 5. Abra o JupyterLab

No navegador: **http://localhost:9181**. Abre na pasta `notebooks`, com os cinco
notebooks da trilha. Não pede senha.

### 6. Veja onde você está

```bash
make status
```

### 7. Confira a etapa

```bash
make conferir e=0
```

A etapa 0 é o ambiente: os três serviços prontos, os baldes criados, os dados
gerados, a API e o JupyterLab respondendo, e os cinco notebooks na pasta.

---

## 🗺️ A trilha

Cada etapa tem um **roteiro** (README da pasta `trilha/`) e um **notebook** (pasta
`notebooks/`). Leia o roteiro, depois abra o notebook. Siga na ordem.

| # | Etapa | Notebook | A prova |
|---|---|---|---|
| 1 | [O notebook fora da máquina](./trilha/01_dados_no_storage/README.md) | `01_dados_no_storage` | os dados no object storage |
| 2 | [Que serviço usar](./trilha/02_que_servico/README.md) | `02_que_servico` | a conta dos dois cenários |
| 3 | [Privacidade](./trilha/03_privacidade/README.md) | `03_privacidade` | nenhum dado pessoal no balde de análise |
| 4 | [Implantação básica](./trilha/04_implantacao/README.md) | `04_implantacao` | a resposta da API é igual à do notebook |
| 5 | [A escolha](./trilha/05_a_escolha/README.md) | `05_a_escolha` | o plano com custo, desempenho e segurança |

Tempo estimado: de 4 a 6 horas. O ambiente guarda o seu progresso entre uma aula
e outra. Toda etapa termina com `make conferir e=N`, e `make status` mostra a
qualquer momento onde você está.

---

## 🧭 Onde eu parei? Fiz certo?

```bash
make status          # onde eu parei? os serviços e o resumo de cada etapa
make conferir e=4    # fiz certo?      uma etapa (aqui, a 4), item por item
```

Os dois olham o **estado** do ambiente (os objetos nos baldes, a API), e não o
que você digitou. E não mexem no seu trabalho.

| Símbolo | Quer dizer |
|---|---|
| ✅ | Está feito e está certo |
| ❌ | Falta fazer, ou ficou diferente do esperado (o texto diz o que resolve) |

---

## 🚨 Chamados do dia a dia

Depois da trilha, vem o trabalho de verdade: alguém da Liga abre um chamado, e o
problema aparece **no seu ambiente**. São 9 chamados em três níveis: 🟢 Júnior
(`j1` a `j3`), 🟡 Pleno (`p1` a `p3`) e 🔴 Sênior (`s1` a `s3`).

| Comando | O que faz |
|---|---|
| `make cenarios` | lista os chamados: abertos, resolvidos e as dicas vistas |
| `make cenario c=j1` | abre o chamado `j1`: cria o problema e mostra o pedido |
| `make dica c=j1` | a próxima dica (são 3: onde olhar, o que está errado, como resolver) |
| `make conferir c=j1` | resolveu? sem estragar o resto? |
| `make cenario c=0` | desfaz os chamados abertos (os seus arquivos ficam) |

No Júnior e no Pleno, o chamado traz um script (ex.: `chamados/p1.py`) que você
corrige e roda com `make rodar f=chamados/p1.py`; no Sênior, você escreve a
solução do zero (o chamado diz o nome do arquivo). O problema vive no balde
`chamados` do object storage: nem o `make gabarito` nem o `make carregar` fecham
um chamado. Comece pelo Júnior e suba de nível.


> Quem é da Liga Sudoers (Os escolhidos) abre os chamados pela **Jornada**, na
> tela **Meu trabalho**, com relógio e 🪙 tokens de conhecimento da Jornada.

Para quem mantém o repositório: [como os chamados são feitos](./cenarios/README.md).

---

## 🚪 O que subiu

| Serviço | Endereço | Para quê |
|---|---|---|
| **JupyterLab** | http://localhost:9181 | onde você trabalha |
| **API do modelo** | http://localhost:9182/docs | o modelo atrás de um endereço (etapa 4) |
| **Object storage (console)** | http://localhost:9192 | ver os baldes pelo navegador (usuário `sudoers`, senha `sudoers-liga-123`) |
| **Object storage (S3)** | `localhost:9191` | o endpoint S3, para `boto3`, `aws` ou outro cliente |

Os baldes da disciplina:

| Balde | O que tem | Quem escreve |
|---|---|---|
| `liga-bruto` | o dado cru, ainda com dado pessoal | você, na etapa 1 |
| `lab-trabalho` | o dado de análise, sem dado pessoal | você, na etapa 3 |
| `lab-modelos` | o modelo treinado, que a API serve | você, na etapa 4 |
| `lab-entregas` | as entregas de decisão (custo, plano) | você, nas etapas 2 e 5 |
| `chamados` | os chamados do dia a dia | os cenários |

---

## 📺 Recursos complementares

Vídeos do canal da Sudoers que explicam a base do que esta disciplina põe em
prática. São opcionais.

**Antes de começar**
- [Falando sobre Cloud](https://www.youtube.com/watch?v=KUecjxoa4AQ&list=PLD3-a_5KsN3k7ZFM6GK-Ju7lf4grBcLtI) (14 min) — o que é computação em nuvem
- [Metodologia CRISP-DM](https://www.youtube.com/watch?v=lYmb30gK3DU&list=PLG3GQy8QFLFg) (29 min) — onde a nuvem entra num projeto de dados

**Antes da etapa 1 — o notebook fora da máquina**
- [Data Lake](https://www.youtube.com/watch?v=QnKoXtrKfgs&list=PLD3-a_5KsN3k7ZFM6GK-Ju7lf4grBcLtI) (11 min) — por que o dado sai da máquina e vai para o armazenamento
- [Zonas do Data Lake](https://www.youtube.com/watch?v=LepiBOeFaIk&list=PLD3-a_5KsN3k7ZFM6GK-Ju7lf4grBcLtI) (24 min) — como organizar os baldes (cru, trabalho, entregas)

**Antes da etapa 2 — que serviço usar**
- [Uso da Cloud](https://www.youtube.com/watch?v=jYb3bO_-6sA&list=PLD3-a_5KsN3kBwoeBT78q1ZyARwtwhjwT) (3 min) — como a nuvem entra no dia a dia do time

**Antes da etapa 3 — privacidade**
- [Governança de Dados](https://www.youtube.com/watch?v=SaSXiymcBUE&list=PLD3-a_5KsN3kBwoeBT78q1ZyARwtwhjwT) (7 min) — quem pode ver o quê, e por quê

**Antes da etapa 4 — implantação**
- [O que é um pipeline de Machine Learning](https://www.youtube.com/watch?v=7H4eg46n2qo&list=PLG3GQy8QFLFg) (6 min) — do treino ao modelo que responde

> A etapa 5 (a escolha) não tem vídeo próprio no canal: siga pelo roteiro.

Deixe seu like e comentário nos vídeos do YouTube, isso ajuda e incentiva nosso trabalho.

---

## 📚 Material de apoio

* [🪟 Preparando o Windows](./docs/windows.md) — WSL2, Docker Desktop e `make`
* [📖 Glossário](./docs/glossario.md) — object storage, S3, IAM, LGPD... em português claro
* [✅ Checklist do aluno](./docs/checklist.md) — para marcar o que já fez
* [❓ FAQ](./docs/faq.md) — erros comuns e como resolver
* [⌨️ Comandos](./docs/comandos.md) — todo `make` e o que ele faz
* [🔗 Integração com os outros repositórios](./integracao/README.md) — **opcional**

---

## 🧰 Comandos do dia a dia

```bash
make ajuda          # lista todos os comandos
make status         # onde eu parei?
make conferir e=3   # fiz certo? confere a etapa 3, item por item
make progresso      # o seu placar
make prever         # manda um pedido de exemplo para a API
make cenarios       # os chamados do dia a dia (depois da trilha)
make derruba        # para tudo, MANTENDO o seu trabalho (use ao fim da aula)
make subir          # volta de onde parou
make diagnostico    # relatório completo para mandar ao instrutor
```

---

## 🤝 Contribuição

Contribuições são bem-vindas! Abra uma *issue* ou envie um *pull request*.

## 📜 Licença

Este projeto está licenciado sob a **Licença SUDOERS**.

---

# ➡️ Comece em [trilha/01_dados_no_storage/README.md](./trilha/01_dados_no_storage/README.md)
