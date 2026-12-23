"use strict";

let selectedArea;

const taskPath = task => "#" + (task.id === "TRIAGE" ? "triage" : task.available || state.workbooks?.[task.id] ? task.id : "path-" + task.id);
const areaFor = task => state.career.areas.find(area => area.id === task.area);
const selectedRole = () => state.career.roles.find(role => role.id === record("role").id) || state.career.roles[0];
const currentRoleAreas = () => selectedRole().areas.length ? selectedRole().areas : state.career.areas.map(area => area.id);
const consultingRole = () => selectedRole().id === state.career.consulting.role;
const systemsRole = () => selectedRole().id === state.career.systems?.role;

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
    if (!task.available && !state.workbooks?.[task.id]) return {kind: "planned", label: "Mansoobay mein"};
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

function trackTasks() {
    return state.career.levels.flatMap(level => {
        const items = state.career.tasks.filter(task => task.level === level.id &&
            (task.available || state.workbooks?.[task.id]));
        // Linux permissions introduce the source review; the portfolio closes the track.
        const rank = task => task.id === "SYS-101" ? -1 : task.id === "NP-601" ? 1 : 0;
        return items.sort((a, b) => rank(a) - rank(b));
    });
}

function nextTask() {
    const tasks = trackTasks();
    let bookmark;
    try { bookmark = localStorage.getItem("novaops-track-position"); } catch {}
    const pending = tasks.filter(task => waypoint(task).kind !== "done");
    const target = pending.find(task => task.id === bookmark) ||
        pending.find(task => ["review", "active"].includes(waypoint(task).kind)) || pending[0];
    return target && {task: target, target};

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
    if (systemsRole()) {
        summary.append(renderSystemsProfile());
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

function renderSystemsProfile() {
    const profile = state.career.systems;
    const block = node("section", null, {class: "consulting-profile", "aria-label": "Systems Security Engineer evidence"});
    block.append(node("h3", "Systems Security Engineer · Job description coverage"),
        node("p", profile.context, {class: "meta"}));
    const duties = node("div", null, {class: "systems-jd"});
    duties.append(node("h4", "Role mein aap kya karenge"));
    const dutyList = node("ul");
    for (const [, duty] of profile.duties) dutyList.append(node("li", duty));
    duties.append(dutyList, node("h4", "Aap aik achi fit hain agar"));
    const fitList = node("ul");
    for (const fit of profile.fit) fitList.append(node("li", fit));
    duties.append(fitList);
    block.append(duties);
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
    const tasks = trackTasks();
    const done = tasks.filter(task => waypoint(task).kind === "done").length;
    const hero = byId("spotlight");
    const levelList = byId("track-levels");
    levelList.replaceChildren();
    hero.replaceChildren();
    state.career.levels.forEach((level, index) => {
        const items = tasks.filter(task => task.level === level.id);
        const count = items.filter(task => waypoint(task).kind === "done").length;
        const current = next && items.includes(next.task);
        const heading = "Level " + (index + 1) + " · " + level.title;
        const group = node("details", null, {class: "surface"});
        group.append(node("summary", heading + " · " + count + "/" + items.length));
        const list = node("ol");
        for (const task of items) {
            const row = node("li");
            row.append(link(task.title, taskPath(task)), " · " + waypoint(task).label);
            list.append(row);
        }
        group.append(list);
        levelList.append(group);
        if (current) hero.append(node("p", heading + " · Qadam " + (items.indexOf(next.task) + 1), {class:"workday-eyebrow"}),
            node("h1", next.task.title), node("p", next.task.task, {class:"workday-summary"}),
            node("a", done || waypoint(next.task).kind !== "ready" ? "Yahin se jaari rakhein →" : "Yahan se shuru karein →",
                {href:taskPath(next.task), class:"primary-link"}));
    });
    if (!next) hero.append(node("h1", "Safar mukammal!"), node("p", "Neeche har level se apna kaam dobara dekh sakte hain."));
    byId("plan").replaceChildren(node("h2","Aap ka safar"), node("p", done + " / " + tasks.length + " qadam poore"),
        node("progress", "", {value:done, max:tasks.length, "aria-label":"Mukammal qadam"}),
        node("p","Har qadam mein kaam samjhein, mashq karein aur apna evidence save karein. Phir agla qadam yahin milega."));
    renderCareerRoadmap(next);
    renderLabDirectory();
    renderRoleProgress(next);
}
