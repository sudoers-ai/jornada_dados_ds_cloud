# Etapa 4 — Implantação básica

> ⬅️ [README](../../README.md) · Notebook: `notebooks/04_implantacao.ipynb`

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 09 - O que é um pipeline de Machine Learning](https://www.youtube.com/watch?v=7H4eg46n2qo)
<!-- videos:fim -->

## A história

O modelo não serve de nada preso no notebook. Ele precisa ficar **atrás de um
endereço**, para o sistema da Liga mandar pedidos e receber a nota de fraude.

## O que você vai fazer

1. Treinar o modelo de antifraude no dado sem pessoa (`lab-trabalho`, da etapa 3).
2. **Sua vez:** publicar o modelo treinado no object storage
   (`lab-modelos/modelo.pkl`). A célula vem só com o comentário.
3. A **API** (que já está no ar) lê o modelo de lá e passa a pontuar pedidos.
4. Conferir que a resposta da API é **igual à do notebook**.

Teste a API pelo navegador em `/docs`, ou pelo terminal com `make prever`.

> A API não guarda o modelo dentro dela: ela busca o artefato no object storage.
> Publicar uma versão nova é só subir outro `.pkl` e chamar `/recarregar`.

## ✅ Como saber que deu certo

```bash
make conferir e=4
```

Fecha com **Etapa 4 conferida**: o modelo está publicado, a API responde, e a
resposta dela é igual à do notebook até a 6ª casa.

➡️ Depois, siga para [a etapa 5](../05_a_escolha/README.md).
