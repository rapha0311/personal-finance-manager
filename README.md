# Personal Finance Manager

Aplicação web full stack para gerenciamento de finanças pessoais, desenvolvida como projeto de portfólio para demonstrar conhecimentos em desenvolvimento frontend, backend, APIs REST, bancos de dados relacionais, autenticação e testes automatizados.

O sistema permite organizar receitas e despesas, acompanhar metas financeiras, gerenciar contas e visualizar indicadores por meio de um dashboard e relatórios.

## Demonstração visual

### Dashboard

Visão geral da situação financeira, com indicadores de receitas, despesas e saldo.

![Dashboard](docs/images/dashboard.png)

### Transações

Gerenciamento de receitas e despesas, com organização das movimentações financeiras.

![Transações](docs/images/transactions.png)

### Metas financeiras

Acompanhamento de metas e valores destinados aos objetivos financeiros.

![Metas financeiras](docs/images/goals.png)

### Relatórios

Visualização de informações e relatórios sobre a movimentação financeira.

![Relatórios](docs/images/reports.png)

### Análises

Indicadores e gráficos para análise dos dados financeiros.

![Análises](docs/images/analytics.png)

## Funcionalidades

- Cadastro e autenticação de usuários.
- Registro e gerenciamento de receitas e despesas.
- Organização de transações por categorias.
- Criação e acompanhamento de metas financeiras.
- Alocação de valores de transações em metas.
- Gerenciamento de contas e pagamentos.
- Gerenciamento de transações recorrentes.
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

## Arquitetura e organização

O projeto está organizado em duas aplicações principais:

- **Frontend:** interface web desenvolvida com React.
- **Backend:** API REST desenvolvida com FastAPI, responsável pelas regras de negócio, autenticação e persistência dos dados.

O backend utiliza separação em camadas, com módulos de rotas, serviços, repositórios, modelos e schemas.

### Estrutura do projeto

```text
personal-finance-manager/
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
│   ├── public/
│   ├── src/
│   ├── .env.example
│   ├── package.json
│   └── package-lock.json
│
├── docs/
│   └── images/
│       ├── analytics.png
│       ├── dashboard.png
│       ├── goals.png
│       ├── reports.png
│       └── transactions.png
│
├── .gitignore
└── README.md
```

## Pré-requisitos

- Python 3.13 ou versão compatível com as dependências.
- Node.js 20.19+ ou 22.12+.
- npm.

## Instalação e execução

### 1. Clonar o repositório

```powershell
git clone https://github.com/rapha0311/personal-finance-manager.git
cd personal-finance-manager
```

### 2. Configurar o backend

Entre na pasta do backend:

```powershell
cd backend
```

Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements-dev.txt
```

Crie o arquivo de ambiente:

```powershell
Copy-Item .env.example .env
```

Configure as variáveis no arquivo `backend/.env`:

```env
APP_ENV=development
SECRET_KEY=SUBSTITUA_POR_UMA_CHAVE_SEGURA
DATABASE_URL=sqlite:///./finance.db
```

A aplicação utiliza SQLite como banco de dados padrão.

**Atenção ao banco de dados:** o caminho relativo do banco é resolvido a partir do diretório de execução do backend. Antes de executar migrações, confirme qual arquivo de banco será utilizado. Não substitua nem execute migrações em um banco existente sem verificar seu conteúdo e possuir um backup.

Para inicializar o esquema do banco de dados por meio das migrações:

```powershell
python -m alembic upgrade head
```

Inicie o servidor:

```powershell
uvicorn app.main:app --reload
```

Endereços disponíveis:

- API: http://127.0.0.1:8000
- Documentação Swagger: http://127.0.0.1:8000/docs
- Documentação ReDoc: http://127.0.0.1:8000/redoc

### 3. Configurar o frontend

Abra outro terminal e, a partir da raiz do projeto, entre na pasta:

```powershell
cd frontend
```

Instale as dependências conforme o arquivo de lock:

```powershell
npm ci
```

Crie o arquivo de ambiente:

```powershell
Copy-Item .env.example .env
```

Configure a URL da API no arquivo `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Inicie a aplicação:

```powershell
npm run dev
```

O frontend ficará disponível em:

http://localhost:5173

Mantenha o backend e o frontend em execução em terminais separados.

## Testes

Com o ambiente virtual do backend ativado, execute a partir da pasta `backend`:

```powershell
python -m pytest .\tests -v
```

## Build do frontend

Na pasta `frontend`, execute:

```powershell
npm run build
```

Os arquivos de produção serão gerados no diretório `frontend/dist`.

Para executar a verificação de lint:

```powershell
npm run lint
```

## Segurança

O projeto implementa práticas de segurança, incluindo:

- Armazenamento de senhas utilizando hash com Argon2.
- Autenticação baseada em tokens JWT.
- Proteção de rotas que exigem autenticação.
- Controle de acesso aos dados associados ao usuário autenticado.
- Limitação de requisições em endpoints de autenticação.

**Cuidados importantes:**

- Configure uma `SECRET_KEY` própria, aleatória e com pelo menos 32 caracteres em produção.
- Nunca publique arquivos `.env`, credenciais ou bancos de dados contendo informações pessoais.
- Ajuste a configuração CORS para o domínio utilizado na implantação.
- A execução local documentada não representa, por si só, uma configuração completa de produção.

## Status do projeto

Projeto de portfólio desenvolvido com foco em práticas de desenvolvimento full stack, organização de código, persistência relacional, autenticação, controle de acesso e testes automatizados.
