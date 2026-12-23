# NovaOps reading

Reviewed 2026-12-23. These references inform the curriculum. The local fixtures do not claim compliance mappings or service coverage.

- Review the permissions block before translating NP-102 into a GitHub workflow. [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions)
- Use AWS policy types and least privilege guidance to explain what NP-103 leaves outside the fixture. The fixture uses the IAM policy language version 2012-10-17. [AWS IAM policies and permissions](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)
- Compare Azure role assignment scope with AWS policy scope in the planned Azure path. [Microsoft Azure RBAC best practices](https://learn.microsoft.com/en-us/azure/role-based-access-control/best-practices)
- Use CSF 2.0 for risk outcomes and product-specific CIS Benchmarks for configuration recommendations. CIS lists AWS Foundations 7.1.0 and Azure Foundations 7.0.0. Capture the target version when implementing a planned control. [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework), [CIS AWS update](https://www.cisecurity.org/insights/blog/cis-benchmarks-november-2026-update), [CIS Benchmark catalog](https://www.cisecurity.org/cis-benchmarks)
- Use NIST AI RMF 1.0 for AI risk management and the OWASP 2025 LLM Top 10 for application risk categories in planned lessons. Track later NIST drafts separately. [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework), [OWASP Top 10 for LLMs and Gen AI Apps](https://genai.owasp.org/llm-top-10/)
- ISC2 is a professional membership and certification organization. Its 2025 Cybersecurity Workforce Study provides survey context for skill development. It does not establish local hiring demand in Pakistan. [ISC2 2025 Cybersecurity Workforce Study](https://www.isc2.org/insights/2025/12/isc2-publishes-2025-cybersecurity-workforce-study)

- NP-102 ke liye 2026-12-23 ko GitHub ki code scanning documentation dekhi. Potential alerts ko review, prioritize aur retest karne ke workflow par focus karein. [GitHub Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning)

## Career aur lab design

2026-12-23 ko learning-platform design ke liye yeh official pages review kiye:

- Role ke hisaab se self-directed learning paths aur individual modules. [Microsoft Learn Training](https://learn.microsoft.com/en-us/training/)
- Kaam, knowledge aur skills ko alag describe karne ka model. Northstar ka role map user ki job descriptions par based hai aur official NICE role mapping claim nahi karta. [NIST NICE Framework](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center/getting-started)
- Introductory se advanced hands-on practice aur assessment ko certifications se alag rakhne ka example. [Google Cloud Credentials](https://support.google.com/cloud-certification/answer/9981085?hl=en)
- AI-01 ki optional reading mein AI risk management, improper output handling aur excessive agency ke concepts. [NIST AI Risk Management](https://www.nist.gov/itl/ai-risk-management-framework), [OWASP GenAI Security](https://genai.owasp.org/llm-top-10/)

## Local PR review ki design reading

2026-12-23 ko guided labs aur theory–architecture–practice ki organization review ki. Northstar ke team tickets, diffs, checks aur GUI is repo ke apne hain. [HTB Academy](https://academy.hackthebox.com/), [CodersSecret](https://coderssecret.com/)

## DevSecOps consulting ki official reading

2026-12-23 ko yeh sources review huay. Local fixtures aur rubric NovaPay ke simulated context ke liye hain.

- Existing lifecycle ke andar secure development practices jorne ki guidance. Snapshot reference NIST SP 800-218 SSDF v1.1, final 2022. [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)
- Maturity assessment aur programme improvement ka official model. NP-305 ka People/Process/Technology training rubric official SAMM scoring nahi. [OWASP SAMM Model](https://owaspsamm.org/model/)
- Champions programme aur supporting artefacts ki guidance. NP-502 ke counts aur capacity fictional hain. [OWASP Security Champions Guide](https://owasp.org/projects/security-champions-guide)
