# Domain Service API 🚀

Microsserviço responsável pelo gerenciamento de Domínios e Budgets.
Projeto desenvolvido como task de onboarding - Estágio GenAI.

## 🛠 Tech Stack
- **Linguagem:** Python 3.9
- **Framework:** FastAPI + Pydantic
- **Banco de Dados:** DynamoDB Local
- **Infraestrutura:** Docker & Docker Compose

---

## 🚀 Como Rodar

**Pré-requisito:** Ter o Docker instalado e rodando.

1. Na raiz do projeto, suba a aplicação e o banco:

    docker-compose up --build -d

2. Verifique se os containers (App + DynamoDB) estão de pé:

    docker ps

---

## 📚 Documentação & Testes (Swagger)

A API possui documentação automática interativa.
Acesse no seu navegador para testar os endpoints visualmente:

👉 **http://localhost:8000/docs**

---

## 🧪 Teste Rápido via Terminal

**1. Criar um novo Domínio:**

    curl -X POST "http://localhost:8000/domain" \
         -H "Content-Type: application/json" \
         -d '{"id": "logi", "name": "Logistica", "budget": 10000}'

**2. Consultar o Domínio criado:**

    curl -X GET "http://localhost:8000/domain/logi"

**3. Atualizar o Budget:**

    curl -X PATCH "http://localhost:8000/domain/logi/budget/50000"