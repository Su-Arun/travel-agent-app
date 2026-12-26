# Travel Agent

Hotel search and recommendations with a chat assistant. It does not book or take payment.

Design: [doc/2026-12-24-travel-agent-design-r2.md](doc/2026-12-24-travel-agent-design-r2.md)

## Layout

| Folder | Contents |
|---|---|
| `backend/` | FastAPI app: search rules, input checks, Claude agent |
| `mcp/inventory/` | MCP server for hotel inventory (read-only) |
| `mcp/places/` | MCP server for Google Places |
| `web/` | React + Vite interface, served at `/app/` |
| `db/` | Schema, sample data, read-only role |
| `deploy/` | EKS cluster file and Kubernetes manifests |
| `.github/workflows/` | Tests on pull requests; deploy to dev on `main` |

## Run locally

1. Copy `.env.example` to `.env` and fill it in.
2. `docker compose up --build`
3. Open http://localhost:8000/app/

To try the 5-mile recommendations, search Orlando for a 2-bedroom single unit, 4 guests, on dates about 30 days from the day the database was first created.

For front-end work, run `npm install` and `npm run dev` in `web/`.

Tests: `pip install -e "backend[dev]"`, then `pytest backend`.

## Set up deployment (once)

These create AWS resources that cost money.

1. Create the cluster: `eksctl create cluster -f deploy/eks-dev.yaml`
2. Create ECR repositories `travel-agent-app`, `travel-agent-inventory` and `travel-agent-places`.
3. Create an IAM role that GitHub can assume through OpenID Connect, limited to this repository's `development` environment. Give it ECR push and `eks:DescribeCluster`, and an EKS access entry for the `travel-agent` namespace plus permission to manage the namespace and StorageClass.
4. In GitHub, create the `development` environment and set the variable `AWS_DEPLOY_ROLE_ARN`.
5. Create the namespace, then a Kubernetes secret named `travel-agent-secrets` in it with `POSTGRES_PASSWORD`, `INVENTORY_DB_PASSWORD`, `INVENTORY_DATABASE_URL` (`postgresql://travel_agent_ro:<password>@postgres:5432/travel_agent`), `SECRET_KEY`, `ANTHROPIC_API_KEY` and, optionally, `GOOGLE_PLACES_API_KEY`. Use an env file that you delete afterwards: `kubectl create secret generic travel-agent-secrets -n travel-agent --from-env-file=secrets.env`
6. Reach the app with `kubectl port-forward -n travel-agent svc/app 8000:8000`.

There is no public address yet. Add an HTTPS load balancer, a web firewall and `COOKIE_SECURE=true` before exposing it: anyone who can reach the app can spend AI credit.

The database scripts in `db/` run only when the database is first created.

## Not built yet

Sign-in, memory, document search, web search, trip plans, saved chats, streaming replies, caching, CSV import, monitoring, backups and production deployment. Chats and visitor limits live in the app's memory and reset on restart. The daily AI spending caps are not enforced; only message counts are.
