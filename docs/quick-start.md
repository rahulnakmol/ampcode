# Quick start: from intent to outcome with Amp

You bring the intent and make the decisions. Amp's agents do the work, check it and show you the
evidence. This guide shows how to work that way: how to start, how to steer, and how to end up with the
result you pictured. Each of the eight mission types has a one-screen primer below, and its full
guide is in [Missions you can run](missions/README.md). Workshops, functional specifications,
pre-sales and RFP responses use the Blueprinting skills instead: see
[Start a Blueprinting engagement](blueprinting.md).

Read from here to "Quality you can count on" once. Then jump to the primer for the work in front
of you.

**Before you start:** ask Amp "Which of the kit's skills are installed and loaded?". Amp loads
the published copies in your Personal Skills and Personal Plugins. Cloning this repository
installs nothing.

## Small request or mission?

| Your request | What to do |
| --- | --- |
| A question, a typo, a one-line fix | Ask in a normal Amp thread. No mission. |
| One output from one skill, such as a sharper brief, a threat model, a decision brief or a release on its own | Name the skill: "Use grilling to …". See [Using the skills](using-skills.md). The skill still asks before any outside effect. |
| Coordinated work that needs several skills or milestones | Run a mission. Sign-off alone does not need one. |

The Swift, Weave and Prime modes run every change as a mission. They answer with
`No mission: <reason>` only for a short factual question or a typo fix. Say "run it as a mission"
to override that.

## How a mission works, in one picture

```text
 You                              Amp
 ───                              ───
 1. Say the outcome  ───────────▶ finds facts, asks only what you alone know
                                  drafts charter: criteria, Definition of Done,
                                  open questions with defaults, effects to allow
 2. Read the page, approve once ◀ kickoff brief (checked, fresh-reader reviewed)
                                  ─── nothing outside the workspace before this ───
 3. Read checkpoints  ◀────────── milestone by milestone, each ends in a report
    (they ask nothing)            builds, tests, reviews on another model
 4. Answer a stop     ◀────────── only for one of five reasons, with a recommendation
 5. Review close-out  ◀────────── every gate audited against its evidence
```

You decide at kickoff, at the human gates your primer lists (such as funding or a client's
sign-off), on outside effects you did not allow in advance, on stops, and in the close-out review.
Every approval shows you a readable page first. You answer in an Amp dialog (Approve, Change or
Reject), in writing, or in the tracker the mission names, such as an `/approve` comment. "Looks
good" in chat never counts as approval.

The **baseline** is what you approved at kickoff: scope, criteria, design and permissions. A
milestone's **exit criteria** are the evidence it needs before it can finish. After kickoff Amp
stops only for one of these five reasons:

1. Change to the baseline: a criterion, scope item or design decision is wrong or conflicts, and no reading inside the contract works.
2. Outside effect not in the contract: an irreversible or outside effect that the contract does not pre-authorize.
3. A fact only a person holds, with no safe, reversible default.
4. A red line: security, legal or safety.
5. A milestone cannot meet its exit criteria after the work was re-planned and split.

Reason 1 means the issue cannot be resolved within the approved terms. For anything else, Amp
takes the safe default, records it as an assumption and lists it in the next checkpoint report.

## Get the outcome you pictured

Most missions that miss do so at the start: the outcome was vague, or a default nobody read went
the wrong way. These habits close that gap.

**Describe the outcome as something you can observe.** "A buyer can reorder last month's basket in
two taps, and a failed payment keeps the basket" is testable. "Make reordering better" is not.
Name who it is for, what they can do afterwards, and the number that proves it.

**Name who decides and who approves.** Say "I decide", and name anyone else who signs off, such as
a client sponsor, brand or compliance, and what each one approves. Amp records each approval
against the right person.

**Say what is out of scope.** One line of non-goals stops more drift than a page of goals.

**Bring what only you know.** Each primer below lists the facts Amp will ask you for. Have them
ready. Amp looks up everything else itself.

**Read the open questions and their defaults at kickoff.** Every choice of taste, priority, risk
or money appears there with a recommended default. After kickoff the default applies without
asking. If a default is wrong, change it now: one line at kickoff saves a re-plan later.

