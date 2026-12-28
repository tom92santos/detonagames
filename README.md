# DETONAGAMES — catálogo gratuito no GitHub Pages

Este repositório é o **servidor gratuito** do aplicativo DETONAGAMES.
Ele é hospedado pelo **GitHub Pages** (100% grátis, sem cartão): o app dos
usuários lê o catálogo daqui e baixa os detonados novos que **somente o
autor** publica. Usuário comum não consegue enviar nada — só quem tem acesso
a este repositório publica.

## Como funciona

```
https://SEU-USUARIO.github.io/detonagames/
├── index.html          ← página pública do projeto
├── api/catalog         ← JSON que o app lê (lista de detonados + versões + SHA-256)
└── packages/
    ├── elden-ring.zip          ← pacote do detonado (index.html + img/ + cover.jpg)
    ├── elden-ring-cover.jpg    ← capa
    └── …
```

Ao abrir, o app busca `api/catalog`, compara com o banco local e baixa só os
pacotes novos ou com versão maior, conferindo o SHA-256 antes de instalar —
sem apagar as marcações do usuário.

No app, em **Ajuda → Servidor do autor**, o endereço é o da página:
`https://SEU-USUARIO.github.io/detonagames`

## Primeira publicação (uma vez só)

1. Crie um repositório **público** chamado `detonagames` no GitHub.
2. Suba todos os arquivos desta pasta para ele (branch `main`).
3. No repositório: **Settings → Pages → Build and deployment →
   Source: “Deploy from a branch” → Branch: `main` / `(root)` → Save**.
4. Aguarde 1–2 minutos. O site abre em
   `https://SEU-USUARIO.github.io/detonagames/`.
5. (Opcional, recomendado) Publique o APK em **Releases → Draft a new
   release**, anexando o `DETONAGAMES.apk` — é para lá que o botão
   “Baixar o aplicativo” da página inicial aponta.

## Publicar um detonado novo (autor)

Prepare a pasta do guia com `index.html` na raiz, pasta `img/` com as fotos
e um `cover.jpg`. Depois, na raiz do repositório:

```bash
python3 publicar.py ~/guias/meu-jogo --id meu-jogo --titulo "Meu Jogo" \
    --descricao "New Game normal · 100%" --paginas 80 --fotos 50

git add -A
git commit -m "Novo detonado: Meu Jogo"
git push
```

Pronto: em 1–2 minutos o GitHub Pages atualiza e o detonado aparece no app
de todo mundo na próxima abertura (ou ao tocar em “Buscar atualizações”).

- **Atualizar** um detonado existente: rode o mesmo comando com o mesmo
  `--id`. A versão sobe sozinha (+1) e o app baixa a atualização mantendo
  as marcações dos usuários.
- **Remover**: `python3 publicar.py --remover meu-jogo` + commit/push.
  (Quem já baixou continua com a cópia no celular.)
- Também aceita um `.zip` pronto no lugar da pasta, desde que tenha
  `index.html` na raiz.

## Limites gratuitos do GitHub (e quanto cabe)

| Limite | Valor | Na prática |
|---|---|---|
| Tamanho de arquivo no repo | **< 100 MB** por arquivo | Cada detonado tem ~2,5–4 MB. Folga enorme. |
| Tamanho recomendado do repo | **< 1 GB** (ideal) | Hoje são ~31 MB com 10 detonados → cabem **~300 detonados** nesse ritmo. |
| Banda do GitHub Pages | **100 GB/mês** (uso justo) | Um usuário novo baixa ~31 MB (tudo) → **~3.000 instalações novas/mês**, ou dezenas de milhares de atualizações de um detonado só (~3 MB cada). |
| Builds do Pages | 10 por hora | Publicar detonado é raro; sem problema. |
| Custo | **R$ 0** | Sem cartão, sem trial vencendo. |

Se um dia o catálogo crescer demais, dá para mover os pacotes antigos para
*Releases* ou outro repositório — o formato do catálogo não muda.

## Segurança

- Este repositório é **público e somente leitura** para os usuários: não há
  senha, token nem banco de dados aqui. Nunca coloque segredos nele.
- Só quem tem acesso de escrita ao repositório (o autor) publica detonados.
- O app confere o **SHA-256** de cada pacote antes de instalar.

## Arquivos

- `api/catalog` — catálogo em JSON (gerado/atualizado pelo `publicar.py`)
- `packages/` — pacotes `.zip` e capas dos detonados
- `index.html` — página pública do projeto
- `publicar.py` — ferramenta do autor para publicar/atualizar/remover
- `.nojekyll` — faz o GitHub Pages servir os arquivos como estão
  (inclusive `api/catalog`, sem extensão)
