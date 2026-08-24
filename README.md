# Python Ledger (Hexagonal Architecture & CQRS)

Este é um microsserviço de **Ledger Financeiro** (Livro-Razão) assíncrono e de alta integridade desenvolvido em Python utilizando **FastAPI**, **SQLAlchemy** e **PostgreSQL**. A arquitetura deste projeto é fortemente baseada nos princípios de **Arquitetura Hexagonal (Ports & Adapters)** e **CQRS**, portando os conceitos sólidos do projeto original em Rust.

---

## 🏛️ Desenho Arquitetural

Este projeto segue uma divisão estrita de responsabilidades para manter o core das regras de negócio (Domínio) 100% isolado de tecnologias externas (como frameworks web, drivers de banco de dados ou ORMs).

```mermaid
graph TD
    subgraph Presentation Layer [Portas de Entrada / Presentation]
        A[FastAPI Controllers] -->|DTOs| B[Application Ports]
    end

    subgraph Core Domain & Application [O Hexágono]
        B --> C[Use Cases - Commands]
        B --> D[Queries - Read]
        C --> E[Domain Entities & Value Objects]
        D --> E
    end

    subgraph Infrastructure Layer [Portas de Saída / Infrastructure]
        C -->|Port Contracts| F[PostgresLedgerRepo Adapter]
        D -->|Port Contracts| F
        F -->|SQLAlchemy| G[(PostgreSQL Database)]
    end
```

### 1. Separação de CQRS (Command Query Responsibility Segregation)
O fluxo de dados é segregado de forma limpa entre operações de escrita (Commands) e leitura (Queries):
- **Command Side (Escrita)**: Representado pelo caso de uso [`TransferUseCase`](file:///home/syobon/files/programming/projects/rust/rust-ledger/python-ledger/application/use_cases/transfer.py), focado em validar as regras de negócio de balanço financeiro, garantir a idempotência e persistir novos estados.
- **Query Side (Leitura)**: Representado por [`GetBalanceQuery`](file:///home/syobon/files/programming/projects/rust/rust-ledger/python-ledger/application/queries/get_balance.py) e [`GetStatementQuery`](file:///home/syobon/files/programming/projects/rust/rust-ledger/python-ledger/application/queries/get_statement.py), responsáveis por buscar estados agregados de forma eficiente direto no banco de dados.

### 2. Camadas do Hexágono
- **Domain (`domain/`)**: Contém entidades de domínio puras (`Transaction`, `EntryLine`), Value Objects (`AccountId`, `TransactionId`) e validações de balanço (onde débitos devem ser iguais aos créditos). Nenhuma dependência externa é importada aqui.
- **Application (`application/`)**: Contém a orquestração dos casos de uso, tratamento de erros e a definição das interfaces de comunicação externa (Ports / Interfaces abstratas).
- **Infrastructure (`infrastructure/`)**: O adaptador de banco de dados que implementa os contratos da aplicação utilizando **PostgreSQL** assíncrono.
- **Presentation (`presentation/`)**: Adaptador HTTP de entrada gerenciado pelo FastAPI que traduz payloads JSON em objetos do sistema e formata respostas.

---

## 🚀 Inicialização Rápida

### 1. Pré-requisitos
- Python 3.12+ (para suporte a `uuid.uuid7`)
- Docker e Docker Compose instalados

### 2. Instalação e Criação do Virtualenv
Crie e ative um ambiente virtual isolado para a aplicação:
```bash
python3 -m venv venv
source venv/bin/activate
```

Instale as dependências listadas no `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 3. Subir o Banco de Dados (Docker Compose)
Para iniciar a instância do PostgreSQL configurada no [`compose.yml`](file:///home/syobon/files/programming/projects/rust/rust-ledger/python-ledger/compose.yml), execute:
```bash
docker compose up -d
```

### 4. Configurar Variáveis de Ambiente
Certifique-se de que o arquivo `.env` está presente na pasta `python-ledger/` com a URL de conexão:
```bash
cp .env.example .env
```

### 5. Iniciar o Servidor
Com o banco de dados ativo e o virtualenv ativo, inicie a aplicação:
```bash
python3 main.py
```
A API estará disponível no endereço `http://localhost:3000`.

---

## 🧪 Testes Automatizados

O projeto possui uma suíte de testes unitários localizados em [`tests/test_ledger.py`](file:///home/syobon/files/programming/projects/rust/rust-ledger/python-ledger/tests/test_ledger.py) que testam as validações do domínio de transações financeiras e o fluxo de casos de uso com mocks de repositório.

Para rodar os testes, ative seu ambiente virtual e execute o comando abaixo na pasta raiz `python-ledger/`:

```bash
PYTHONPATH=. pytest
```
