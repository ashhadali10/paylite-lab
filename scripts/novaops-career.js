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

const findTask = id => state.career.tasks.find(task => task.id === id);

function priorityQueue() {
    const diagnostic = record("career-diagnostic").results || [];
    const core = state.journey.stages.slice(0, 2).flatMap(stage => stage.tasks);
    const chosen = record("career-priorities").tasks || [];
    const ids = [...core, ...chosen].flatMap(id => [
        ...diagnostic.filter(result => !result.passed && result.before === id).map(result => result.review), id
    ]);
    return [...new Set(ids)].map(findTask);
}

function nextTask() {
    const task = priorityQueue().find(task => waypoint(task).kind !== "done");
    return task && {task, target: task};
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
    heading.append(waypoint(task).kind !== "planned" ? link(task.title, taskPath(task)) : task.title);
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
    if (waypoint(task).kind === "planned") {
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
    const ready = focusTasks.filter(task => waypoint(task).kind !== "planned");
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
        const active = assigned.find(task => !["planned", "done"].includes(waypoint(task).kind));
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

function journeyList(tasks, allowPriority = false) {
    const list = node("ol");
    for (const task of tasks) {
        const row = node("li");
        row.append(link(task.title, taskPath(task)), " · " + waypoint(task).label);
        if (allowPriority) {
            const current = record("career-priorities").tasks || [];
            const chosen = current.includes(task.id);
            const button = node("button", chosen ? "Tarjeeh hata dein" : "Safar mein shamil karein", {type: "button"});
            button.addEventListener("click", () => action(button, async () => {
                state.records["career-priorities"] = await save("career-priorities", {
                    tasks: chosen ? current.filter(id => id !== task.id) : [...current, task.id]
                });
                renderCareer();
                byId("optional-search").focus();
            }));
            row.append(" ", button);
        }
        list.append(row);
    }
    return list;
}

function renderOptionalTasks() {
    const output = byId("optional-tasks");
    const query = byId("optional-search").value.trim().toLowerCase();
    output.replaceChildren();
    for (const stage of state.journey.stages.slice(2)) {
        const tasks = stage.tasks.map(findTask).filter(task =>
            [task.id, task.title, task.task, areaFor(task).title, areaFor(task).topics].join(" ").toLowerCase().includes(query));
        output.append(node("h3", stage.id + " · " + stage.title), node("p", stage.why),
            node("p", "Andaza · " + stage.effort, {class:"meta"}), node("p", stage.outcome));
        output.append(tasks.length ? journeyList(tasks, true) : node("p", "Koi match nahi mila."));
    }
    const outside = state.journey.outside.map(findTask);
    output.append(node("h3", "Maujooda goals se bahar"),
        outside.length ? journeyList(outside) : node("p", "Maujooda labs mein se har aik kisi core ya related skill ko support karti hai."));
}

function initCareerDiagnostic() {
    const form = byId("career-diagnostic-form");
    const fields = byId("career-questions");
    function feedback() {
        const output = byId("career-diagnostic-result");
        const saved = record("career-diagnostic");
        if (!saved.results) return;
        output.replaceChildren(node("p", "Scenario ke faislay · " + saved.results.filter(result => result.passed).length +
            "/" + saved.results.length + ". Hands-on evidence lab mein jama hoga."));
        for (const result of saved.results) {
            const line = node("p", result.feedback);
            if (!result.passed) line.append(" Review · ", link(findTask(result.review).title, taskPath(findTask(result.review))));
            output.append(line);
        }
    }
    state.journey.diagnostic.forEach(({prompt, choices}, index) => {
        const group = node("fieldset");
        group.append(node("legend", prompt));
        choices.forEach((choice, i) => {
            const label = node("label");
            const input = node("input", null, {type:"radio", name:"scenario-" + index, value:i, required:""});
            input.checked = record("career-diagnostic").answers?.[index] === i;
            label.append(input, " " + choice);
            group.append(label);
        });
        fields.append(group);
    });
    submit(form, async data => {
        state.records["career-diagnostic"] = await save("career-diagnostic", {
            answers: state.journey.diagnostic.map((_, i) => Number(data["scenario-" + i]))
        });
        feedback();
        renderCareer();
    });
    feedback();
    byId("optional-search").addEventListener("input", renderOptionalTasks);
}

function renderJourneyProgress(next) {
    const output = byId("journey-progress");
    output.replaceChildren();
    for (const [topic, depth, roles, guidance, ids] of state.journey.skills) {
        const tasks = ids.map(findTask);
        const done = tasks.filter(task => waypoint(task).kind === "done").length;
        const panel = detail(topic + " · " + done + "/" + tasks.length + " evidence qadmon par", guidance);
        panel.append(node("p", depth + " · " + roles, {class:"meta"}), journeyList(tasks));
        output.append(panel);
    }
    if (next) output.append(node("p", "Agla milestone · "), link(next.task.title, taskPath(next.task)));
}

function renderCareer() {
    const next = nextTask();
    const queue = priorityQueue();
    const done = queue.filter(task => waypoint(task).kind === "done").length;
    const hero = byId("spotlight");
    const levels = byId("track-levels");
    const plan = byId("plan");
    hero.replaceChildren();
    levels.replaceChildren();
    for (const stage of state.journey.stages.slice(0, 2)) {
        const reviewIds = (record("career-diagnostic").results || [])
            .filter(result => !result.passed && stage.tasks.includes(result.before)).map(result => result.review);
        const items = queue.filter(task => stage.tasks.includes(task.id) || reviewIds.includes(task.id));
        const group = detail(stage.id + " · " + stage.title, stage.why);
        group.classList.add("surface");
        group.append(node("p", "Andaza · " + stage.effort, {class:"meta"}), node("p", stage.outcome), journeyList(items));
        levels.append(group);
    }
    const chosen = (record("career-priorities").tasks || []).map(findTask);
    if (chosen.length) {
        const extra = detail("Aap ke chunay huay optional qadam", "Yeh core stages ke baad aayenge.");
        extra.classList.add("surface");
        extra.append(journeyList(chosen));
        levels.append(extra);
    }
    plan.replaceChildren(node("h2", "Aap ka safar"), node("p", done + " / " + queue.length + " evidence qadam"),
        node("progress", "", {value:done, max:queue.length, "aria-label":"Jama shuda evidence qadam"}));
    if (next) {
        const stage = state.journey.stages.find(item => item.tasks.includes(next.task.id));
        hero.append(node("p", stage && ["P0", "P1"].includes(stage.id) ? stage.id + " · " + stage.title : "Aap ki practice", {class:"workday-eyebrow"}),
            node("h1", next.task.title), node("p", next.task.task, {class:"workday-summary"}),
            node("a", waypoint(next.task).kind === "ready" ? "Yahan se shuru karein →" : "Yahin se jaari rakhein →", {href:taskPath(next.task), class:"primary-link"}));
        const following = queue.find(task => task !== next.task && waypoint(task).kind !== "done");
        if (following) plan.append(node("p", "Is ke baad · "), link(following.title, taskPath(following)));
    } else hero.append(node("h1", "Recommended safar mukammal"), node("p", "Apna evidence review karein ya aik specialization chunain."));
    const evidence = node("p");
    evidence.append(link("Meri taraqqi aur evidence →", "#evidence"));
    plan.append(evidence);
    renderOptionalTasks();
    renderJourneyProgress(next);
    renderCareerRoadmap(next);
    renderLabDirectory();
    renderRoleProgress(next);
}
