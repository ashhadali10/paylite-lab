"use strict";

const byId = id => document.getElementById(id);
const message = byId("message");
let state;

const statusLabels = {
    "Not started": "Abhi shuru nahi hua", "In progress": "Kaam jaari hai",
    "Submitted": "Jama ho gaya", "Manual review required": "Manual review darkaar",
    "Completed with limitations": "Hadood ke saath mukammal",
    "Automatically verified (fixture only)": "Fixture ka automatic check pass",
    "Implemented": "Tayyar", "Planned": "Mansoobay mein"
};
const labelFor = value => statusLabels[value] || value;
const today = () => new Date().toISOString().slice(0, 10);
const dueMissions = () => state.missions.filter(m => !record("recall", m.id).due || record("recall", m.id).due <= today());

function node(tag, text, attrs = {}) {
    const element = document.createElement(tag);
    if (text != null) element.textContent = text;
    for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
    return element;
}

function link(text, href) {
    return node("a", text, {href});
}

function record(action, id) {
    return state.records[id ? action + ":" + id : action] || {};
}

async function request(path, options) {
    const response = await fetch(path, options);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request poori nahi hui");
    return data;
}

async function save(action, data) {
    return request("/api/novaops/" + action, {
        method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
    });
}

function action(button, run) {
    button.disabled = true;
    run().catch(error => { message.textContent = error.message; })
        .finally(() => { button.disabled = false; });
}

function submit(form, handler) {
    form.addEventListener("submit", event => {
        event.preventDefault();
        action(form.querySelector('button[type="submit"], button'), () => handler(Object.fromEntries(new FormData(form))));
    });
}

function renderOverview() {
    renderSkills();
    renderCareer();
    renderSimulationCards();
    const portfolio = byId("portfolio");
    portfolio.replaceChildren();
    for (const m of [...state.missions, ...state.career.tasks.filter(task => state.workbooks?.[task.id])]) {
        const work = record("mission", m.id);
        const checked = record("check", m.id);
        if (!work.note && !work.evidence && !checked.at) continue;
        const task = state.career.tasks.find(item => item.id === m.id);
        const evidence = node("article");
        evidence.append(node("h3", m.title), node("p", waypoint(task).label, {class: "meta"}));
        for (const [label, text] of [["Notes", work.note], ["Evidence", work.evidence], ["Aakhri check", checked.result && checked.result + " · " + checked.at]]) {
            if (text) evidence.append(node("strong", label), node("p", text));
        }
        evidence.append(link("Ticket kholein", "#" + m.id));
        portfolio.append(evidence);
    }
    for (const id of Object.keys(state.handoffs)) {
        const review = record("handoff", id);
        if (!review.finding) continue;
        const task = state.career.tasks.find(item => item.id === id);
        const proof = node("article");
        proof.append(node("h3", task.title), node("p", waypoint(task).label, {class: "meta"}),
            node("p", "Aap ki finding · " + review.finding.impact), link("Review ka record dekhein →", "#" + id));
        if (review.signoff) proof.append(node("p", "Handoff · " + review.signoff.note));
        portfolio.append(proof);
    }
    const triage = record("triage");
    if (triage.results) {
        const sample = node("article");
        sample.append(node("h3", "NP-102 · Scanner triage"), node("p", `${triage.score}/${triage.results.length} faislay sample ke mutabiq. Rationale ka manual review chahiye.`), link("Triage dobara dekhein", "#triage"));
        portfolio.append(sample);
    }
    const placement = record("placement");
    if (!portfolio.childElementCount && !state.simulations.some(lab => simRun(lab.id).attempts.length || simRun(lab.id).history.length)) {
        portfolio.append(node("p", "Abhi koi practice evidence save nahi hua.", {class: "meta"}));
    }
    if (placement.weak?.length) {
        const area = node("p", "Dobara practice karein · ");
        for (const id of placement.weak) area.append(link(id, "#" + id), " ");
        portfolio.prepend(area);
    }
}

function detail(label, text) {
    const part = node("details");
    part.append(node("summary", label), node("p", text));
    return part;
}

