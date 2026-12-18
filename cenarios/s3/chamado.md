# Vazou a chave de acesso dentro do código

**De:** Igor, segurança da informação da Liga

> Num pente-fino achamos a **chave de acesso do object storage escrita no meio
> do código** que está no balde `chamados`, sob `codigo/` — e em mais de um
> arquivo, em formatos diferentes (um script, um arquivo de configuração e um
> trecho de notebook). Credencial não pode ficar escrita no código: tem que vir
> de uma **variável de ambiente**. Preciso que você **ache todas as cópias,
> troque o valor pela referência à variável de ambiente** (`AWS_ACCESS_KEY_ID`
> e `AWS_SECRET_ACCESS_KEY`) e me prove que não sobrou nenhuma chave escrita —
> sem quebrar o resto do arquivo. O como é com você.

**Está resolvido quando:** nenhum objeto sob `codigo/` (balde `chamados`) tem a
chave escrita, cada arquivo que tinha a chave agora aponta para a variável de
ambiente (`AWS_SECRET_ACCESS_KEY`), e o resto de cada arquivo continua lá.

> Escreva a sua solução em `chamados/s3.py` e rode com `make rodar f=chamados/s3.py`.
> As chaves aqui são **sintéticas** (de exemplo), não abrem nada de verdade.
