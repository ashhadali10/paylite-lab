"use strict";

const simRun = id => state.records["sim:" + id] || {run: 1, attempts: [], history: [], complete: false};

function renderSimulationCards() {
    const portfolio = byId("lab-portfolio");
    portfolio.replaceChildren();
    for (const lab of state.simulations) {
        const run = simRun(lab.id);
        if (!run.attempts.length && !run.history.length) continue;
        const entry = node("article");
        const task = state.career.tasks.find(item => item.id === lab.id);
        entry.append(node("h3", lab.title), node("p", waypoint(task).label, {class: "meta"}),
            link("Decision report dekhein", "#" + lab.id));
        portfolio.append(entry);
    }
}

function evidenceBrowser(lab, phase, selected) {
    const panel = node("section", null, {class: "surface", "aria-label": "Evidence desk"});
    panel.append(node("h3", "Evidence desk"),
        node("p", "Source khol kar observations note karein. Phir faislay ke saath relevant sources cite karein.", {class: "meta"}));
    const tabs = node("div", null, {class: "artifact-tabs"});
    const content = node("div", null, {"aria-live": "polite"});
    const flags = detail("Terminal command aur output ka matlab",
        "Repository root se chalayein. -m Python module run karta hai, evidence mode fixed lab fixture print karta hai, aur aakhri arguments lab aur evidence IDs hain. Sahi IDs par neeche wala output milega. Ghalat ID par usage error aayega. Yeh command live telemetry ya cloud API fetch nahi karti.");
    const cite = node("button", "", {type: "button"});
    const opened = new Set();
    const buttons = [];
    let current = phase.artifacts[0];
    function citation() {
        cite.textContent = selected.has(current.id) ? "Citation hata dein" : "Faislay mein cite karein";
        cite.setAttribute("aria-pressed", String(selected.has(current.id)));
    }
    function show(artifact) {
        current = artifact;
        opened.add(artifact.id);
        for (const [item, button] of buttons) button.setAttribute("aria-pressed", String(item === artifact));
        const logs = node("div", null, {class: "evidence-block"});
        logs.append(node("strong", artifact.title), node("pre", artifact.content));
        const command = commandBox(`python3 -m scripts.novaops_sim evidence ${lab.id} ${artifact.id}`, lab.id);
        flags.querySelector(".terminal")?.remove();
        flags.append(command);
        content.replaceChildren(node("p", artifact.description, {class: "meta"}), logs);
        citation();
    }
    for (const artifact of phase.artifacts) {
        const button = node("button", artifact.title, {type: "button", "aria-pressed": "false"});
        button.addEventListener("click", () => show(artifact));
        buttons.push([artifact, button]);
        tabs.append(button);
    }
    const citations = node("p", "Abhi koi source cite nahi hua.", {class: "meta", role: "status"});
    cite.addEventListener("click", () => {
        if (!opened.has(current.id)) return;
        if (selected.has(current.id)) selected.delete(current.id);
        else selected.add(current.id);
        citation();
        const names = phase.artifacts.filter(item => selected.has(item.id)).map(item => item.title);
        citations.textContent = names.length ? "Cite kiye gaye sources · " + names.join(", ") : "Abhi koi source cite nahi hua.";
    });
    panel.append(tabs, content, cite, citations, flags);
    show(current);
    return panel;
}

function outcomePanel(outcome) {
    const fragment = document.createDocumentFragment();
    const facts = node("dl", null, {class: "outcome-grid"});
    for (const [label, text] of outcome.rows) {
        const pair = node("div");
        pair.append(node("dt", label), node("dd", text));
        facts.append(pair);
    }
    fragment.append(node("h4", outcome.title), facts);
    if (outcome.chart) {
        const chart = node("div", null, {"aria-label": "Cohort ke 5xx, scale 0 se 30 percent"});
        for (const [label, percent] of outcome.chart) {
            const row = node("div", null, {class: "bar-row"});
            const track = node("div", null, {class: "bar-track", "aria-hidden": "true"});
            const fill = node("div", null, {class: "bar-fill"});
            fill.style.width = ((percent ?? 0) / 30) * 100 + "%";
            track.append(fill);
            row.append(node("span", label), track, node("strong", percent == null ? "—" : percent + "%"));
            chart.append(row);
        }
        fragment.append(chart);
    }
    fragment.append(node("p", outcome.note, {class: "meta"}));
    return fragment;
}

function feedbackPanel(attempt, expanded = false) {
    const box = node("section", null, {class: "surface feedback"});
    if (!attempt.expected || attempt.missing.length) box.setAttribute("data-concern", "");
    box.append(node("h3", expanded ? "Aapke faislay ka asar" : "Pichlay faislay ka asar"),
        node("p", attempt.choice, {class: "kicker"}), node("p", attempt.feedback));
    if (attempt.missing.length) box.append(node("p", "Mazeed yeh sources reference karne chahiye thay · " + attempt.missing.join(", ")));
    box.append(outcomePanel(attempt.outcome));
    return box;
}

