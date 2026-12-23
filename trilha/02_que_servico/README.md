# Etapa 2 — Que serviço usar

> ⬅️ [README](../../README.md) · Notebook: `notebooks/02_que_servico.ipynb`

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 10 - Uso da Cloud](https://www.youtube.com/watch?v=jYb3bO_-6sA)
- [Cloud Computing  A Revolução da Infraestrutura como Serviço](https://www.youtube.com/shorts/4_xWeCiYYB0) — corte rápido
<!-- videos:fim -->

## A história

O próximo treino precisa de uma máquina que a Liga não tem. Na nuvem, você
aluga essa máquina — e há dois jeitos de pagar. Escolher errado custa caro.

## O que você vai fazer

Comparar o custo de dois cenários e recomendar um:

- **Sempre ligada** (reservada): mais barata por hora, mas paga 24 h por dia.
- **Sob demanda**: mais cara por hora, mas paga só as horas de treino.

As tarifas e as horas estão no notebook (fixas, para a conta dar igual para
todo mundo). Na célula **Sua vez**, você calcula os dois custos e a economia,
escolhe o cenário e escreve a sua justificativa. Com tudo preenchido, a célula
grava em `lab-entregas/custo.json`, no object storage.

## ✅ Como saber que deu certo

```bash
make conferir e=2
```

Fecha com **Etapa 2 conferida**: os dois custos e a economia batem com a conta,
a recomendação é o cenário mais barato e a sua justificativa está preenchida.

➡️ Depois, siga para [a etapa 3](../03_privacidade/README.md).
