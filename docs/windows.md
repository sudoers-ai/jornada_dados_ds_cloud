# 🪟 Preparando o Windows (WSL2 + Docker Desktop + make)

> ⬅️ [README](../README.md)

A maioria da turma está no Windows. Faça isto **uma vez** (uns 20 minutos). Todos
os comandos da trilha são digitados no terminal do **Ubuntu (WSL)**, nunca no
PowerShell.

## 1. Instale o WSL2

No **PowerShell como administrador**:

```powershell
wsl --install
```

Reinicie o computador quando ele pedir. Abra o **Ubuntu** pelo menu Iniciar e crie
um usuário e senha do Linux.

## 2. Instale o Docker Desktop

Baixe em https://www.docker.com/products/docker-desktop/ e instale. Em
**Settings > Resources > WSL Integration**, ligue a integração com o Ubuntu.
Deixe o Docker Desktop aberto enquanto estuda.

## 3. Instale o `make` no Ubuntu

No terminal do **Ubuntu**:

```bash
sudo apt update && sudo apt install make
```

## 4. Baixe o repositório (dentro do Ubuntu)

Guarde o projeto no disco do Linux (`~`), não em `/mnt/c`: é muito mais rápido.

Digite uma linha de cada vez:

```bash
mkdir -p ~/jornada
cd ~/jornada
git clone https://github.com/sudoers-ai/jornada_dados_ds_cloud.git
cd jornada_dados_ds_cloud
```

É a mesma pasta do botão **Instalar**, então a Jornada reconhece a cópia. Se ela já estiver aberta, recarregue a página.

## 5. Siga a partir do passo 3 do README

Volte ao [README](../README.md#3-confira-o-terreno) e continue de **Confira o
terreno** (`make verificar`). O JupyterLab e a API você abre no navegador do
próprio Windows (http://localhost:9181 e http://localhost:9182/docs).
