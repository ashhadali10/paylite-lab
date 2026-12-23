# NovaPay · Engineering review

## Ownership

| Team | Deliverable | Review responsibility |
| --- | --- | --- |
| Payments | Public receipt schema aur feature tests | Customer fields, compatibility aur traceability |
| Platform | PR test workflow aur proposed release policy | Token permissions, blocking criteria aur scanner failure behavior |
| Security | Learner ki evidence aur decision note | Finding, impact, verification aur residual risk |
| Compliance | Release evidence template | Approved revision aur verification ka link |

## Review ka order

1. **NP-201** ki proposal diff mein public schema aur feature acceptance criteria compare karein. Apni finding se pehle candidate ko inspect na karna training flow ka hissa hai.
2. **NP-202** mein staging workflow ke liye pass, advisory, block aur hold cases define karein. Existing test workflow deployment access ke baghair tests run karta hai. Actual hosted scanner integration aapki separate review proposal hogi.
3. **NP-303** mein check outputs aur revision approval se evidence pack banayein.

```bash
git diff --no-index -- lab/novaops/handoffs/receipt/base.json lab/novaops/handoffs/receipt/proposal.json
python3 -m scripts.novaops_handoff check NP-201
python3 -m scripts.novaops_handoff check NP-202
python3 -m scripts.novaops_handoff check NP-303
```

Git diff exit 1 deta hai jab snapshots different hon. Verifier ka 0 pass aur 1 fail signal hai. Approved scope local fixtures aur synthetic receipt hai. Local verification actual hosted CI ya regulatory sign-off ko cover nahi karti.

## Senior Cloud Security review · NP-301

Bilal ki synthetic Terraform plan diff aur S3 guardrail policy compare karein. Known-safe change, disabled flag, unknown value, replacement aur unrelated resource ke outcomes reason karein. Staging monitor se enforcement ka owner aur rollback trigger apne handoff mein likhein.

```bash
python3 -m scripts.novaops_handoff check NP-301
```

Yeh focused Git/CI training fixture hai. Terraform provider aur AWS account se koi connection nahi hota. [Terraform plan JSON](https://developer.hashicorp.com/terraform/internals/json-format), [AWS S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