**Allow effects in advance only when you mean it.** Allowing merges into `dev`, the integration
branch, lets a software mission run without asking you; a merge is not a release to users. Releases, sends to clients and production changes should stay
"ask me" unless you are sure.

**Look at what you will get, not only at the plan.** For anything people see or use, look at the
rendered states (empty, loading, error, success) before you approve building it. In a software
mission they are in the kickoff brief; in a design mission they come in its later milestones.

## Steer a running mission

You do not need to watch while the agent works: it reports after each milestone. A mission runs
in its Amp thread, so if the thread stops (a closed session, a usage limit), say "Resume the
mission". Recurring work, such as a weekly status, needs a schedule on the thread; ask Amp to set
one. Use these when you want to change course.

| You want to | Say in the mission thread |
| --- | --- |
| Know where it stands | "Status of the mission: done, running, blocked, and the next milestone." |
| Pause or stop | "Pause the mission" or "Stop the mission". Amp starts nothing new, lets a running action reach a safe point, and reports what was done and what is still running. |
| Correct a default it took | "At the next checkpoint, change assumption [X] to [Y]." If it changes the baseline, Amp brings it back to you as a stop. |
| Change scope or a criterion | "Change the baseline: [what and why]." Amp shows the amended brief for a new approval. |
| Allow an effect now | Approve the exact plan through the mission's approval channel. Amp shows the plan first, such as the commits, the apply or the recipients. |
| Resume after a break | "Resume the mission [name or file]." Amp checks the real state before it trusts its saved notes. |

A good checkpoint report tells you what was done, what was checked and with what evidence, which
assumptions were taken, and what is next. If a report says "verified" with no evidence next to it,
ask for the evidence.

## Quality you can count on, and what to check yourself

Every mission builds in these checks:

- A **fresh reader** reviews every brief and design without seeing the conversation, so gaps show
  before you approve.
- **Reviews run on another model** than the one that wrote the work.
- **Scripts check the format** of charters, briefs, designs, backlogs, threat models and SLOs. A
  draft that fails its check is not shown to you as done.
- **Claims need evidence.** Unverified claims are labelled "claimed" or "not examined". A
  verification claim names what was checked and its evidence. A security report never calls a
  system "secure"; it says what was scanned and what was found.
- The **close-out** audits every gate against its evidence and lists what needs you, each item with
  an owner and a date.

What still needs your eyes: whether the outcome is the right one, taste and brand, and anything the
close-out lists as "not examined".

Hosts: missions are tested on Amp. Claude Code and the Copilot hosts are described in `missioning`'s
host reference but not tested.

## Primers by type of work

Each primer uses the same layout: when to use it, what to have ready, how to start, what you
decide, how to steer, and what done looks like. The start messages are prompts to paste into
Amp. Replace each `[…]`.

### Building software from an idea

**Use it when** a feature or use case needs design, several work items and reviews, and you want it
merged and released without approving each step. Guide: [software delivery](missions/software-delivery.md).

**Have ready:** how and where it deploys, known related issues, target devices, and the user
journeys you have in mind, even rough ones.

```text
Use delivering to start a mission for [customer outcome] in [repository].
I decide. Pre-authorize the milestone merges into dev and pushing mission
branches; ask me before any release.
```

**What you decide:**
- The kickoff: criteria with their case lists (the normal, failure and edge cases to test),
  rendered states, the technical design, open questions and effects.
- The release, which you allow in advance or are asked about with the exact plan.

**Steer by** reading each milestone's checkpoint. Change behaviour through the baseline, not by
asking for code edits mid-milestone.

**Done when** every acceptance criterion maps to an executed test or journey on the released
version, both reviews are recorded per milestone, and the release is checked on its target.

**Watch for** a criterion with no case list ("handles errors") at kickoff. Ask for the cases.

### Designing an experience (UX and UI)

**Use it when** you want how a person or an agent experiences something designed, from the need to a
checked handoff. Guide: [experience design](missions/experience-design.md).

**Have ready:** the users' screens, zoom and assistive technology, brand rules and banned assets,
and the measures that mean success.

```text
Use missioning to run an experience-design mission for [surface] so that
[people] can [need]. I decide. Success means [measures]. Pre-authorize none.
```