function advanceSimulation(lab, payload, onSave, failure) {
    return save("simulation", {case: lab.id, ...payload}).then(value => {
        state.records["sim:" + lab.id] = value;
        renderOverview();
        onSave();
    }).catch(error => {
        failure.textContent = error.message;
    });
}

function decisionPanel(lab, phase, run, selected) {
    const panel = node("section", null, {class: "surface"});
    panel.append(node("h3", "Aapka faisla"), node("p", phase.task));
    const form = node("form");
    const options = node("fieldset");
    options.append(node("legend", "Action select karein"));
    for (const item of phase.options) {
        const choice = node("label", null, {class: "decision-option"});
        choice.append(node("input", null, {type: "radio", name: "choice", value: item.id, required: ""}), item.title);
        options.append(choice);
    }
    const lastPhase = run.attempts.length === lab.stages.length - 1;
    const prompt = lab.id === "NP-305" ? "Assessment note · evidence, confidence, gap aur agla owner" :
        lab.id === "NP-502" && lastPhase ? "Executive brief · finding, asar, sifarish, owner aur decision ki tareekh" :
        lastPhase ? "Handoff likhein · observation, baqi uncertainty aur next owner" :
        "Rationale likhein · kya dekha, us ka asar kya hai, aur yeh action kyun?";
    const label = node("label", prompt);
    // The written rationale is saved for peer review, alongside the scenario checks.
    label.append(node("textarea", null, {name: "rationale", minlength: 20, maxlength: 1500, required: ""}));
    const error = node("p", null, {class: "inline-error", role: "alert"});
    form.append(options, label, node("button", lab.id === "NP-305" ? "Maturity score jama karein" : "Faisla apply karein", {class: "primary-link", type: "submit"}), error);
    submit(form, async data => {
        error.textContent = "";
        await advanceSimulation(lab, {run: run.run, phase: run.attempts.length, ...data, evidence: [...selected]},
            () => {
                if (location.hash === "#" + lab.id) renderSimulation(lab, true, true);
            }, error);
    });
    const hints = detail("Ishara 1", phase.hints[0]);
    hints.append(detail("Ishara 2", phase.hints[1]));
    panel.append(form, hints, detail("Is marhalay ki theory", phase.lesson));
    return panel;
}

