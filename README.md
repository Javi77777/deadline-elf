# Deadline Elf — Fly Hack-mas 2026

Personal agent that lives on a Fly.io Sprite, remembers free quests/deadlines, rejects paid-entry traps, and scouts GitHub through a **Sprites connector**. The GitHub credential is held by Fly and injected by the gateway; it never enters the Sprite and code sends no `Authorization` header.

## Run locally
```bash
python3 agent/app.py
# http://localhost:8080
```
Local mode honestly reports connector unavailable and still serves deadline tracking.

## Deploy on Sprite (once Fly token available)
```bash
export FLY_API_TOKEN=...   # from secure card, never commit
./deploy.sh fio-tania
```
Then inside Sprite connect GitHub connector if discovery says `available` (setup link from `sprite-env connectors find github`), verify:
```bash
sprite-env connectors find github --json   # expect match: connected
curl localhost:8080/scout                  # live GitHub results via gateway
```

## Submission checklist
- [x] Sprite created on Free plan ($1 welcome credit, no card)
- [x] GitHub connector connected, `/scout` live (verified 29 Dec 2026)
- [x] Code pushed to public GitHub repo
- [ ] Demo post on X tagging @flydotio (user posts)
- [ ] Submit code+demo links before midnight PST Jan 1, 2027 (= Jan 2 14:59 WIB)

Prizes: Grand $2,500 / Second $1,500 / Ugliest Sweater $1,000 + partner prizes. Free plan compute covered; do not add card / exceed credit.
