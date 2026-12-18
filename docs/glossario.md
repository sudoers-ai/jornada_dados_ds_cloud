# 📖 Glossário

> ⬅️ [README](../README.md)

- **Object storage (armazenamento de objetos):** guarda arquivos (objetos) em
  baldes (buckets), identificados por uma chave (o caminho). Não é um disco nem um
  banco: você sobe e baixa objetos inteiros. É a base de dados da nuvem.
- **S3:** o serviço de object storage da Amazon. Virou o "idioma" padrão: muitos
  armazenamentos (como o **MinIO**, que roda aqui) falam a mesma API do S3.
- **MinIO:** um object storage compatível com S3 que roda na sua máquina, em
  container. Serve para aprender S3 sem conta na nuvem.
- **Balde (bucket):** o "diretório raiz" do object storage. Aqui: `liga-bruto`,
  `lab-trabalho`, `lab-modelos`, `lab-entregas`, `chamados`.
- **Endpoint:** o endereço do object storage. Aqui, `http://minio:9000` dentro do
  Docker; na AWS, seria o endereço do S3.
- **boto3:** a biblioteca Python da AWS. É com ela que o notebook fala com o S3
  (ou com o MinIO).
- **IaaS, PaaS, SaaS:** jeitos de usar a nuvem — da máquina crua (IaaS) ao serviço
  pronto (SaaS). O object storage é um serviço gerenciado.
- **Sob demanda × reservado:** pagar a máquina só pelas horas de uso (sob demanda)
  ou por um período fixo contínuo (reservado). A conta da etapa 2.
- **IAM / menor privilégio:** controle de quem pode fazer o quê. O **mínimo
  necessário** (menor privilégio) dá a cada um só o acesso de que precisa.
- **Criptografia em repouso e em trânsito:** proteger o dado guardado (repouso) e
  o dado trafegando pela rede (trânsito).
- **LGPD:** a lei brasileira de proteção de dados pessoais. Dado pessoal (nome,
  CPF, e-mail) não deve circular por onde não precisa — a etapa 3.
- **Implantar (deploy):** colocar o modelo para responder atrás de um endereço
  (uma API), em vez de rodar só no notebook.
