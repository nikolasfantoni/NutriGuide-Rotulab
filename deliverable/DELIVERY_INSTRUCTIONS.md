Entrega sem CI/CD pessoal

Objetivo: fornecer uma versão do projeto que qualquer usuário possa publicar em sua própria VPS (EC2, DigitalOcean, etc.) sem referência ao CI/CD do autor.

Passos recomendados para o receptor do entregável (resumo):

1. Criar instância EC2 (Ubuntu) e configurar Security Group abrindo portas 22, 80, 443, 8501.
2. Copiar sua chave pública SSH para `/home/ubuntu/.ssh/authorized_keys` (ou criar usuário `deploy`).
3. Instalar Docker e Docker Compose no servidor.
4. Transferir os arquivos da pasta `deliverable/` ou clonar o repositório do cliente.
5. Copiar `.env.example` para `.env` e preencher valores sensíveis no servidor.
6. Rodar `docker-compose up -d --build`.
7. Configurar Nginx e Certbot para HTTPS.

Sugestão de CI/CD genérico (opcional):
- Fornecer um template de workflow que o cliente pode ativar em seu próprio repositório e configurar secrets: `SSH_PRIVATE_KEY`, `SERVER_USER`, `SERVER_HOST`.
- Alternativa: usar runner self-hosted no VPS para evitar provedores externos.

Segurança:
- Rotacionar credenciais após configuração.
- Manter `.env` fora do controle de versão.

Um template genérico de CI/CD foi criado em `deliverable/ci_template.yml`. Ele usa SSH e `rsync` para enviar o código ao servidor e rodar `docker-compose up -d --build`.

O cliente precisa configurar os secrets GitHub:
- `SSH_PRIVATE_KEY`
- `SERVER_USER`
- `SERVER_HOST`
- `SERVER_PATH`