function commandBox(command, mission) {
    const box = node("div", null, {class: "terminal"});
    const code = node("code", command);
    const pre = node("pre");
    pre.append(code);
    const copy = node("button", "Command copy karein", {type: "button"});
    copy.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(command);
            message.textContent = mission + " command copy ho gayi.";
        } catch {
            const range = document.createRange();
            range.selectNodeContents(code);
            const selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
            message.textContent = "Command select ho gayi. Copy ke liye Ctrl+C ya Command+C dabayein.";
        }
    });
    const toolbar = node("div", null, {class: "command-toolbar"});
    toolbar.append(node("strong", "Terminal"), copy);
    box.append(toolbar, pre);
    return box;
}

function labJump(label, id) {
    const button = node("button", label, {type: "button", class: "lab-jump"});
    button.addEventListener("click", () => {
        const target = byId(id);
        target.focus({preventScroll: true});
        target.scrollIntoView({block: "start"});
    });
    return button;
}

function instructionText(text) {
    const paragraph = node("p");
    text.split(/(`[^`]+`)/).forEach(part => {
        if (part.startsWith("`")) paragraph.append(node("code", part.slice(1, -1)));
        else paragraph.append(part);
    });
    return paragraph;
}

function learningBrief(id) {
    const [role, prerequisite, prior, concept, first, followup, evidence] = state.briefs[id];
    const task = findTask(id);
    const workbook = state.workbooks[id];
    const lesson = state.missions.find(mission => mission.id === id);
    const panel = node("section", null, {class: "surface learning-brief"});
    const background = detail("Prerequisites aur pichlay kaam ke references", prerequisite);
    background.append(node("p", prior));
    if (task.requires.length) {
        const reviews = node("ul");
        for (const id of task.requires) {
            const previous = findTask(id);
            const item = node("li");
            item.append(link(previous.title, taskPath(previous)));
            reviews.append(item);
        }
        background.append(reviews);
    }
    panel.append(node("p", role, {class: "lab-role"}), node("h2", "Maqsad"),
        instructionText(task.task));
    if (workbook) panel.append(instructionText(workbook[1]));
    panel.append(background);

    if (lesson) {
        panel.append(node("h3", "Yahan se shuru karein"), instructionText(first),
            labJump("Kaam ke marhalay dekhein ↓", id + "-steps"));
    } else {
        const steps = node("ol", null, {class: "lab-steps"});
        const command = state.first_commands[id] || [];
        const instructions = workbook ? workbook[2] : [["Evidence ka jaiza lein", followup]];
        for (const [title, text, commandText, explanation] of [["Yahan se shuru karein", first, ...command], ...instructions]) {
            const item = node("li");
            item.append(node("h3", title), instructionText(text));
            if (commandText) item.append(commandBox(commandText, id), instructionText(explanation));
            steps.append(item);
        }
        panel.append(node("h2", "Kaam ke marhalay"), steps);
    }

    const deliverable = node("div", null, {class: "lab-deliverable"});
    deliverable.append(node("h3", "Kya jama karein"), instructionText(evidence));
    if (workbook) deliverable.append(labJump("Apna evidence likhein ↓", id + "-evidence"));
    panel.append(deliverable);
    const guidance = Object.hasOwn(state.handoffs, id)
        ? "Proposed diff aur revised diff mein wohi field ya rule compare karein. Finding ko sirf us waqt close karein jab retest usi revision aur requirement ko cover karta ho. Aik aisa result likhein jis par aap changes request karenge."
        : state.simulations.some(lab => lab.id === id)
        ? "Faisla submit karne se pehle expected outcome likhein. Observed outcome dekh kar batayein ke kaunsa evidence aap ki prediction ko support karta hai aur kis observation par aap faisla badlenge."
        : "Input ka reference, expected behavior aur observed result alag likhein. Agar sirf design review hua hai to runtime result pending rakhein. Follow-up ke liye owner aur acceptance condition dein.";
    const theory = detail("Concept aur reviewer ki reasoning", concept);
    theory.append(instructionText(guidance));
    panel.append(theory);
    return panel;
}

