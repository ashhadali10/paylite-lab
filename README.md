# Northstar Security · NovaPay Global

NovaPay aik fictional company hai. PayLite ki training repo mein aap Security Reviewer hain. Developer aur Platform team ki proposals `lab/novaops/handoffs/` mein local snapshots ke taur par tayyar hain.

## Shuru karein

```bash
python3 scripts/lab_dashboard.py
```

[Northstar kholein](http://127.0.0.1:8765/). Dashboard ko Python 3.10+ chahiye. Progress local `audit/academy.sqlite3` mein save hoti hai.

| Ticket | Team ka handoff | Aap ka review |
| --- | --- | --- |
| NP-201 | Developer ne receipt export ki proposed fields tayyar ki hain. | Customer contract se diff compare karein, finding likhein, revised output verify karein. |
| NP-202 | Platform team ne read-only CI gate policy propose ki hai. | Advisory, block aur hold cases assess karein. Proposed gate ko hosted CI se jorne se pehle follow-up recommend karein. |
| NP-303 | Compliance partner ka evidence template maujood hai. | Approver, passing check aur deployment revision ka trace verify karein. |
| NP-304 | Engineering manager ka SDLC standard draft ready hai. | Har phase ka control, owner aur test evidence assess karein. |

UI mein review ke baad candidate revision khulti hai. CLI aur repo fixtures se bhi work produce kar sakte hain. [Review brief](docs/engineering/review-brief.md)

## Repo ka naqsha

- `app/` synthetic receipt service.
- `scripts/` dashboard, assessment aur offline verifiers.
- `lab/novaops/` team handoffs aur local fixtures.
- `.github/workflows/verify.yml` proposed read-only test job. Cloud deployment ya publishing is workflow ka hissa nahi.
- `docs/engineering/` team ownership, review brief aur references.

## Tests

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r app/requirements.txt pytest
.venv/bin/python -m pytest -q
```

Local receipt service optional hai. `.venv/bin/python app/app.py` se loopback port 8080 par chalti hai. Health aur receipt test client bhi use kar sakte hain.
