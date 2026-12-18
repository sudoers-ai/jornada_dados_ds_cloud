# -*- coding: utf-8 -*-
"""s3: a chave de acesso ao object storage ficou escrita no codigo, em varios arquivos de codigo/."""
from liga import nuvem
from liga.cenarios import Recusa

PREFIXO = "codigo/"
# credenciais SINTETICAS (de exemplo; nao abrem nada de verdade)
CHAVE = "AKIA" + "EXEMPLOLIGA0000"
SEGREDO = "s3cr3t0" + "-sintetico-NAO-USAR-exemplo"

SCRIPT = "codigo/carrega_dados.py"
CONFIG = "codigo/config.ini"
NOTEBOOK = "codigo/notebook_trecho.txt"
LEIAME = "codigo/README.txt"

# arquivo -> um marcador do conteudo que tem que continuar depois da correcao
COM_CHAVE = {
    SCRIPT: "def carregar(",
    CONFIG: "[armazenamento]",
    NOTEBOOK: "boto3.client",
}

_SCRIPT = '''import boto3


def carregar(bucket, chave):
    cliente = boto3.client(
        "s3",
        endpoint_url="http://minio:9000",
        aws_access_key_id="%s",
        aws_secret_access_key="%s",
    )
    return cliente.get_object(Bucket=bucket, Key=chave)
''' % (CHAVE, SEGREDO)

_CONFIG = '''[armazenamento]
endpoint = http://minio:9000
access_key_id = %s
secret_access_key = %s
''' % (CHAVE, SEGREDO)

_NOTEBOOK = '''# celula do notebook de exploracao
cliente = boto3.client(
    "s3",
    aws_access_key_id="%s",
    aws_secret_access_key="%s",
)
''' % (CHAVE, SEGREDO)

_LEIAME = '''Scripts de acesso ao object storage.
Nao escreva credencial aqui: use as variaveis de ambiente
AWS_ACCESS_KEY_ID e AWS_SECRET_ACCESS_KEY.
'''


def abrir():
    nuvem.criar_buckets()
    nuvem.escrever_bytes(nuvem.CHAMADOS, SCRIPT, _SCRIPT.encode("utf-8"))
    nuvem.escrever_bytes(nuvem.CHAMADOS, CONFIG, _CONFIG.encode("utf-8"))
    nuvem.escrever_bytes(nuvem.CHAMADOS, NOTEBOOK, _NOTEBOOK.encode("utf-8"))
    nuvem.escrever_bytes(nuvem.CHAMADOS, LEIAME, _LEIAME.encode("utf-8"))


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def _ler(k):
    return nuvem.ler_bytes(nuvem.CHAMADOS, k).decode("utf-8", "ignore")


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, LEIAME):
        raise Recusa("a pasta codigo/ sumiu do balde chamados: abra o chamado de novo (make cenario c=s3)")
    for k, marcador in COM_CHAVE.items():
        if not nuvem.existe(nuvem.CHAMADOS, k):
            r.append((False, "%s sumiu: o resto do arquivo tinha que continuar" % k))
            continue
        texto = _ler(k)
        if CHAVE in texto or SEGREDO in texto:
            r.append((False, "%s ainda tem a chave escrita: esconder/comentar não conta, troque pela "
                             "variável de ambiente" % k))
        elif "AWS_SECRET_ACCESS_KEY" not in texto:
            r.append((False, "%s não aponta para a variável de ambiente: tirou a chave mas não deixou "
                             "de onde ler a credencial" % k))
        elif marcador not in texto:
            r.append((False, "%s perdeu o resto do conteúdo (esperado o trecho '%s')" % (k, marcador)))
        else:
            r.append((True, "%s: sem chave escrita, lendo da variável de ambiente, resto intacto" % k))
    # a prova: varrer TODO o codigo/ atras de qualquer copia da chave
    vazou = []
    chaves = nuvem.listar(nuvem.CHAMADOS, PREFIXO)
    for k in chaves:
        texto = _ler(k)
        if CHAVE in texto or SEGREDO in texto:
            vazou.append(k)
    if vazou:
        r.append((False, "a varredura ainda acha a chave em: %s" % ", ".join(sorted(vazou))))
    else:
        r.append((True, "varri os %d objetos de codigo/: nenhuma cópia da chave sobrou" % len(chaves)))
    return r
