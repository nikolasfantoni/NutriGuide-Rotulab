# 🐳 Guia de Deploy com Docker - NutriGuide (Entregável)

Este documento é uma versão sanitizada do guia de deploy, pronta para ser entregue: não contém referências a CI/CD pessoais nem segredos hardcoded.

## 📋 Índice
1. [Pré-requisitos](#pré-requisitos)
2. [Deploy Local (Teste)](#deploy-local-teste)
3. [Deploy em Servidor (Produção)](#deploy-em-servidor-produção)
4. [Comandos Úteis](#comandos-úteis)
5. [Troubleshooting](#troubleshooting)

---

## 🔧 Pré-requisitos

### Instalar Docker

Siga as instruções do sistema operacional para instalar Docker e Docker Compose.

---

## 🏠 Deploy Local (Teste)

Siga o mesmo processo do projeto original: construir e iniciar com `docker-compose up -d --build`.

---

## 🌐 Deploy em Servidor (Produção)

### 1️⃣ Preparar o Servidor

Conectar ao servidor via SSH, atualizar o sistema e instalar Docker + docker-compose.

### 2️⃣ Enviar Código para o Servidor

- Opção A: clonar o repositório público do cliente.
- Opção B: transferir um bundle (zip) e descompactar no servidor.

### 3️⃣ Configurar Variáveis de Ambiente

Crie um arquivo `.env` a partir de `.env.example` e preencha valores sensíveis no servidor (NUNCA comitar o arquivo `.env`):

```bash
# Criar arquivo .env a partir de exemplo
cp .env.example .env
# Editar .env com valores reais no servidor
```

### 4️⃣ Iniciar Aplicação

```bash
# Build e start
docker-compose up -d --build
```

### 5️⃣ Configurar Nginx (Reverse Proxy + HTTPS)

Configurar Nginx como proxy reverso e obter certificados com Let's Encrypt.

---

## 💾 Backup do Banco de Dados

Siga os procedimentos de backup já presentes no repositório (usar `docker exec` para sqlite backups).

---

## 🔐 Segurança e Segredos

- Todos os exemplos de senhas e chaves foram removidos desta cópia. Preencha valores sensíveis apenas no servidor e guarde-os em um gerenciador de segredos.
- Adicione `.env` ao `.gitignore` antes de commitar o projeto no repositório do cliente.

---

## Notas

Esta pasta `deliverable/` é uma cópia sanitizada para entrega; o projeto original permanece inalterado no repositório principal.
