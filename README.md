# Docker e Docker Compose

## O que é Docker?

Docker é uma plataforma que permite criar, distribuir e executar aplicações dentro de containers. Um container é um ambiente isolado que contém tudo o que uma aplicação precisa para funcionar, incluindo bibliotecas, dependências, configurações e arquivos necessários.

Antes do Docker, era muito comum encontrar problemas em que uma aplicação funcionava corretamente no computador do desenvolvedor, mas apresentava erros ao ser executada em outro ambiente. Esse problema ficou conhecido pela frase "funciona na minha máquina". O Docker ajuda a resolver essa situação porque garante que a aplicação seja executada da mesma forma em qualquer ambiente que possua o Docker instalado.

Os containers são mais leves do que máquinas virtuais, pois compartilham o mesmo sistema operacional do host, consumindo menos recursos e iniciando muito mais rapidamente.

## Imagem vs Container

Embora sejam conceitos relacionados, imagem e container não são a mesma coisa.

A imagem (Image) é um modelo pronto que contém tudo o que a aplicação precisa para ser executada. Ela pode ser comparada a uma receita de bolo, que descreve todos os ingredientes e passos necessários.

Já o container é a execução prática dessa imagem. Utilizando a mesma analogia, o container seria o bolo já pronto. A partir de uma única imagem, é possível criar diversos containers independentes.

As imagens normalmente são armazenadas em repositórios como o Docker Hub, permitindo que sejam compartilhadas entre desenvolvedores e equipes.

## O que é um Dockerfile?

O Dockerfile é um arquivo de configuração utilizado para criar imagens Docker de forma automatizada. Nele são definidas todas as instruções necessárias para montar o ambiente da aplicação.

Por meio do Dockerfile, podemos especificar a imagem base, copiar arquivos do projeto, instalar dependências, configurar variáveis de ambiente e definir o comando que será executado quando o container iniciar.

Exemplo simples de Dockerfile:

```dockerfile
FROM node:20

WORKDIR /app

COPY . .

RUN npm install

CMD ["npm", "start"]
```

Nesse exemplo, estamos utilizando uma imagem do Node.js, copiando os arquivos do projeto, instalando as dependências e iniciando a aplicação.

## O que é Docker Compose?

Docker Compose é uma ferramenta utilizada para definir e gerenciar aplicações compostas por múltiplos containers.

Em muitos projetos modernos, não existe apenas uma aplicação. É comum haver um backend, um banco de dados, um cache e outros serviços funcionando juntos. Configurar e iniciar cada container manualmente pode ser trabalhoso.

O Docker Compose resolve esse problema permitindo que toda a infraestrutura seja definida em um único arquivo chamado `docker-compose.yml`. Dessa forma, todos os serviços podem ser iniciados com apenas um comando.

Além de simplificar a configuração, o Docker Compose facilita a comunicação entre containers e torna o ambiente de desenvolvimento mais organizado e reproduzível.

Exemplo básico:

```yaml
services:
  app:
    build: .
    ports:
      - "3000:3000"

  database:
    image: mysql:8
    environment:
      MYSQL_ROOT_PASSWORD: senha123
```

Nesse exemplo, temos uma aplicação e um banco de dados sendo executados juntos.

## Exemplo Prático

Quando executamos o comando `docker compose up`, o Docker Compose lê o arquivo `docker-compose.yml` e identifica todos os serviços definidos.

Em seguida, ele verifica se as imagens necessárias já existem localmente. Caso não existam, realiza o download ou cria as imagens utilizando os Dockerfiles configurados.

Após isso, os containers são criados e iniciados automaticamente. Também são configuradas as redes de comunicação, portas, volumes e variáveis de ambiente definidas no arquivo.

Na prática, um único comando consegue subir toda a infraestrutura necessária para o funcionamento do projeto. Isso facilita muito o trabalho das equipes de desenvolvimento, pois todos utilizam exatamente o mesmo ambiente, reduzindo problemas de compatibilidade e configuração.

Atualmente, Docker e Docker Compose são ferramentas amplamente utilizadas no desenvolvimento de software, principalmente em aplicações web, microsserviços, integração contínua (CI/CD) e ambientes de testes. Elas ajudam a aumentar a produtividade, simplificar a implantação de aplicações e garantir maior consistência entre os diferentes ambientes de desenvolvimento, homologação e produção.

## Referências

* Documentação Oficial do Docker: https://docs.docker.com/
* Docker Hub: https://hub.docker.com/
* Documentação Oficial do Docker Compose: https://docs.docker.com/compose/
