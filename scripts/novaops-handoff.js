"use strict";

let reviewRequest = 0;

function reviewDiff(text) {
    const pre = node("pre", null, {class: "review-diff", tabindex: "0", "aria-label": "Unified diff"});
    const rows = text.trimEnd().split("\n");
    for (const line of rows) {
        const type = line.startsWith("+++") || line.startsWith("---") || line.startsWith("@@") ? "meta" :
            line.startsWith("+") ? "add" : line.startsWith("-") ? "remove" : "context";
        pre.append(node("span", line + "\n", {"data-line": type}));
    }
    return pre;
}

function reviewSourcePanel(ticket, revision) {
    const before = revision ? "proposal" : "base";
    const after = revision ? "revision" : "proposal";
    const panel = node("section", null, {class: "review-panel", "aria-label": "Local pull request ka change"});
    const head = node("div", null, {class: "review-panel-head"});
    head.append(node("h3", ticket.file), node("code", revision ? "proposal → developer-revision" : "main → " + ticket.branch));
    panel.append(head);
    const views = [
        ["Diff", () => reviewDiff(revision ? ticket.revision_diff : ticket.proposal_diff)],
        ["JSON file", () => node("pre", revision ? ticket.revised : ticket.proposal, {class: "review-code", tabindex: "0"})],
        ["Runner code", () => node("pre", ticket.code, {class: "review-code", tabindex: "0"})],
    ];
    const toggles = node("div", null, {class: "review-switches", role: "group", "aria-label": "Code dekhne ka tareeqa"});
    const active = node("div", null, {class: "review-source"});
    for (const [i, [title, view]] of views.entries()) {
        const button = node("button", title, {type: "button", "aria-pressed": String(i === 0)});
        button.addEventListener("click", () => {
            for (const item of toggles.children) item.setAttribute("aria-pressed", String(item === button));
            active.replaceChildren(view());
        });
        toggles.append(button);
    }
    active.append(views[0][1]());
    const terminal = detail("Terminal mein diff kaise parhein",
        "Repository root se command chalayein. --no-index do local files compare karta hai. -- ke baad file paths hain. - wali line pehle thi aur + wali line nayi hai. Exit 1 ka matlab files different hain. Command local files ko modify nahi karti. Real PR mein reviewer ko actual commit, owner aur approval scope confirm karna hota hai.");
    terminal.append(commandBox(`git diff --no-index -- ${ticket.path}/${before}.json ${ticket.path}/${after}.json`, ticket.id));
    panel.append(toggles, active, terminal);
    return panel;
}

function reviewRail(ticket) {
    const list = node("ol", null, {class: "review-rail", "aria-label": "PR review ke marhalay"});
    const progress = ticket.progress;
    const active = progress.signoff ? 2 : progress.finding ? 1 : 0;
    const labels = [["Security review", "Diff parhein aur apni finding jama karein."],
                    ["Developer ki revision", "Candidate diff par local checks chalayein."],
                    ["Faisla aur handoff", "Check ke hadood aur apni recommendation likhein."]];
    for (const [index, [title, task]] of labels.entries()) {
        const attrs = index === active ? {"aria-current": "step"} : index < active ? {"data-done": "true"} : {};
        const step = node("li", null, attrs);
        const copy = node("div");
        copy.append(node("strong", title), node("p", task));
        step.append(node("span", String(index + 1), {class: "review-step-number", "aria-hidden": "true"}), copy);
        list.append(step);
    }
    return list;
}

function reviewEvidence(ticket, progress) {
    const panel = node("section", null, {class: "review-panel review-evidence"});
    if (!progress.check) return panel;
    panel.append(node("h3", progress.check.passed ? "Local checks pass huay" : "Local checks mein masla mila"),
        node("p", `Platform ka check · ${progress.check.at}`, {class: "meta"}));
    if (progress.check.revision_id) panel.append(node("p", "Checked revision · " + progress.check.revision_id.slice(0, 12), {class: "path-eyebrow"}));
    if (progress.check.error) panel.append(node("p", progress.check.error, {class: "inline-error"}));
    for (const row of progress.check.checks) {
        const result = node("article", null, {class: "review-result"});
        result.append(node("span", row.passed ? "Pass" : "Fail", {class: "path-status", "data-kind": row.passed ? "done" : "review"}),
            node("div", row.title), node("span", "Mila · " + row.observed), node("span", "Expected · " + row.expected));
        panel.append(result);
    }
    panel.append(node("p", "Automated check ka scope revised local fixture hai. Aapki risk reasoning aur production readiness peer review mein assess hongi.", {class: "meta"}));
    return panel;
}

