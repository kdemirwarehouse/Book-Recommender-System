# Shelfmate

[![CI](https://github.com/kdemirwarehouse/Book-Recommender-System/actions/workflows/ci.yml/badge.svg)](https://github.com/kdemirwarehouse/Book-Recommender-System/actions/workflows/ci.yml)

**[Open the site](https://shelfmate-beta.vercel.app)** | [Türkçe](README.tr.md)

Put books you love on a shelf and get suggestions learned from readers with similar taste.
The site is in Turkish and English, and every shelf has a link you can share.

![A shelf with five books and the suggestions for it](docs/img/shelf.png)

## Run it

With Docker:

```bash
git clone https://github.com/kdemirwarehouse/Book-Recommender-System.git
cd Book-Recommender-System
docker compose up --build
```

Open <http://localhost:3000>. The first build also trains the model, which takes about a minute.

## Does it work?

Models are compared on 1,412 readers they never saw in training. Part of each reader's books is
hidden, and the score shows how well the first ten suggestions find them.

| Model | Recall@10 | NDCG@10 |
| --- | --- | --- |
| **EASE (served)** | **0.132** | **0.111** |
| Most popular books | 0.031 | 0.024 |
| This project's first model (Euclidean KNN) | 0.014 | 0.009 |

EASE was chosen over cosine similarity on a separate group of validation readers. The first model
is measured on the same catalog as the others, not on the smaller one it originally used. The
scores cover the ranking before the site limits each author to two suggestions.

## How it works

```mermaid
flowchart LR
    A[Book-Crossing ratings] --> B[Training pipeline]
    B --> C[Model files]
    C --> D[FastAPI]
    D --> E[Next.js]
```

- **Data:** editions of one book are merged, disliked books are dropped, and books with fewer than
  20 readers are left out. This leaves 5,562 books and 16,764 readers.
- **Model:** [EASE](https://arxiv.org/abs/1905.03375), reduced to the 30 strongest neighbours of
  each book. It is stored as JSON and NumPy arrays, not pickles.
- **API:** FastAPI, with documentation at `/docs`.
- **Site:** Next.js, TypeScript and Tailwind CSS. API types are generated from the OpenAPI schema.

## Develop

You need [uv](https://docs.astral.sh/uv/) and Node.js 22 or newer.

```bash
cd backend
uv sync
uv run shelfmate-train
uv run uvicorn --factory shelfmate.api.app:create_app --reload
```

```bash
cd frontend
npm install
npm run dev
```

| Check | Backend | Frontend |
| --- | --- | --- |
| Lint | `uv run ruff check .` | `npm run lint` |
| Types | `uv run mypy` | `npm run typecheck` |
| Tests | `uv run pytest` | `npm test` |
| End to end | | `npm run build && npm run e2e` |

After changing the API, run `uv run python scripts/export_openapi.py` in `backend` and
`npm run generate:api` in `frontend`.

## Deploy

The API runs on [Railway](https://railway.com) and the site on [Vercel](https://vercel.com).

1. Create the API service described in `.railway/railway.ts`, then give it a public address. Use
   the [Railway CLI](https://docs.railway.com/cli):

   ```bash
   npm install --prefix .railway
   railway login
   railway init --name shelfmate
   railway config plan
   railway config apply
   railway domain --service api
   ```

2. Import the repository in Vercel. Set the root directory to `frontend` and `API_URL` to the
   Railway address, including `https://`.

Both then deploy every push to `main`. Railway does not read `.railway/` on a push, so run
`railway config apply` again after changing it. The API sleeps while nobody uses it, which makes
the first request after a break slower.

## Limits

- The ratings were collected in 2004, so newer books are missing.
- Most books are in English, and few are in Turkish.
- Cover images load from Amazon. Books without one get a plain cover.

## Credits

- Data: Book-Crossing dataset, collected by Cai-Nicolas Ziegler (*Improving Recommendation Lists
  Through Topic Diversification*, WWW 2005).
- The first version followed
  [entbappy's tutorial project](https://github.com/entbappy/ML-Based-Book-Recommender-System).

The code is under the [MIT licence](LICENSE). The dataset has its own terms.