**What you decide:**
- The kickoff: the need, the angle and the success measures.
- Sharing designs outside the team.

The design direction is an open question with a default, and you can redirect it at any
checkpoint.

**Steer by** comparing the directions shown at the checkpoint and saying which one, and why.

**Done when** the design kit's check passes, every designed state has a matching capture of the
built product, and the last quality pass leaves no serious friction open. The build itself runs as
a software-delivery mission that starts from the design handoff; the design mission closes after
the built screens are compared with the mockups.

**Watch for** accessibility. When anything is built, make sure the close-out shows the keyboard
and assistive-technology checks were done by hand.

### Product delivery operations: from notes to backlog to delivery

**Use it when** a product, operations or marketing initiative must go from workshop notes to an
agreed backlog, then be tracked weekly until its goals are met. Guide:
[product operations](missions/product-operations.md) and [mission-driven planning](mission-driven-planning.md).

**Have ready:**
- your guardrails, and what triggers a re-plan, such as a forecast date slipping;
- hard dates, including legal ones;
- dependency and release rules;
- the approvers' names and GitHub logins.

```text
Use missioning to run a product-operations mission for [initiative]
([product | operations | marketing]). Inputs are in [folder]. I decide;
approvers are [names and GitHub logins]. Sync to [owner/repo], showing me
each sync plan first. Pre-authorize none.
```

**What you decide:**
- The kickoff.
- Each decision request, which comes with a deadline and a default.
- Any re-plan that changes a goal, a date or the scope.

**Steer by** the weekly five-line status: throughput, forecast, risks and the decisions due.

**Done when** delivery evidence and goal measurements show which goals were met and which gaps
remain, each breached guardrail shows the action taken, and every blocker has an owner, a date and
an outcome.

**Watch for** decision requests reaching their deadline. The default then applies, so answer early
if you disagree.

### ERP and AI transformation

**Use it when** a client must move from today's ERP, processes and ways of working to a funded
portfolio of change, AI use cases included. Guide: [transformation](missions/transformation.md).

**Have ready:** the discount rate and horizon, how many initiatives to fund, the funding lines, and
your firm's own delivery capabilities.

```text
Use missioning to run a transformation mission for [client]: move [scope, such as
finance on Oracle EBS] to a funded portfolio of initiatives. I decide; [client
sponsor, role] confirms the operating model and [steering committee] funds the
portfolio. Engagement root: [path]. Pre-authorize none.
```

**What you decide:**
- The kickoff, including a hypothesis tree: a day-one answer broken into assumptions that the
  evidence will confirm or kill.
- The operating model baseline, which the client confirms in writing.
- The funded portfolio, at the steering committee.
- Each client-facing send.

**Steer by** challenging the day-one answer early. The evidence register shows what confirms or
contradicts it.

**Done when** each funded initiative has a charter, an owner, a business case whose numbers trace to
evidence or labelled assumptions, and a planning mission ready to start.

**Watch for** estimates given as single numbers. They should be ranges with a confidence label.
The `roadmapping` and `researching` skills are planned, not built, so the wave plan and market
claims are written by hand and labelled "manual, no skill".

### Campaigns, communications and research

**Use it when** you want a campaign taken from brief to launch and readout, or research that
informs a decision. Guide: [campaigns and research](missions/campaigns-and-research.md).
For research only, say so in the start message, name the decision and the research question,
and add "no assets or launch"; the mission then ends with the research readout.

**Have ready:**
- the decision the work informs;
- the dates;
- who counts as the audience;
- the pilot or sample size;
- house rules;
- the budget.

```text
Use missioning to run a campaign mission for [launch or message] to [audience]
by [date]. I decide; [name, role] approves brand and [name, role] approves
compliance. Pre-authorize posting the calendar plan the approvers sign.
```

**What you decide:**
- The kickoff.
- The brief and message house (the main message, its supporting claims and their evidence), which
  the named approvers sign off.
- Each outside approval, on the final file and not a draft.
- The launch.

**Steer by** the funnel readings against target after launch, such as reach, then responses,
then conversions.

**Done when** every published asset has its approval on the final file, the funnel has readings
against target, and lessons are filed.

**Watch for** the campaign and research skills, which are planned and not built yet. Those steps
run by hand and are labelled "manual, no skill".