function lessonStep(step, index, mission) {
    const panel = node("details", null, {class: "work-step"});
    panel.open = index === 0 || record("preferences").mode === "deep";
    panel.append(node("summary", `Marhala ${index + 1} · ${step.title}`));
    const body = node("div", null, {class: "step-body"});
    function paragraph(label, text) {
        body.append(node("h4", label), instructionText(text));
    }
    paragraph("Kyun", step.why);
    paragraph("Kya karein", step.task);
    if (step.command) {
        body.append(commandBox(step.command, mission));
        paragraph("Command aur flags", step.flags);
    }
    paragraph("Kaisa output aayega", step.expect);
    paragraph("Agar result alag ho", step.troubleshoot);
    paragraph("Evidence save karein", step.evidence);
    if (step.deeper) body.append(detail("Deep dive", step.deeper));
    panel.append(body);
    return panel;
}

function missionPanel(m) {
    const pane = node("article", null, {id: m.id, class: "mission", tabindex: "-1"});
    const task = state.career.tasks.find(item => item.id === m.id);
    pane.append(link("← Level workspace", levelPath(levelFor(m.id))));
    const intro = node("div", null, {class: "mission-intro"});
    intro.append(node("p", areaFor(task).title + " · " + m.id, {class: "path-eyebrow"}),
        node("h2", m.title),
        node("p", `${m.team} · ${m.minutes} minute · ${m.scope}`, {class: "meta"}), node("p", m.context),
        node("p", m.why), node("p", m.objective), node("p", "Prerequisites · " + m.prerequisites),
        node("p", m.safety), node("p", "Jama karne ka kaam · " + task.evidence, {class: "brief-proof"}));
    const job = state.competencies.filter(row => row[3].split(", ").includes(m.id));
    intro.append(detail("Job mein kahan kaam aata hai", job.map(row => row[1]).join(". ")));
    pane.append(intro, learningBrief(m.id), consultingPanel(m.id), node("h3", "Kaam ke marhalay", {id: m.id + "-steps", tabindex:"-1"}));
    m.lesson.forEach((step, index) => pane.append(lessonStep(step, index, m.id)));
    for (const [label, key] of [["System ka naqsha", "architecture"], ["Zaroori concepts", "concepts"],
        ["Risk ki misaal", "risk"], ["Masla aaye to", "troubleshooting"], ["Kaam ka check", "verification"],
        ["Kya evidence rakhna hai", "evidence"], ["Rollback aur safai", "cleanup"],
        ["Manager ko chhota update", "executive"], ["Agla marhala", "next"]]) pane.append(detail(label, m[key]));
    const first = detail("Ishara 1", m.hints[0]);
    first.append(detail("Ishara 2", m.hints[1]));
    pane.append(first);
    pane.append(detail("Misaali evidence ka format",
        "Observation · source ya check ka reference. Asar · kaunsa business kaam affect hota hai. Faisla · proposed control, owner aur retest. Hadood · abhi kaunsa claim confirm nahi hua."));
    if (m.reading) pane.append(link(...m.reading));
    if (m.id === "NP-102") pane.append(link("Scanner triage ki lab kholein →", "#triage"));
    const checkResult = node("p", "", {role: "status"});
    const showResult = () => {
        const check = record("check", m.id);
        checkResult.textContent = check.at ? `${check.result} · ${check.file} · ${check.criterion} · ${check.at}` : "";
    };
    if (state.checks[m.id]) {
        const check = node("button", "Local check chalayein", {type: "button"});
        check.addEventListener("click", () => action(check, async () => {
            state.records["check:" + m.id] = await save("check", {mission: m.id});
            showResult();
            renderOverview();
        }));
        pane.append(check, checkResult);
        showResult();
    } else pane.append(node("p", "Is kaam ki tasdeeq ke liye manual review chahiye."));
    const form = node("form");
    const select = node("select", null, {name: "status"});
    const work = record("mission", m.id);
    for (const value of state.statuses) select.append(node("option", labelFor(value), {value}));
    select.value = work.status || "Not started";
    const statusLabel = node("label", "Apne kaam ka status ");
    statusLabel.append(select);
    form.append(statusLabel);
    for (const [name, label] of [["note", "Notes aur apne alfaaz mein samjhayein"], ["evidence", "Evidence aur uski hadood"]]) {
        const field = node("label", label);
        const input = node("textarea", null, {name, maxlength: 10000});
        input.value = work[name] || "";
        field.append(input);
        form.append(field);
    }
    const savedState = node("div", null, {role: "status", class: "mission-saved"});
    form.append(node("button", "Kaam save karein"), savedState);
    submit(form, async data => {
        state.records["mission:" + m.id] = await save("mission", {...data, mission: m.id});
        renderOverview();
        savedState.replaceChildren(node("p", labState(task).label));
    });
    pane.append(form);
    return pane;
}

