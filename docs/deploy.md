# Deploy: Render (API) e Vercel (site)

O banco (Neon) já está criado e migrado, com exercícios dentro. Falta subir a API e o site.
**Regra:** os segredos você digita no painel de cada serviço. Nunca vão para o repositório.

Valores que você vai precisar (estão no seu `.env` local; copie de lá, sem colar em chat):
`DATABASE_URL`, `MODEL_PROVIDER` (=`gemini`), `MODEL_NAME` (=`gemini-3.1-flash-lite`), `GEMINI_API_KEY`.

## Ordem (não inverta)
Render primeiro, porque o site precisa do endereço da API. Depois Vercel. Por fim, volta na Render
para liberar o endereço do site (CORS).

## 1. Render: a API
1. Entre em dashboard.render.com, clique em **New +** e depois **Blueprint**.
2. Conecte o GitHub e escolha o repositório `python-no-bolso`, branch `main`. A Render lê o `render.yaml`.
3. Ela pede os valores das variáveis. Digite:

| Variável | O que digitar |
|---|---|
| `DATABASE_URL` | a URL do Neon (do seu `.env`) |
| `CORS_ORIGIN` | `http://localhost:3000` por enquanto (você troca no passo 3) |
| `MODEL_PROVIDER` | `gemini` |
| `MODEL_NAME` | `gemini-3.1-flash-lite` |
| `GEMINI_API_KEY` | a chave do Gemini (do seu `.env`) |
| `GROQ_API_KEY` | deixe vazio (o Groq fica para depois) |

4. Clique em **Apply** (ou **Deploy Blueprint**). O primeiro build leva alguns minutos.
5. Quando aparecer **Live**, copie o endereço do serviço (algo como `https://python-no-bolso-api.onrender.com`).
6. Teste: abra `ENDEREÇO/health` no navegador. Deve aparecer `{"status":"ok","db":"ok"}`.
7. No plano gratuito a API "dorme" após 15 minutos sem uso e a primeira chamada demora uns 50 segundos. Abra `/health` alguns minutos antes de apresentar.

## 2. Vercel: o site
1. Em vercel.com, abra o projeto `python-no-bolso` (já conectado ao GitHub). Vá em **Settings**.
2. **General**, **Root Directory**: digite `apps/web` e salve. (Esse era o motivo da falha anterior no deploy.)
3. **Environment Variables**: crie `NEXT_PUBLIC_API_URL` com o endereço da API do passo 1.5, **sem barra no final**. Marque Production e Preview.
4. Vá em **Deployments**, abra o último, clique nos três pontos e **Redeploy**. (A variável só vale em um build novo.)
5. Quando ficar **Ready**, copie o endereço do site (por exemplo `https://python-no-bolso.vercel.app`).

## 3. Render de novo: liberar o site
1. No serviço da API, **Environment**, edite `CORS_ORIGIN` e digite o endereço do site do passo 2.5, **sem barra no final**. Salve; a Render reinicia sozinha.

## 4. Conferir
1. Abra o site no celular. Toque em **Começar**: deve aparecer um exercício.
2. Responda, veja a explicação e abra **Meu progresso**.
3. Se aparecer "Sem conexão": confira se `CORS_ORIGIN` é exatamente o endereço do site e se `NEXT_PUBLIC_API_URL` não tem barra no final.
4. Cole o endereço do site no campo "Demo" do README.

## Se algo falhar
- Build da API falha: abra **Logs** na Render e me mande o trecho final (sem valores de variáveis).
- `/health` devolve `degraded`: o `DATABASE_URL` está errado ou incompleto (a URL do Neon termina com `?sslmode=require...`; copie inteira).
- Deploy da Vercel falha: **Deployments**, abra o que falhou, copie o fim do log.

## Gerar mais exercícios (no seu computador)
A geração nunca roda na API pública. Com o `.env` preenchido:
`python -m app.cli gerar --tipo prever_saida --nivel iniciante --tema listas --minimo 5`
Os exercícios vão direto para o banco do Neon.