### Code and security review

**Use it when** you want a standalone code review, a security review or a threat model of a
repository, service or change. Guide: [security review](missions/security-review.md).

**Have ready:**
- the deployment as it actually runs: identity provider, sign-in methods, TLS, rotated secrets;
- the tenant settings;
- the security standard and its version.

```text
Use missioning to run a security review of [repository or service] before
[date]. I decide; [name, role] approves the report release. Method: static.
Fix Critical and High findings. Pre-authorize sending the report to [names].
```

**What you decide:**
- The kickoff: scope and rules of engagement, meaning what may be read, scanned or probed, and
  where.
- Each accepted risk, signed by its named owner.
- Releasing the report.

**Steer by** the findings table. Each finding has evidence, severity, an owner and a disposition:
fix, accept the risk, or file for later.

**Done when** every Critical and High finding is fixed and retested, accepted in writing, or filed
as an open bug with an owner, as the kickoff agreed. The coverage statement names what was not
examined. A filed finding is still open after the review closes.

**Watch for** dynamic testing. The default is static, and dynamic testing runs only against a
local target you name.

### Infrastructure and DevSecOps

**Use it when** you want cloud infrastructure as code, CI/CD, monitoring, a release or incident
response. Guide: [infrastructure](missions/infrastructure.md).

**Have ready:**
- tagging and policy rules;
- the cost limit;
- SLO (service-level objective) targets and their time windows, such as 99.9% of requests
  succeed over 30 days;
- the service tier.

```text
Use missioning to run an infrastructure mission: [change] on [cloud] for
[service]. I decide. Pre-authorize applies to [personal sandbox]; ask me
for every shared or production apply and every promotion.
```

**What you decide:**
- The kickoff.
- Each shared or production apply (a change made to real infrastructure) and each promotion (moving an
  approved version to a release branch), every one on the exact plan, unless the charter allows it in advance.
- Deleting or replacing a stateful resource, which always needs its own confirmation.

**Steer by** the plan summary Amp shows before each apply: counts of changes, with anything
destructive named.

**Done when** the applied state equals the approved plan, drift (a difference between the plan
and what runs) is zero, policies pass, the rollback was exercised or its gap is stated, every SLO
has an alert shown to fire with a runbook, and the release is tagged and checked. For an incident,
done means a review whose fixes are in the backlog.

**Watch for** credentials. They never go in the repository, the mission file or the chat.

### Assessing a product or SaaS vendor

**Use it when** you want vendors shortlisted, compared or checked against requirements, from
fit-gap (which requirements a product meets and where it falls short) to security and
architecture. Guide: [product assessment](missions/product-assessment.md).

**Have ready:** the must-haves, the plan or tier to assess, and the document that governs each plan.

```text
Use missioning to run a product assessment of [products or category] for
[team]. [Name, role] decides; [name, role] approves. Open question: paid
trials, default none. Agree the weights with me before any scoring.
```

**What you decide:**
- The kickoff: requirements, criteria and their weights, which are frozen before any product is
  scored.
- Publishing the report.

**Steer by** the sensitivity check, which shows the criteria whose weight could flip the winner.

**Done when** every score cites evidence, unverified vendor claims stay labelled "claimed", and each
condition of the recommendation has an owner. The mission recommends; buying and contracting stay
your decision.

**Watch for** a change of weights after scoring has started. It needs a recorded reason and who
decided, and the weights are frozen again with a new digest (a fingerprint that shows any later change). Ask for a what-if copy instead when
you only want to see another weighting.

## When two types of work chain

Many outcomes need two missions in a row. An assessment picks a product, then a delivery mission
integrates it. A design mission hands its approved states to a delivery mission. A transformation
ends with one planning mission per funded initiative. Run them in sequence, and let the first
mission's result be the second one's input. A design mission hands over at its handoff, before
its own close-out. The new mission still has its own kickoff:

```text
Use missioning to run a software-delivery mission from [earlier mission file].
Use its approved [design handoff | recommendation] as the proposed baseline,
check it for drift, and ask me to approve this mission's kickoff.
```

## Not sure which type of work it is?

Name the outcome and say "use missioning to pick the playbook". Amp proposes one and says why.
