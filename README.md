# Study Notes AI

Plataforma SaaS para transformar vídeos em resumos inteligentes utilizando IA e LLMs.

---

## ✨ Features

- Upload de vídeos
- Geração automática de resumo
- Extração de tópicos importantes
- Histórico de resumos
- Dashboard interativo
- Integração com IA via OpenRouter
- Autenticação de usuários

---

## 🧠 AI Stack

O projeto utiliza Large Language Models (LLMs) para processar e gerar resumos inteligentes.

### Providers
- OpenRouter

### Models
- `openai/gpt-oss-120b:free`

### AI Features
- NLP (Natural Language Processing)
- Text summarization
- Context extraction
- AI-generated notes

---

## 🛠 Tech Stack

### Frontend
- Next.js
- React
- TypeScript
- TailwindCSS

### Backend
- FastAPI
- Python
- Supabase
- PostgreSQL

### AI / Infra
- OpenRouter
- LLM APIs
- Async Processing

---

## 📸 Screenshots

### Login
![login](image-1.png)

### Dashboard
![dasjboard](image.png)


### Video Summary
![Summary](image-3.png)
---

## 🚀 Running Locally

### Frontend

```bash
git clone https://github.com/user/study-notes-ai

cd study-notes-ai/frontend

npm install

npm run dev
```

### Backend

```bash
cd study-notes-ai/backend

python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt

python -m alembic -c alembic.ini upgrade head

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🔑 Environment Variables

```env
OPENROUTER_API_KEY=
SUPABASE_URL=
SUPABASE_KEY=
```

---

## 🧱 Architecture

```txt
Frontend (Next.js)
       ↓
Backend API (FastAPI)
       ↓
OpenRouter API
       ↓
LLM Model
```