function runReport(lab, run) {
    const report = node("section", null, {class: "surface", "aria-label": "Decision report"});
    report.append(node("h3", "Decision report"), node("p", lab.artifact, {class: "meta"}));
    const attempts = run.attempts;
    const matched = attempts.filter(item => item.expected).length;
    report.append(node("p", `${matched}/${lab.stages.length} faislay scenario ke review criteria se match hue. Likha hua rationale peer review ke liye hai.`));
    function showAttempts(group, destination) {
        for (const [i, item] of group.attempts.entries()) {
            const step = detail(`${i + 1}. ${item.title} · ${item.expected ? "Faisla match hua" : "Dobara review"}`, item.choice);
            step.append(node("p", "Rationale · " + item.rationale),
                node("p", "Citations · " + item.evidence.join(", ")), node("p", item.feedback));
            if (item.missing.length) step.append(node("p", "Mazeed evidence · " + item.missing.join(", ")));
            step.append(outcomePanel(item.outcome));
            destination.append(step);
        }
    }
    showAttempts(run, report);
    for (const earlier of run.history) {
        const archive = detail("Purana run " + earlier.run, earlier.complete ? "Teeno faislay save hain." : "Adhoora run save hai.");
        showAttempts(earlier, archive);
        report.append(archive);
    }
    const download = node("button", "Report download karein", {type: "button"});
    download.addEventListener("click", () => {
        const header = `# ${lab.id} · ${lab.title}\n\nSynthetic simulation · run ${run.run}\n`;
        const body = attempts.map(attempt => [
            `## ${attempt.title}`, `Faisla: ${attempt.choice}`, `Rationale: ${attempt.rationale}`,
            `Evidence: ${attempt.evidence.join(", ")}`, `Feedback: ${attempt.feedback}`,
            `Review: ${attempt.expected ? "Faisla match hua" : "Dobara review"}`,
            ...(attempt.missing.length ? ["Mazeed evidence: " + attempt.missing.join(", ")] : []),
            ...attempt.outcome.rows.map(([key, value]) => `- ${key}: ${value}`),
            `Hadood: ${attempt.outcome.note}`,
        ].join("\n")).join("\n\n");
        const url = URL.createObjectURL(new Blob([header + "\n" + body], {type: "text/markdown"}));
        node("a", null, {href: url, download: `${lab.id}-run-${run.run}.md`}).click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    const retry = node("button", "Naya run shuru karein", {type: "button"});
    const error = node("p", null, {class: "inline-error", role: "alert"});
    retry.addEventListener("click", () => action(retry, () => advanceSimulation(lab, {run: run.run, restart: true}, () => {
        if (location.hash === "#" + lab.id) renderSimulation(lab, false, true);
    }, error)));
    const actions = node("div", null, {class: "sim-actions"});
    actions.append(download, retry);
    const next = nextTask();
    if (next && next.task.id !== lab.id) actions.append(node("a", "Agla qadam →", {href: taskPath(next.task), class: "primary-link"}));
    report.append(actions, error);
    return report;
}

function renderSimulation(lab, showFeedback = false, focus = false) {
    const run = simRun(lab.id);
    const root = byId("simulation");
    const phase = lab.stages[run.attempts.length];
    const title = node("h2", lab.title, {id: "active-lab-title", tabindex: "-1"});
    const mast = node("div", null, {class: "sim-mast"});
    const heading = node("div");
    const task = state.career.tasks.find(item => item.id === lab.id);
    heading.append(node("p", `${areaFor(task).title} · ${lab.id} · Run ${run.run}`, {class: "kicker"}),
        title, node("p", lab.context));
    const topology = node("div", null, {class: "system-map", "aria-label": "System flow"});
    for (const [index, label] of lab.map.entries()) {
        if (index) topology.append(node("b", "→", {"aria-hidden": "true"}));
        topology.append(node("span", label));
    }
    mast.append(heading, node("div", (phase?.clock || "Debrief") + " · Simulated", {class: "sim-clock"}), topology);
    const rail = node("ol", null, {class: "stage-rail", "aria-label": "Lab ke marhalay"});
    for (const [index, item] of lab.stages.entries()) {
        const attrs = index < run.attempts.length ? {"data-done": ""} : index === run.attempts.length ? {"aria-current": "step"} : {};
        rail.append(node("li", `${index + 1}. ${item.title}`, attrs));
    }
    root.replaceChildren(link("← Mera safar", "#today"), mast, learningBrief(lab.id), rail);
    const scope = detail("Scope aur prerequisites", lab.preflight);
    scope.append(node("p", lab.boundary));
    if (lab.id === "AI-01") scope.append(
        link("OWASP GenAI Security ki reading", "https://genai.owasp.org/llm-top-10/"), " · ",
        link("NIST AI risk management", "https://www.nist.gov/itl/ai-risk-management-framework"));
    if (lab.id === "NP-305") scope.append(link("OWASP SAMM · official model", "https://owaspsamm.org/model/"));
    if (lab.id === "NP-502") scope.append(link("OWASP Security Champions · reference", "https://owasp.org/projects/security-champions-guide"));
    root.append(scope, consultingPanel(lab.id));
    if (lab.id === "NP-502") {
        const assessment = simRun("NP-305");
        const completed = assessment.complete ? assessment : assessment.history.filter(item => item.complete).at(-1);
        const rows = completed?.attempts.at(-1)?.outcome.rows;
        const client = detail("Apna NP-305 assessment dekhein", rows ?
            rows.map(([dimension, value]) => dimension + " · " + value).join(" / ") :
            "Abhi aap ka assessment save nahi hua. Is pilot ka client brief hypothetical baseline use karta hai.");
        client.append(link("Maturity evidence aur rationale kholein", "#NP-305"));
        root.append(client);
    }
    const previous = run.attempts.at(-1);
    if (previous) root.append(feedbackPanel(previous, showFeedback));
    if (!run.complete && run.history.length) {
        const history = detail("Purane runs ka muqabla", "Is run ka outcome pehle ke faislon se compare karein.");
        for (const earlier of run.history) {
            const summary = earlier.attempts.map(item => item.choice).join(" → ");
            const row = detail("Run " + earlier.run, summary);
            const last = earlier.attempts.at(-1);
            if (last) row.append(outcomePanel(last.outcome));
            history.append(row);
        }
        root.append(history);
    }
    if (run.complete) {
        root.append(runReport(lab, run));
    } else if (showFeedback) {
        const next = node("button", "Agla marhala kholein →", {type: "button", class: "primary-link"});
        next.addEventListener("click", () => renderSimulation(lab, false, true));
        root.append(next);
    } else {
        const selected = new Set();
        const columns = node("div", null, {class: "sim-columns"});
        columns.append(evidenceBrowser(lab, phase, selected), decisionPanel(lab, phase, run, selected));
        root.append(columns);
    }
    if (focus) {
        const target = showFeedback ? root.querySelector(".feedback h3") : title;
        target.setAttribute("tabindex", "-1");
        target.focus();
    }
}
