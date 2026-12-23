"""Local design-review exercises. Submissions require human review."""

WORKBOOKS = {
    'SYS-101': (
        'Linux file permissions',
        'PayLite ka service account config parh sakta hai. Release team chahti hai ke sirf deploy owner usay badal sake.',
        (
            (
                'Mode ko teen hisson mein parhein',
                'Output mein owner, group aur other ke r/w/x bits alag likhein. Sirf file ka mode record karein.',
            ),
            (
                'Access ka faisla verify karein',
                'Service ki process identity aur parent directories ke permissions ka saboot maangein. Owner ka naam dekh kar service ki identity assume na karein.',
            ),
        ),
    ),
    'SYS-102': (
        'Isolation boundary',
        'Do tenants aik host share karte hain. Namespace process ki nazar mehdood karta hai aur cgroup resources ka istemal.',
        (
            (
                'Trust boundary draw karein',
                'Do tenants aur shared host draw karein. Har workload ka kernel, manager aur data path mark karein.',
            ),
            (
                'Isolation options compare karein',
                'Shared kernel aur separate VM ki rows banayein. Failure ki surat mein affected components, operating cost aur recovery owner likhein.',
            ),
        ),
    ),
    'SYS-103': (
        'Runtime signal',
        'Canary release mein worker ne nayi config file parhi. Sirf file parhne se incident sabit nahi hota.',
        (
            (
                'Do synthetic events banayein',
                'Normal deploy aur unexplained config read ke liye process, file, waqt aur release version record karein.',
            ),
            (
                'Alert ka rule aur limitation likhein',
                'Batayein ke kis additional signal par incident raise karenge. Normal rollout par alert ho to false positive ko tune karne ka owner define karein.',
            ),
        ),
    ),
    'SYS-104': (
        'Data retention',
        'Receipt archive ki primary copy aur backup ki retention muddat alag hai.',
        (
            (
                'Copies aur owners map karein',
                'Primary, replica aur backup ko alag rows mein rakhein. Jo copy scenario mein confirm nahi usay assumption label dein.',
            ),
            (
                'Deletion evidence define karein',
                'Har row mein delete ya expiry trigger, responsible owner aur confirmation record likhein. Backup ki recovery window alag darj karein.',
            ),
        ),
    ),
    'SYS-105': (
        'Code review aur agent ki hadood',
        'Agent ne storage worker ka error handler badalne ki tajweez di. Team ko insani sign-off chahiye.',
        (
            (
                'Failure cases define karein',
                'Missing file, khaali input aur read failure ke liye expected result, error class aur allowable log fields likhein.',
            ),
            (
                'Generated diff ka sign-off tay karein',
                'Kis existing contract par regression test chahiye aur kis claim ka source citation chahiye? Aik condition likhein jis par reviewer patch rok dega.',
            ),
        ),
    ),
    'NP-203': (
        'Container image aur runtime',
        'Release team ko PayLite image ki jis copy ka review hua usi ko deploy karna hai.',
        (
            (
                'Build aur runtime identity alag dekhein',
                'Final stage ka FROM aur aakhri effective USER record karein. USER absent ho to upstream image aur deploy override verification mein rakhein.',
            ),
            (
                'Rollback ko exact artifact se jorein',
                'Current aur approved replacement image ke digest references ka format likhein. Base update, scan aur rollout ke owners assign karein.',
            ),
        ),
    ),
    'NP-302': (
        'Cloud guardrail',
        'Architecture team chahati hai ke reporting service ko sirf approved storage par read access mile.',
        (
            (
                'Access matrix banayein',
                'Principal, action aur resource ki columns mein reporting identity ka approved read, doosray storage ka read aur write compare karein.',
            ),
            (
                'Safe rollout define karein',
                'Expected allow aur denial ke liye evidence ka source likhein. Staged rollout, monitoring aur rollback ke owners tay karein.',
            ),
        ),
    ),
    'NP-401': (
        'Retrieval scope',
        'Training corpus mein do tenants ki synthetic receipts hain. Jawab mein sirf apne tenant ka data aana chahiye.',
        (
            (
                'Retrieval aur answer ko alag test karein',
                'Apne tenant, doosray tenant aur missing tenant ke liye expected retrieved IDs aur expected caller-visible outcome likhein.',
            ),
            (
                'Release criterion define karein',
                'Test mein retrieved IDs ka evidence alag rakhein. Tenant scope fail ho to rollout hold aur retest owner darj karein.',
            ),
        ),
    ),
    'NP-402': (
        'AI output ki tasdeeq',
        'AI assistant ne sanitized log se alert ka khulasa likha hai. Release approve karne ka ikhtiyar engineer ke paas hai.',
        (
            (
                'Claim se source tak trace banayein',
                'Aik synthetic log aur short AI draft banayein. Har claim ke saamne source field aur confirmed, doubtful ya missing status likhein.',
            ),
            (
                'Human sign-off design karein',
                'Unsupported claim ko kis reviewer ke paas bhejna hai aur release approval kis ke paas hai, alag likhein.',
            ),
        ),
    ),
    'NP-501': (
        'Risk aur reliability',
        'Team ke paas aik sprint hai. Release gate ko sab services par lagana hai ya pehle canary par.',
        (
            (
                'Dono rollout options measure karein',
                'Canary aur full rollout ke liye waqt, coverage, expected disruption aur rollback effort ki table banayein. Estimates ki assumptions likhein.',
            ),
            (
                'Manager ko decision dein',
                'Aik recommendation, review date aur woh observable signal likhein jis par decision badlega.',
            ),
        ),
    ),
    'NP-601': (
        'Capstone',
        'Engineering manager release review mein aap se poochta hai ke controls kaam karne ka kya saboot hai.',
        (
            (
                'Teen evidence references chunain',
                'Aik source finding, aik release decision aur aik cloud ya Kubernetes check uthayein. Har reference ko us ke control se jorein.',
            ),
            (
                'Apna portfolio defend karein',
                'Har reference par observed result, limitation aur follow-up owner dein. Manager ke liye do minute ka khulasa tayyar karein.',
            ),
        ),
    ),
    'NP-206': (
        'Vendor security assessment aur disclosure triage',
        'NovaPay provider ne receipts API, worker crash aur unauthorized asset ki reports bheji hain. Product Security ko duplicates aur scope exceptions alag karne hain.',
        (
            (
                'Reports sort karein',
                '`np-206_review.py` khud banayein. Fixture ka path argument se lein aur JSON parse karein. Apni Python script mein approved asset list use karein. Matching asset, build aur fingerprint se duplicate groups banayein. Missing build ya unknown fingerprint ko manual review mein rakhein.',
            ),
            (
                'Output ko fixture se milayein',
                'Kis report ko kyun group ya flag kiya, ID ke saath print karein.',
                'python3 np-206_review.py lab/novaops/assurance/np-206.json',
                'Apni script banane ke baad chalayein. 4 reports, 1 out of scope aur 1 duplicate pair expected hain.',
            ),
            (
                'Vendor handoff tayyar karein',
                'Crash ko confirmed memory issue mark karne se pehle sanitized crash evidence aur build ID maangein. Scope window, emergency stop, retest approval aur retention owner likhein.',
            ),
        ),
    ),
    'NP-207': (
        'White-box receipt contract aur AI patch ka jaiza',
        'NovaPay ki review team receipt export ka tenant access aur response fields sign off karna chahti hai. NP-201 ka local diff source reference hai. AI ke review claims ko insani reviewer source aur tests se verify karta hai.',
        (
            (
                'Source aur contract ka scope alag karein',
                'NP-201 ke proposal aur candidate revision se aik field citation lein. Local source aur tests mein dekhein receipt response kahan banta hai aur authentication ya tenant membership ka saboot kahan milta hai.',
                "rg -n 'receipt|def test_' app/app.py tests/test_app.py",
                'Matches line numbers ke saath aati hain. Demo route nazar aa sakta hai. Agar receipt handler ya tenant test maujood nahi to us claim ko design-only likhein. rg ki jagah editor search bhi theek hai.',
            ),
            (
                'Expected aur observed ka muqabla karein',
                'Repo root mein `np-207_review.py` khud likhein. `sys.argv[1]` se fixture path lein aur `json.load` se cases parhein. Apni reviewed policy se decision calculate karein. Fixture ka `expected` field sirf comparison ke liye hai. Har row mein case ID, expected, observed aur match print karein.',
            ),
            (
                'Local policy replay chalayein',
                'Script run karne ke baad chaar IDs check karein. Aik extra regression mein required field missing rakhein aur expected behavior apni policy mein likhein.',
                'python3 np-207_review.py lab/novaops/assurance/np-207.json',
                'Fixture ka baseline 1 allow aur 3 deny hai. Extra regression ko alag report karein. Matching replay aap ki local policy ka evidence hai. Actual route behavior ke liye application test chahiye.',
            ),
            (
                'Generated review ka faisla dein',
                'AI ke aik claim ko supported ya pending mark karein aur line reference dein. Approved receipt fields ka scope NP-201 se compare karein. Developer ko batayein ke close karne ke liye kaunsa regression test abhi chahiye.',
            ),
        ),
    ),
    'NP-208': (
        'Frontend aur backend acceptance',
        'NovaPay ka client support console React/Vue ya doosri UI se receipt request bhejta hai. Backend implementation Python, Java/Spring ya C# mein ho sakti hai. Product owner ko aik hi security contract chahiye.',
        (
            (
                'Existing tests ka scope dekhein',
                'Source aur test assertion dono cite karein. Test names dekhne ke liye command mein `--collect-only` add kar sakte hain.',
                '.venv/bin/python -m pytest -q tests/test_app.py',
                'Passing checks sirf selected test assertions ki tasdeeq karte hain.',
            ),
            (
                'Chaar acceptance rows map karein',
                'Fixture se expected behavior lein. Session boundary, tenant membership, unavailable dependency aur response fields ko alag trace karein. Jahan implementation maujood nahi wahan pending evidence likhein.',
            ),
            (
                'Engineer ko clear handoff dein',
                'Frontend, API aur test owner ko alag actions dein. Local regression test ya test draft mein source, expectation aur missing coverage likhein.',
            ),
        ),
    ),
    'NP-306': (
        'SOC telemetry aur AI triage ka evidence replay',
        'SOC ne Sysmon process, Suricata network, Azure audit aur Microsoft 365 audit ke fields normalize kar ke sample diya. AI draft ke claims isi timeline se confirm honge.',
        (
            (
                'Timeline build karein',
                '`np-306_review.py` khud banayein. Fixture ka path argument se lein aur JSON parse karein. Python mein case aur second se normalized events group aur sort karein. PAY-17 ke time deltas nikaalein. AI claims ko evidence ID se join karein.',
            ),
            (
                'Timing aur unsupported claim check karein',
                'Output mein detect time, response time aur unsupported draft IDs dikhayein.',
                'python3 np-306_review.py lab/novaops/assurance/np-306.json',
                'Apni script likhne ke baad chalayein. 18 second detect, 42 second respond aur D2 manual review expected hain.',
            ),
            (
                'SOC ko handoff dein',
                'Maintenance ko incident se alag rakhein jab tak join ka evidence na mile. Containment approval, incident ticket aur alert tuning ka owner dein.',
            ),
        ),
    ),
    'NP-307': (
        'Agent aur MCP tool access ki guardrail',
        'Receipt assistant document parhta hai aur MCP-style tool gateway se structured request mangta hai. Browser content aur external documents user authority carry nahi karte.',
        (
            (
                'Tool request par policy lagayein',
                '`np-307_review.py` khud banayein. Fixture ka path argument se lein aur JSON parse karein. Pure Python function mein tool name, verified caller, tenant aur budget validate karein. Fixture ke expected label ko sirf comparison ke liye use karein. Invalid field type ke do cases add karein.',
            ),
            (
                'Decision replay karein',
                'Case ID ke saath allow ya deny aur reason print karein. Is exercise mein tool execute karne ki zaroorat nahi.',
                'python3 np-307_review.py lab/novaops/assurance/np-307.json',
                'Apni script likhne ke baad chalayein. Baseline 1 allow aur 4 deny hai.',
            ),
            (
                'Runtime enforcement map karein',
                'Schema validation aur permissions application policy mein rakhein. Secrets ko trace se door rakhein. Operator alert ki condition likhein.',
            ),
        ),
    ),
    'NP-308': (
        'RAG ingest aur retrieval ki boundary',
        'NovaPay receipt index mein tenant ka approved document, doosray tenant ka doc aur unreviewed import hai. Retrieval layer downstream assistant ko sirf authorized IDs degi.',
        (
            (
                'Retrieval filter verify karein',
                '`np-308_review.py` khud banayein. Fixture ka path argument se lein aur JSON parse karein. Python mein tenant aur approved source par filter lagayein, phir limit apply karein. Missing tenant ke liye empty result assert karein.',
            ),
            (
                'IDs ko expected result se milayein',
                'Kis record ko kyun exclude kiya, IDs ke saath likhein.',
                'python3 np-308_review.py lab/novaops/assurance/np-308.json',
                'Apni script likhne ke baad chalayein. Given fixture order mein D1 expected hai. D2 aur D3 output mein nahi hone chahiye.',
            ),
            (
                'Control aur owner assign karein',
                'Tenant check server-side query mein bind karein. Unapproved source quarantine, review owner aur retest condition likhein.',
            ),
        ),
    ),
    'NP-309': (
        'SBOM aur provenance ke saath AI-assisted release gate',
        'Build team ne PayLite SBOM se do synthetic dependencies, advisory snapshot aur signed verification ka simulated result diya hai.',
        (
            (
                'Release evidence compare karein',
                '`np-309_review.py` khud banayein. Fixture ka path argument se lein aur JSON parse karein. Python mein purl se dependency aur offline advisory join karein. Candidate aur attestation subject compare karein. Changed candidate, missing scanner aur valid subject ki rows add karein.',
            ),
            (
                'Gate result verify karein',
                'Decision aur us ka sabab alag print karein.',
                'python3 np-309_review.py lab/novaops/assurance/np-309.json',
                'Apni script likhne ke baad chalayein. Given fixture mein HOLD aur ADVISORY-DEMO-1 ki aik match expected hai.',
            ),
            (
                'Policy owner ko handoff dein',
                'Scan ko read-only rakhein. Release approval aur AI triage draft ki boundaries alag likhein. SLSA provenance aur SSDF evidence ko release record se bind karein.',
            ),
        ),
    ),
}
