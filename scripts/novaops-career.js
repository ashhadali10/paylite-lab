"use strict";

let selectedArea;

const taskPath = task => "#" + (task.id === "TRIAGE" ? "triage" : task.available ? task.id : "path-" + task.id);
const areaFor = task => state.career.areas.find(area => area.id === task.area);
const selectedRole = () => state.career.roles.find(role => role.id === record("role").id) || state.career.roles[0];
const currentRoleAreas = () => selectedRole().areas.length ? selectedRole().areas : state.career.areas.map(area => area.id);
const consultingRole = () => selectedRole().id === state.career.consulting.role;

function consultingPanel(id) {
    const task = state.career.tasks.find(item => item.id === id);
    const note = task.consulting;
    const panel = detail("DevSecOps consulting mein istemal", note.task);
    panel.classList.add("consulting-note");
    panel.open = consultingRole();
    const skills = node("p", "Zimmedari · ", {class: "meta"});
    const labels = state.career.consulting.capabilities.filter(([key]) => note.skills.includes(key)).map(([, title]) => title);
    skills.append(labels.join(" · "));
    panel.append(skills, node("p", "Client ko evidence · " + note.artifact),
        node("p", "Review ka sawal · " + note.review));
    return panel;
}

function waypoint(task) {
    if (!task.available) return {kind: "planned", label: "Mansoobay mein"};
    if (Object.hasOwn(state.handoffs, task.id)) {
        const review = record("handoff", task.id);
        if (review.signoff?.outcome === "accept" && review.check?.passed) return {kind: "done", label: "Local check pass · handoff save"};
        if (review.signoff?.outcome === "request_changes") return {kind: "review", label: "Changes request save"};
        if (review.check?.passed) return {kind: "active", label: "Check pass · handoff likhein"};
        if (review.finding) return {kind: "active", label: "Finding jama · revision verify karein"};
    } else if (task.id === "TRIAGE") {
        const entry = record("triage");
        if (entry.score === state.triage.length) return {kind: "done", label: "Sample check pass"};
        if (entry.results) return {kind: "review", label: "Faislay dobara dekhein"};
    } else if (state.simulations.some(lab => lab.id === task.id)) {
        const run = simRun(task.id);
        const passed = [run, ...run.history].some(entry => entry.complete &&
            entry.attempts.every(attempt => attempt.expected && !attempt.missing.length));
        if (passed) return {kind: "done", label: "Scenario check pass"};
        if (run.complete || run.history.some(entry => entry.complete)) return {kind: "review", label: "Report save · dobara practice karein"};
        if (run.attempts.length) return {kind: "active", label: "Practice jaari hai"};
    } else {
        const progress = record("mission", task.id);
        const checked = record("check", task.id);
        const submitted = ["Submitted", "Manual review required", "Completed with limitations"].includes(progress.status);
        if (submitted && progress.evidence?.trim()) {
            if (state.checks[task.id] && !checked.passed) return {kind: "review", label: "Evidence jama · fixture check baqi"};
            return {kind: "done", label: state.checks[task.id] ? "Fixture pass · evidence jama" : "Evidence jama · manual review"};
        }
        if (checked.passed) return {kind: "active", label: "Fixture pass · evidence jama karein"};
        if ((progress.status && progress.status !== "Not started") || checked.at) return {kind: "active", label: "Kaam jaari hai"};
    }
    return {kind: "ready", label: "Shuru karein"};
}

function nextTask() {
    const role = selectedRole();
    const order = role.areas.length ? role.areas : currentRoleAreas();
    const tasks = state.career.tasks;
    const incomplete = tasks.filter(task => task.available && order.includes(task.area) && waypoint(task).kind !== "done");
    if (consultingRole()) {
        const ranks = new Map(state.career.consulting.sequence.map((id, index) => [id, index]));
        incomplete.sort((a, b) => (ranks.get(a.id) ?? ranks.size) - (ranks.get(b.id) ?? ranks.size));
    } else if (role.areas.length) incomplete.sort((a, b) => order.indexOf(a.area) - order.indexOf(b.area));
    const target = incomplete[0];
    function prerequisite(task) {
        const pending = task.requires.map(id => tasks.find(item => item.id === id))
            .find(item => item?.available && waypoint(item).kind !== "done");
        return pending ? prerequisite(pending) : task;
    }
    return target && {task: prerequisite(target), target};
}

function taskState(task, label) {
    const state = waypoint(task);
    return node("span", label || state.label, {class: "path-status", "data-kind": state.kind});
}