function recallCard(m) {
    const card = detail(m.id + " · " + m.recall, "Pehle jawab apne alfaaz mein dein, phir model answer kholein.");
    card.append(detail("Misaali jawab", m.answer));
    const due = node("p");
    const refresh = () => {
        const entry = record("recall", m.id);
        const today = new Date().toISOString().slice(0, 10);
        due.textContent = entry.due ? (entry.due <= today ? "Dobara yaad karein · " : "Agla review · ") + entry.due : "Dobara yaad karein";
    };
    card.append(due);
    for (const [rating, title] of [["again", "Dobara practice"], ["recalled", "Yaad tha"]]) {
        const button = node("button", title, {type: "button"});
        button.addEventListener("click", () => action(button, async () => {
            state.records["recall:" + m.id] = await save("recall", {mission: m.id, rating});
            refresh();
            renderOverview();
        }));
        card.append(button);
    }
    refresh();
    return card;
}

function renderScore() {
    const placement = record("placement");
    const score = byId("score");
    score.replaceChildren();
    if (placement.score == null) return;
    score.append(`Score ${placement.score}/${state.placement.length}. `);
    if (placement.weak.length) {
        score.append("Dobara dekhein ");
        for (const id of placement.weak) score.append(link(id, "#" + id), " ");
    } else score.append("NP-101 se shuru karein aur har faisla apne alfaaz mein samjhayein.");
}

function triagePanel() {
    const panel = node("section", null, {id: "triage", class: "surface", tabindex: "-1"});
    panel.append(link("← Level workspace", levelPath(levelFor("TRIAGE"))),
        node("h2", "Scanner report ki jaanch"), learningBrief("TRIAGE"),
        node("p", "Yeh teen synthetic alerts hain. Har alert ke liye action aur apna reason likhein. Tool ka severity label akela release decision ke liye kaafi nahi."),
        consultingPanel("TRIAGE"));
    const form = node("form");
    const output = node("div", null, {role: "status"});
    function feedback() {
        const result = record("triage");
        if (!result.results) return;
        output.replaceChildren(node("p", `${result.score}/${state.triage.length} faislay sample se match hue. Apna reason aur owner manual review mein explain karein.`));
        for (const item of result.results) output.append(node("p", item.id + " · " +
            (item.matched ? "Faisla match hua. " : "Faisla dobara dekhein. ") + item.feedback, {class: "result"}));
    }
    state.triage.forEach((item, index) => {
        const group = node("fieldset");
        group.append(node("legend", `${item.id} · ${item.title} · ${item.source}`), node("p", item.signal));
        const choice = node("select", null, {name: "decision" + index, required: ""});
        for (const [value, text] of [["", "Faisla select karein"], ["block", "Release rokein aur fix mangain"], ["close", "False positive document karein"], ["investigate", "Mazeed evidence mangain"]]) choice.append(node("option", text, {value}));
        const reason = node("textarea", null, {name: "reason" + index, maxlength: 1000, required: ""});
        const saved = record("triage").results?.[index];
        choice.value = saved?.decision || "";
        reason.value = saved?.reason || "";
        const decisionLabel = node("label", "Faisla ");
        decisionLabel.append(choice);
        const reasonLabel = node("label", "Kyun? Evidence, asar aur owner likhein");
        reasonLabel.append(reason);
        group.append(decisionLabel, reasonLabel);
        form.append(group);
    });
    form.append(node("button", "Apne faislay check karein"), output);
    submit(form, async data => {
        const answers = state.triage.map((_, i) => ({decision: data["decision" + i], reason: data["reason" + i]}));
        state.records.triage = await save("triage", {answers});
        feedback();
        renderOverview();

    });
    feedback();
    panel.append(form);
    return panel;
}

