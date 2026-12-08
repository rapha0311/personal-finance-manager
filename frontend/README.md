# Frontend - Personal Finance App

Interface web da aplicação Personal Finance App, desenvolvida com React e Vite.

## Requisitos

- Node.js 20.19+ ou 22.12+.
- npm.

## Instalação

Na pasta `frontend`, instale as dependências:

```bash
npm install
```

Crie o arquivo `.env`:

```bash
cp .env.example .env
```

No Windows PowerShell, também é possível utilizar:

```powershell
Copy-Item .env.example .env
```

Configure a URL da API:

```env
VITE_API_URL=http://127.0.0.1:8000
```

## Desenvolvimento

Inicie o servidor de desenvolvimento:

```bash
npm run dev
```

A aplicação estará disponível em:

http://localhost:5173

O backend precisa estar em execução para que as funcionalidades que dependem da API funcionem.

## Outros comandos

Gerar build de produção:

```bash
npm run build
```

Executar o preview do build:

```bash
npm run preview
```

Verificar o código com ESLint:

```bash
npm run lint
```

## Tecnologias

- React
- JavaScript
- Vite
- Tailwind CSS
- Axios
- React Router
- Recharts