function taskRow(task, index, current = false) {
    const row = node("li", null, {class: "path-row", id: "path-" + task.id});
    if (current) row.dataset.current = "true";
    const body = node("div");
    const heading = node("h3");
    heading.append(task.available ? link(task.title, taskPath(task)) : task.title);
    body.append(node("p", `Qadam ${index + 1} · ${areaFor(task).title.replace(" Labs", "")}`, {class: "path-eyebrow"}),
        heading, node("p", task.task), node("p", "Evidence · " + task.evidence, {class: "meta"}));
    if (task.requires.length) {
        const req = node("p", "Pehle · ", {class: "meta"});
        task.requires.forEach((id, i) => {
            if (i) req.append(" · ");
            const prerequisite = state.career.tasks.find(item => item.id === id);
            req.append(link(prerequisite.title, taskPath(prerequisite)));
        });
        body.append(req);
    }
    if (!task.available) {
        const panel = consultingPanel(task.id);
        panel.open = false;
        body.append(panel);
    }
    row.append(body, taskState(task, current ? "Aap ka agla qadam" : null));
    return row;
}

function renderCareerRoadmap(next) {
    const role = selectedRole();
    const summary = byId("roadmap-focus");
    summary.replaceChildren(node("p", `Role focus · ${role.title}`, {class: "path-eyebrow"}));
    if (next) summary.append(link("Agla qadam · " + next.task.title + " →", taskPath(next.task)));
    else summary.append(node("p", "Is focus ke available qadam poore hain. Neeche planned kaam dekhein."));
    const scope = byId("roadmap-list");
    const tasks = state.career.tasks;
    scope.replaceChildren();
    for (const level of state.career.levels) {
        const items = tasks.filter(task => task.level === level.id);
        const group = node("details", null, {class: "path-level"});
        group.open = next ? items.some(task => task.id === next.task.id) : level.id === "junior";
        const headline = node("summary");
        headline.append(node("strong", level.title), node("span", level.summary));
        const rows = node("ol", null, {class: "path-list"});
        for (const task of items) rows.append(taskRow(task, tasks.indexOf(task), next?.task.id === task.id));
        group.append(headline, rows);
        scope.append(group);
    }
}