function renderSkills() {
    byId("skills").replaceChildren();
    for (const [name, task, theory, ids, evidence, assessment] of state.competencies) {
        const area = detail(name, task + ". " + theory + ".");
        const refs = node("p", "Mashq · ");
        const tasks = ids.split(", ").map(id => state.career.tasks.find(task => task.id === id));
        for (const task of tasks.filter(Boolean)) {
            refs.append(link(task.id, taskPath(task)), " (" + waypoint(task).label + ") ");
        }
        area.append(refs, node("p", "Evidence · " + evidence), node("p", "Jaiza · " + assessment));
        byId("skills").append(area);
    }
}

function renderReferenceMaterial() {
    for (const paper of state.academy.research) {
        const card = detail(paper.title, paper.focus);
        card.append(node("p", paper.experiment), link("Asal research parhein", paper.url));
        const form = node("form");
        const label = node("label", "Source ki claim, hadood aur PayLite se taalluq");
        const note = node("textarea", null, {name: "response", maxlength: 5000});
        note.value = paper.response || "";
        label.append(note);
        form.append(label, node("button", "Research note save karein"));
        submit(form, async data => {
            await request("/api/academy/research/" + paper.week, {
                method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
            });
            message.textContent = "Research note save ho gaya.";
        });
        card.append(form);
        byId("research").append(card);
    }
    const archive = byId("prior-work");
    const legacy = state.academy.tickets.filter(ticket => ticket.status !== "queued" || ticket.note || ticket.evidence_count);
    for (const ticket of legacy) {
        const area = detail(ticket.id + " · " + ticket.title, ticket.note || "Purana ticket record");
        area.append(node("p", `Purana status · ${ticket.status} · Evidence entries: ${ticket.evidence_count}`));
        area.addEventListener("toggle", async () => {
            if (!area.open || area.dataset.loaded || !ticket.evidence_count) return;
            try {
                for (const row of await request("/api/academy/evidence/" + ticket.id)) {
                    area.append(node("strong", row.label), node("p", row.body));
                }
                area.dataset.loaded = "true";
            } catch (error) { message.textContent = error.message; }
        });
        archive.append(area);
    }
    try {
        const old = JSON.parse(localStorage.getItem("northstar-state"));
        const notes = Array.isArray(old?.notes) ? old.notes : [];
        const events = Array.isArray(old?.events) ? old.events : [];
        for (const note of notes) archive.append(detail(note.term, note.meaning));
        for (const event of events) archive.append(node("p", event));
        for (const [day, ids] of Object.entries(old?.planner || {})) {
            if (Array.isArray(ids) && ids.length) {
                const titles = ["Pipeline security", "Identity federation", "Infrastructure policy", "Threat modeling", "Evidence and verification", "Detection and response", "Supply chain integrity"];
                archive.append(node("p", day + " · " + ids.map(id => titles[Number(id.slice(1))] || id).join(", ")));
            }
        }
    } catch {
        archive.append(node("p", "Is browser ka purana planner khul nahi saka. Archive link se check karein."));
    }
    if (!archive.childElementCount) archive.append(node("p", "Is workspace mein abhi koi purana saved kaam nahi mila."));
}