function handoffUpdates(ticket) {
    const panel = node("section", null, {class: "review-panel review-log", "aria-label": "Team aur learner ka timeline"});
    panel.append(node("h3", "Review ka record"));
    const timeline = node("ol");
    function entry(actor, body) {
        const item = node("li");
        item.append(node("strong", actor), node("p", body));
        timeline.append(item);
    }
    entry(ticket.author + " · Fictional " + ticket.role, ticket.prepared);
    if (ticket.progress.finding) {
        entry("Aap · Security Engineer", Object.values(ticket.progress.finding).join(" · "));
        entry(ticket.author + " · Simulated revision", ticket.revision_message);
    }
    if (ticket.progress.check) entry("Platform · Local verification", ticket.progress.check.passed ?
        "Displayed revision par tamam fixture checks pass huay." : "Kam az kam aik fixture check fail hua.");
    if (ticket.progress.signoff) entry("Aap · Review handoff", ticket.progress.signoff.note);
    panel.append(timeline);
    return panel;
}

function buildHandoff(ticket) {
    const progress = ticket.progress;
    const root = byId("handoff");
    const revision = Boolean(progress.finding);
    const mast = node("div", null, {class: "review-mast"});
    mast.append(node("p", `${ticket.id} · Aap Security Engineer hain`, {class: "path-eyebrow"}),
        node("h2", ticket.title, {tabindex: "-1"}),
        node("p", ticket.why),
        node("p", `${ticket.repo} · ${ticket.minutes} minute · Read-only fixture review`, {class: "meta"}));
    const columns = node("div", null, {class: "review-columns"});
    const work = node("div", null, {class: "review-work"});
    const notes = node("aside", null, {class: "review-notes", "aria-label": "Theory aur ishare"});
    const brief = node("section", null, {class: "review-panel review-brief"});
    brief.append(node("p", `${ticket.author} · ${ticket.role} · Simulated team`, {class: "path-eyebrow"}),
        node("h3", "Team ne kya tayyar kiya"), node("p", ticket.prepared),
        node("h3", "Aap ka kaam"), node("p", ticket.responsibility), reviewRail(ticket));

    const theory = detail("Theory, scope aur files", ticket.theory);
    theory.append(node("p", ticket.scope), node("code", ticket.path + "/"));
    for (const [title, context] of ticket.context) {
        const snippet = node("div", null, {class: "review-context"});
        snippet.append(node("strong", title), node("p", context));
        theory.append(snippet);
    }
    if (ticket.id === "NP-301") theory.append(link("AWS Block Public Access", "https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html"), " · ", link("Terraform plan JSON", "https://developer.hashicorp.com/terraform/internals/json-format"));
    const flow = node("p", ticket.flow.join(" → "), {class: "review-flow"});
    work.append(flow, reviewSourcePanel(ticket, revision), handoffUpdates(ticket));
    notes.append(theory, detail("Ishara", ticket.hint), consultingPanel(ticket.id));
    if (ticket.id === "NP-304") theory.append(
        link("NIST SSDF · lifecycle reading", "https://csrc.nist.gov/pubs/sp/800/218/final"));

    async function update(step, data, error) {
        error.textContent = "";
        try {
            state.records["handoff:" + ticket.id] = await save("handoff", {case: ticket.id, step, ...data});
            renderOverview();
            if (location.hash === "#" + ticket.id) await renderHandoff(ticket.id, true);
        } catch (failure) {
            error.textContent = failure.message;
        }
    }

    const actionPanel = node("section", null, {class: "review-panel review-action", tabindex: "-1"});
    const jump = node("button", !revision ? "Apni finding likhein ↓" :
        progress.signoff ? "Mera handoff ↓" : progress.check ? "Review ka faisla likhein ↓" : "Revision verify karein ↓",
        {type: "button", class: "primary-link"});
    jump.addEventListener("click", () => actionPanel.focus());
    mast.append(jump);
    const error = node("p", null, {class: "inline-error", role: "alert"});
    if (!revision) {
        const form = node("form");
        actionPanel.append(node("h3", "Apni finding likhein"),
            node("p", "Diff ki aik specific line ya key cite karein. Phir apna proposed check likhein.", {class: "meta"}));
        for (const [name, label] of ticket.fields) {
            const field = node("label", label);
            field.append(node("textarea", null, {name, minlength: "12", maxlength: "1600", required: ""}));
            form.append(field);
        }
        form.append(node("button", "Finding jama karein", {type: "submit", class: "primary-link"}), error);
        submit(form, data => update("finding", data, error));
        actionPanel.append(form);
    } else {
        actionPanel.append(node("p", `${ticket.author} · Simulated revision`, {class: "path-eyebrow"}),
            node("h3", "Revision ko verify karein"), node("p", ticket.revision_message));
        const check = node("button", progress.check ? "Local checks dobara chalayein" : "Local checks chalayein", {type: "button"});
        check.addEventListener("click", () => action(check, () => update("check", {}, error)));
        const terminal = detail("Verification command aur output",
            "Repository root se run karein. -m local Python module chalata hai, check verifier action hai aur ticket ID fixed fixture select karta hai. JSON mein expected aur observed compare karein. Exit 0 tamam checks pass, exit 1 kam az kam aik case fail. Command network call aur file change nahi karti. Production mein same revision ko actual integration aur approval gates se guzarna hota hai.");
        terminal.append(commandBox(`python3 -m scripts.novaops_handoff check ${ticket.id}`, ticket.id));
        actionPanel.append(check, terminal, error);
        if (progress.check) work.append(reviewEvidence(ticket, progress));
        if (progress.check && !progress.signoff) {
            const form = node("form");
            const choice = node("select", null, {name: "outcome", required: ""});
            choice.append(node("option", "Faisla select karein", {value: ""}),
                node("option", "Local revision accept karein", {value: "accept"}),
                node("option", "Mazeed changes request karein", {value: "request_changes"}));
            const label = node("label", "Review ka faisla ");
            label.append(choice);
            const note = node("label", ticket.handoff);
            note.append(node("textarea", null, {name: "note", minlength: "20", maxlength: "2500", required: ""}));
            const signoffError = node("p", null, {class: "inline-error", role: "alert"});
            form.append(label, note, node("button", "Handoff save karein", {type: "submit", class: "primary-link"}), signoffError);
            submit(form, data => update("signoff", data, signoffError));
            actionPanel.append(form);
        } else if (progress.signoff) {
            const nextId = {"NP-201": "NP-202", "NP-202": consultingRole() ? "NP-304" : "NP-303", "NP-304": "NP-305"}[ticket.id];
            const next = state.career.tasks.find(task => task.id === nextId);
            const accepted = progress.signoff.outcome === "accept";
            actionPanel.append(node("p", accepted ? "Aap ka local review handoff save ho gaya." : "Aap ki changes request save ho gayi.", {class: "result"}));
            if (!accepted) {
                const correction = node("form");
                const note = node("label", "Naya handoff note · kis evidence par faisla badla?");
                note.append(node("textarea", null, {name: "note", minlength: "20", maxlength: "2500", required: ""}));
                const fail = node("p", null, {class: "inline-error", role: "alert"});
                correction.append(note, node("button", "Local revision accept karein", {type: "submit", class: "primary-link"}), fail);
                submit(correction, data => update("signoff", {...data, outcome: "accept"}, fail));
                actionPanel.append(correction);
            } else if (next) actionPanel.append(node("a", "Agla · " + next.title + " →", {href: taskPath(next), class: "primary-link"}));
            else actionPanel.append(node("a", "Evidence aur taraqqi dekhein →", {href: "#evidence", class: "primary-link"}));
        }
    }
    columns.append(brief, notes, work, actionPanel);
    root.replaceChildren(link("← Security Labs", "#tickets"), mast, columns);
}

async function renderHandoff(id, focus = false) {
    const sequence = ++reviewRequest;
    const root = byId("handoff");
    root.replaceChildren(node("p", "Local PR khul rahi hai…", {role: "status"}));
    try {
        const ticket = await request("/api/novaops/handoff/" + id);
        if (sequence !== reviewRequest || location.hash !== "#" + id) return;
        buildHandoff(ticket);
        if (focus) root.querySelector(".review-mast h2").focus();
    } catch (error) {
        if (sequence !== reviewRequest || location.hash !== "#" + id) return;
        const retry = node("button", "Dobara kholein", {type: "button"});
        retry.addEventListener("click", () => renderHandoff(id, true));
        root.replaceChildren(link("← Security Labs", "#tickets"), node("p", error.message, {role: "alert"}), retry);
    }
}