function renderCareerHome(next) {
    const role = selectedRole();
    const spotlight = byId("spotlight");
    const plan = byId("plan");
    spotlight.replaceChildren(node("p", `Aaj ka kaam · ${role.title}`, {class: "workday-eyebrow"}));
    plan.replaceChildren();
    if (next) {
        const task = next.task;
        const level = state.career.levels.find(item => item.id === task.level);
        const mission = state.missions.find(item => item.id === task.id);
        const lab = state.simulations.find(item => item.id === task.id);
        const review = state.handoffs[task.id];
        const duration = mission?.minutes || lab?.minutes || review?.minutes || (task.id === "TRIAGE" ? 15 : null);
        const sequence = state.career.tasks.indexOf(task) + 1;
        const prepared = review?.prepared || lab?.context || {
            "NP-101": "Payments Platform ne PayLite ka source aur health test local repo mein review ke liye tayyar rakha hai.",
            "NP-102": "Release Engineering ne review-job permissions fixture aur sample scanner report tayyar ki hai.",
            "NP-103": "Cloud Platform ne release worker ki IAM policy aur expected access scope review ke liye bheja hai.",
            "TRIAGE": "Release Engineering ne teen scanner alerts aur relevant report context jama kiya hai."
        }[task.id];
        const status = waypoint(task);
        const activeText = status.kind === "ready" ? "Kaam shuru karein" : "Kaam jari rakhein";
        const reviewProgress = record("handoff", task.id);
        const responsibility = reviewProgress.check ? "Local check ka result parhein aur review handoff likhein." :
            reviewProgress.finding ? "Developer ki revised diff parhein aur local check chalayein." : task.task;
        spotlight.append(node("h1", task.title),
            node("p", `${level.title} · Qadam ${sequence} · ${areaFor(task).title.replace(" Labs", "")}${duration ? " · " + duration + " minute" : ""}`, {class: "workday-meta"}),
            node("p", review?.why || mission?.why || lab?.summary || task.task, {class: "workday-summary"}),
            node("p", responsibility, {class: "workday-action"}),
            node("a", activeText + " →", {href: taskPath(task), class: "primary-link"}));
        plan.append(taskState(task), node("h2", "Team ne kya tayyar kiya"), node("p", prepared),
            node("h2", "Aap kya jama karenge"), node("p", task.evidence));
        if (task.id !== next.target.id) plan.append(node("p", "Yeh " + next.target.title + " se pehle ka qadam hai.", {class: "meta"}));
        const previous = state.career.tasks.slice(0, sequence - 1).reverse().find(item =>
            currentRoleAreas().includes(item.area) && waypoint(item).kind === "done");
        const upcoming = state.career.tasks.slice(sequence).find(item => item.available &&
            currentRoleAreas().includes(item.area) && waypoint(item).kind !== "done");
        const links = node("div", null, {class: "workday-follow"});
        for (const [title, item] of [["Pichla covered qadam", previous], ["Is ke baad", upcoming]]) {
            if (!item) continue;
            const line = node("div");
            line.append(node("strong", title), link(item.title, taskPath(item)));
            links.append(line);
        }
        if (links.childElementCount) plan.append(links);
    } else {
        spotlight.append(node("h1", "Available practice poori"), node("p", "Apna evidence review karein ya doosra role focus choose karein."),
            node("a", "Meri taraqqi dekhein →", {href: "#evidence", class: "primary-link"}));
        plan.append(node("h2", "Evidence review"), node("p", "Saved reports se apna rationale, check aur baqi risk dobara parhein."));
    }
    const available = state.career.tasks.filter(task => task.available && currentRoleAreas().includes(task.area));
    const completed = available.filter(task => waypoint(task).kind === "done").length;
    if (available.length) {
        const progressText = `${completed} / ${available.length} qadamon ka evidence ya check`;
        const meter = node("progress", progressText, {max: available.length, value: completed, "aria-label": "Role ki practice progress"});
        plan.append(node("p", progressText, {class: "meta workday-progress"}), meter);
    }
    const practice = byId("home-practice");
    const cards = node("div", null, {class: "practice-grid"});
    for (const id of ["NP-201", "NP-204", "NP-301"]) {
        const task = state.career.tasks.find(item => item.id === id);
        const card = node("a", null, {class: "practice-card", href: taskPath(task)});
        card.append(node("span", areaFor(task).title.replace(" Labs", ""), {class: "path-eyebrow"}),
            node("strong", task.title), node("span", waypoint(task).label, {class: "meta"}));
        cards.append(card);
    }
    practice.replaceChildren(node("h2", "Seedha practice karein"), cards);
    const extras = byId("home-utilities");
    const links = [link("Role badlein", "#career-role"), link("Poora roadmap", "#roadmap"),
        link(`Recall · ${dueMissions().length} sawal`, "#review")];
    if (record("placement").score == null) links.push(link("Shuruati jaiza", "#learn"));
    extras.replaceChildren(...links);
    const prefs = record("preferences");
    if (prefs.minutes && prefs.days) {
        const budget = `Parhai · ${prefs.minutes} minute roz · ${prefs.minutes * prefs.days} minute haftay mein`;
        extras.append(node("p", prefs.goal ? budget + " · " + prefs.goal : budget, {class: "meta"}));
    }
}

function renderLabDirectory() {
    const areas = state.career.areas;
    if (!selectedArea) selectedArea = currentRoleAreas()[0];
    const active = areas.find(area => area.id === selectedArea);
    const search = byId("lab-search");
    const query = search.value.trim().toLowerCase();
    const categories = byId("lab-categories");
    const list = byId("lab-directory");
    categories.replaceChildren();
    for (const area of areas) {
        const button = node("button", area.title, {type: "button", "aria-controls": "lab-directory", "aria-pressed": String(!query && area.id === selectedArea)});
        button.addEventListener("click", () => {
            selectedArea = area.id;
            search.value = "";
            renderLabDirectory();
            categories.querySelector('[aria-pressed="true"]').focus();
        });
        categories.append(button);
    }
    const tasks = state.career.tasks.filter(task => query ?
        [task.id, task.title, task.task, areaFor(task).title, areaFor(task).topics].join(" ").toLowerCase().includes(query) :
        task.area === active.id);
    list.replaceChildren(node("h3", query ? "Search ke results" : active.title),
        node("p", query ? `${tasks.length} tickets mile` : active.summary, {class: "meta", role: "status"}));
    const items = node("ul", null, {class: "path-list"});
    for (const task of tasks) {
        const item = node("li", null, {class: "catalog-row"});
        const overview = node("div");
        const heading = node("h4");
        const title = link(task.title, taskPath(task));
        heading.append(title);
        overview.append(node("p", `${task.id} · ${state.career.levels.find(level => level.id === task.level).title}`, {class: "path-eyebrow"}),
            heading, node("p", task.task));
        item.append(overview, taskState(task));
        items.append(item);
    }
    list.append(items);
    if (!tasks.length) list.append(node("p", "Koi ticket nahi mila. Doosra lafz ya ticket ID try karein."));
    if (!query) list.append(detail("Is area ke topics", active.topics));
}