function workbookPanel(task) {
    const panel = node("article", null, {id:task.id, class:"mission", tabindex:"-1"});
    panel.append(link("← Level workspace", levelPath(levelFor(task.id))), node("p", "Likhi hui mashq · Manual review", {class:"path-eyebrow"}),
        node("h2", task.title), learningBrief(task.id));
    const form = node("form", {class: "workbook-evidence"});
    const field = node("label", "Apna review note aur evidence");
    const input = node("textarea", null, {name:"evidence", maxlength:"10000", required:""});
    const saved = record("mission", task.id);
    input.value = saved.evidence || "";
    field.append(input);
    const feedback = node("div", "", {role:"status"});
    const draft = node("button", "Ab tak ka kaam save karein", {type:"button"});
    async function storeAnswer(status) {
        state.records["mission:" + task.id] = await save("mission", {mission:task.id, status, evidence:input.value});
        renderOverview();
        feedback.replaceChildren(node("p", status === "In progress" ? "Kaam save ho gaya." : "Jawab jama ho gaya. Is ki tasdeeq manual review se hogi."));

    }
    draft.onclick = () => action(draft, () => storeAnswer("In progress"));
    form.append(field, draft, node("button", "Review ke liye jama karein", {type:"submit"}), feedback);
    submit(form, () => storeAnswer("Manual review required"));
    panel.append(node("h3", "Evidence save karein", {id: task.id + "-evidence", tabindex:"-1"}), form);
    return panel;
}

function showLocation() {
    const hash = location.hash.slice(1);
    const taskLevel = levelFor(labIdFromHash(hash));
    const workspace = state.training_levels.find(level => level.id === hash);
    const lab = state.simulations.find(item => item.id === hash);
    const areaLink = state.career.areas.find(area => hash === "area-" + area.id);
    const handoff = Object.hasOwn(state.handoffs, hash);
    const triage = hash === "triage";
    const active = (state.workbooks?.[hash] || state.missions.some(m => m.id === hash)) ? hash : null;
    const groups = {learn: "today", glossary: "roadmap", review: "evidence", archive: "evidence",
        today: "today", tickets: "tickets", roadmap: "roadmap", evidence: "evidence",
        "career-role": "evidence", "career-diagnostic": "evidence"};
    const section = workspace ? "level" : lab || handoff || triage || active || areaLink ? "tickets" :
        hash.startsWith("path-") ? "roadmap" : groups[hash] || "today";
    for (const view of ["today", "level", "roadmap", "tickets", "evidence"]) byId("view-" + view).hidden = view !== section;
    for (const mission of state.missions) byId(mission.id).hidden = mission.id !== active;
    for (const id of Object.keys(state.workbooks)) byId(id).hidden = id !== active;
    byId("simulation").hidden = !lab;
    byId("handoff").hidden = !handoff;
    byId("triage-workspace").hidden = !triage;
    if (taskLevel) {
        const id = labIdFromHash(hash);
        selectedArea = areaFor(findTask(id)).id;
        if (activeLevel() === taskLevel && !labEarned(id)) {
            try { localStorage.setItem("novaops-level-position", id); } catch {}
        }
    }
    if (section === "today") renderTrainingHome();
    if (areaLink) {
        selectedArea = areaLink.id;
        byId("lab-search").value = "";
    }
    if (workspace) renderLevelWorkspace(workspace);
    if (hash === "tickets" || areaLink) renderLabDirectory();
    byId("lab-index").hidden = Boolean(lab || handoff || active || triage);
    if (lab) renderSimulation(lab);
    if (handoff) renderHandoff(hash);
    renderLabCompletion();
    const target = workspace ? byId("view-level") : lab ? byId("simulation") : handoff ? byId("handoff") : byId(hash);
    byId("learn").hidden = hash !== "learn";
    if (target?.tagName === "DETAILS") {
        target.open = true;
        if (hash === "career-diagnostic") target.parentElement.open = true;
    }
    if (hash.startsWith("path-") && target) target.closest("details").open = true;
    const home = document.querySelector("nav a[href='#today']");
    if (section === "today") home.setAttribute("aria-current", "location");
    else home.removeAttribute("aria-current");
    if (workspace) target.querySelector("h1").focus({preventScroll: true});
    else if (active || triage) target?.focus({preventScroll: true});
    if (hash === "career-role") byId("role-form").elements.role.focus({preventScroll: true});
    if (workspace || !target || ["today", "tickets", "roadmap", "evidence"].includes(hash)) window.scrollTo(0, 0);
    else target.scrollIntoView();
}

