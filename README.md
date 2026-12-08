# Personal Finance App

Aplicação web para gerenciamento de finanças pessoais, desenvolvida como projeto de portfólio para demonstrar conhecimentos em desenvolvimento full stack.

O sistema possui autenticação de usuários, gerenciamento financeiro, acompanhamento de metas e visualização de indicadores.

## Funcionalidades

- Cadastro e autenticação de usuários.
- Registro e gerenciamento de receitas e despesas.
- Organização de transações por categorias.
- Criação e acompanhamento de metas financeiras.
- Alocação de valores de transações em metas.
- Gerenciamento de contas e pagamentos.
- Transações recorrentes.
- Dashboard com indicadores financeiros.
- Relatórios e análises financeiras.

## Tecnologias

### Frontend
- React 19
- JavaScript
- Vite
- Tailwind CSS
- Axios
- React Router
- Recharts

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Alembic
- JWT
- pwdlib / Argon2
- SlowAPI

### Testes
- Pytest
- HTTPX

## Estrutura do projeto

```text
personal-finance-app/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routes/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   └── requirements-dev.txt
│
├── frontend/
│   ├── src/
│   ├── .env.example
│   └── package.json
│
└── README.md
```

## Pré-requisitos

- Python 3.13 ou compatível com as dependências do projeto.
- Node.js compatível com a versão do Vite utilizada (Node.js 20.19+ ou 22.12+).
- npm.

## Instalação e execução

### 1. Backend

No terminal, entre na pasta do backend:

```powershell
cd backend
```

Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências de desenvolvimento:

```powershell
python -m pip install -r requirements-dev.txt
```

Crie o arquivo `.env` a partir do exemplo:

```powershell
Copy-Item .env.example .env
```

Edite o arquivo `backend/.env` e configure as variáveis necessárias.

Exemplo:

```env
APP_ENV=development
SECRET_KEY=SUBSTITUA_POR_UMA_CHAVE_SEGURA
DATABASE_URL=sqlite:///./finance.db
```

A aplicação usa `finance.db` como banco padrão quando `DATABASE_URL` não está definida.

**Atenção ao banco de dados:** o caminho relativo do banco é resolvido a partir do diretório de execução do backend. Antes de executar migrações, confirme qual arquivo de banco será utilizado. Não substitua nem execute migrações em um banco existente sem verificar seu conteúdo e possuir um backup.

Para inicializar o esquema de um banco novo, execute a migração:

```powershell
python -m alembic upgrade head
```

Inicie o servidor:

```powershell
uvicorn app.main:app --reload
```

A API ficará disponível em:

- API: http://127.0.0.1:8000
- Documentação interativa: http://127.0.0.1:8000/docs
- Documentação alternativa: http://127.0.0.1:8000/redoc

### 2. Frontend

Abra outro terminal na raiz do projeto:

```powershell
cd frontend
```

Instale as dependências:

```powershell
npm install
```

Crie o arquivo de ambiente:

```powershell
Copy-Item .env.example .env
```

O conteúdo esperado para desenvolvimento local é:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Inicie o frontend:

```powershell
npm run dev
```

O Vite disponibilizará a aplicação em:

http://localhost:5173

O backend está configurado para aceitar essa origem por meio do CORS.

## Testes

Com o ambiente virtual ativo, execute os testes a partir da pasta `backend`:

```powershell
python -m pytest .\tests -v
```

## Build do frontend

Na pasta `frontend`, execute:

```powershell
npm run build
```

Os arquivos de produção serão gerados em `frontend/dist`.

Para verificar problemas de lint:

```powershell
npm run lint
```

## Segurança

- As senhas são armazenadas por meio de hash, não em texto puro.
- A API utiliza autenticação baseada em tokens JWT.
- As rotas protegidas utilizam a identidade do usuário autenticado.
- Há controle de acesso aos dados pertencentes a cada usuário.
- Existe limitação de requisições para proteção de endpoints de autenticação.

Em ambiente de produção, configure uma `SECRET_KEY` própria, aleatória e com pelo menos 32 caracteres. Nunca publique arquivos `.env`, credenciais ou bancos de dados com informações pessoais.

A configuração CORS atual permite `http://localhost:5173`. Uma implantação em outro domínio exige configuração específica de CORS e revisão das demais configurações de segurança.

## Observações

Este projeto é uma aplicação de portfólio e demonstra práticas de desenvolvimento full stack, organização em camadas, persistência relacional, autenticação, controle de acesso e testes automatizados.

A execução local documentada aqui não representa, por si só, uma configuração completa de produção.

\ No newline at end of file