function renderRoleProgress(next) {
    const areas = currentRoleAreas().map(id => state.career.areas.find(area => area.id === id));
    const summary = byId("role-progress");
    const tasks = state.career.tasks;
    const focusTasks = tasks.filter(task => areas.some(area => area.id === task.area));
    const ready = focusTasks.filter(task => task.available);
    const done = ready.filter(task => waypoint(task).kind === "done");
    const totals = node("div", null, {class: "role-metrics"});
    for (const [value, title] of [[done.length + " / " + ready.length, "Available qadamon ka evidence / check"], [focusTasks.length - ready.length, "Mansoobay mein"]]) {
        const item = node("div");
        item.append(node("strong", value), node("span", title));
        totals.append(item);
    }
    summary.replaceChildren(totals);
    if (next) {
        const item = node("p", "Agla kaam · ");
        item.append(link(next.task.title, taskPath(next.task)));
        summary.append(item);
    }
    if (consultingRole()) {
        summary.append(renderConsultingProfile());
        return;
    }
    const rows = node("div", null, {class: "role-areas"});
    for (const area of areas) {
        const assigned = focusTasks.filter(task => task.area === area.id);
        const evidence = assigned.filter(task => waypoint(task).kind === "done");
        const active = assigned.find(task => task.available && waypoint(task).kind !== "done");
        const block = node("div", null, {class: "role-area"});
        const status = evidence.length ? `${evidence.length} qadam · Evidence ya check mil gaya` :
            active ? "Practice baqi" : "Lab mansoobay mein";
        block.append(node("h3", area.title), node("p", status, {class: "meta"}));
        for (const task of evidence) {
            const proof = node("p", null, {class: "role-proof"});
            proof.append(link(task.title, taskPath(task)), node("span", waypoint(task).label));
            block.append(proof);
        }
        if (active) block.append(link("Practice karein →", taskPath(active)));
        else if (!evidence.length && assigned[0]) block.append(link("Roadmap ka qadam dekhein →", taskPath(assigned[0])));
        rows.append(block);
    }
    summary.append(rows);
}

function renderConsultingProfile() {
    const profile = state.career.consulting;
    const block = node("section", null, {class: "consulting-profile", "aria-label": "Consulting evidence"});
    block.append(node("h3", "DevSecOps consulting evidence"), node("p", profile.context, {class: "meta"}));
    const list = node("div", null, {class: "consulting-capabilities"});
    for (const [, label, keys] of profile.capabilities) {
        const tasks = keys.map(id => state.career.tasks.find(task => task.id === id));
        const done = tasks.filter(task => waypoint(task).kind === "done");
        const row = node("div", null, {class: "consulting-capability"});
        const title = node("div");
        title.append(node("strong", label), node("p", `${done.length}/${tasks.length} qadam ka evidence ya check`, {class: "meta"}));
        const proof = node("div", null, {class: "consulting-proof"});
        for (const task of tasks) {
            const line = node("p");
            line.append(link(task.title, taskPath(task)), node("span", waypoint(task).label, {class: "meta"}));
            proof.append(line);
        }
        row.append(title, proof);
        list.append(row);
    }
    block.append(list, detail("Job posting ki eligibility", profile.requirements));
    return block;
}

function initCareerRole() {
    const form = byId("role-form");
    const select = form.elements.role;
    for (const role of state.career.roles) select.append(node("option", role.title, {value: role.id}));
    select.value = selectedRole().id;
    submit(form, async ({role}) => {
        state.records.role = await save("role", {role});
        selectedArea = currentRoleAreas()[0];
        renderOverview();
        for (const panel of document.querySelectorAll("#missions .consulting-note")) panel.open = consultingRole();
        byId("role-saved").textContent = selectedRole().title + " ka focus save ho gaya.";
    });
}

function renderCareer() {
    const next = nextTask();
    renderCareerHome(next);
    renderCareerRoadmap(next);
    renderLabDirectory();
    renderRoleProgress(next);
}