function init() {
    byId("lab-search").addEventListener("input", renderLabDirectory);
    document.querySelector(".skip").addEventListener("click", event => {
        event.preventDefault();
        byId("main").focus();
    });
    for (const [term, meaning] of Object.entries(state.glossary)) byId("track-words").append(node("dt", term), node("dd", meaning));
    initCareerRole();
    initCareerDiagnostic();
    byId("triage-workspace").append(triagePanel());
    renderOverview();
    renderReferenceMaterial();
    for (const m of state.missions) {
        byId("missions").append(missionPanel(m));
        byId("cards").append(recallCard(m));
    }
    for (const task of state.career.tasks.filter(task => state.workbooks?.[task.id])) byId("missions").append(workbookPanel(task));
    const prefs = byId("preferences");
    for (const [key, value] of Object.entries(record("preferences"))) {
        if (prefs.elements.namedItem(key)) prefs.elements.namedItem(key).value = value;
    }
    submit(prefs, async data => {
        state.records.preferences = await save("preferences", {...data, minutes: Number(data.minutes), days: Number(data.days)});
        renderOverview();
        for (const pane of document.querySelectorAll(".mission")) {
            pane.querySelectorAll(".work-step").forEach((step, i) => { step.open = i === 0 || data.mode === "deep"; });
        }
        message.textContent = "Parhai ka plan save ho gaya.";
    });
    state.placement.forEach(([, prompt, choices], i) => {
        const group = node("fieldset");
        group.append(node("legend", prompt));
        choices.forEach((choice, index) => {
            const label = node("label");
            label.append(node("input", null, {type: "radio", name: "q" + i, value: index, required: ""}), " " + choice);
            group.append(label);
        });
        byId("questions").append(group);
    });
    submit(byId("placement"), async data => {
        state.records.placement = await save("placement", {answers: state.placement.map((_, i) => Number(data["q" + i]))});
        renderScore();
        renderOverview();
    });
    renderScore();
    const reflection = byId("reflection");
    const previous = Object.keys(state.records).filter(key => key.startsWith("reflection:")).sort().at(-1);
    if (previous) reflection.append(node("p", previous.slice(11) + " · " + state.records[previous].text));
    submit(reflection, async data => {
        const saved = await save("reflection", data);
        reflection.querySelector("p")?.remove();
        reflection.append(node("p", saved.text));
        message.textContent = "Haftay ka jaiza save ho gaya.";
    });
    function search() {
        const query = byId("search").value.trim().toLowerCase();
        const matches = [];
        for (const [term, definition] of Object.entries(state.glossary)) {
            if ((term + " " + definition).toLowerCase().includes(query)) matches.push(node("li", term + " · " + definition));
        }
        for (const task of state.career.tasks) {
            const mission = state.missions.find(item => item.id === task.id);
            const searchable = [task.title, task.task, task.evidence, task.consulting.task, task.consulting.artifact,
                ...(mission?.lesson.flatMap(step => [step.title, step.task, step.command || ""]) || [])];
            if (query && searchable.join(" ").toLowerCase().includes(query)) {
                const item = node("li");
                item.append(link(task.id + " " + task.title, taskPath(task)));
                matches.push(item);
            }
        }
        for (const area of state.career.areas) {
            if (query && (area.title + " " + area.topics).toLowerCase().includes(query)) {
                const item = node("li");
                item.append(link(area.title, "#area-" + area.id));
                matches.push(item);
            }
        }
        for (const [title, context, url] of state.resources) {
            if ((title + " " + context).toLowerCase().includes(query)) {
                const item = node("li");
                item.append(link(title, url), " · " + context);
                matches.push(item);
            }
        }
        byId("results").replaceChildren(...(matches.length ? matches : [node("li", "Koi result nahi mila")]));
    }
    byId("search").addEventListener("input", search);
    search();
    byId("export").addEventListener("click", event => action(event.currentTarget, async () => {
        const data = await request("/api/novaops/export");
        const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type: "application/json"}));
        const download = node("a", null, {href: url, download: "novaops-export.json"});
        download.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }));
    message.textContent = "";
    window.addEventListener("hashchange", showLocation);
    showLocation();

}

request("/api/novaops").then(data => { state = data; init(); })
    .catch(error => { message.textContent = "Workspace khul nahi saka · " + error.message; });
