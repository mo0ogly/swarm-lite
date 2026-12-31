# I put ChatGPT, Claude and Gemini to work together. What I learned about coordinating frontier models

![Original French cover: coordinating ChatGPT, Claude and Gemini, an engineer’s field report and a supervised feedback loop](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/couverture.png)

**An engineer’s field report on getting assistants to cooperate when they do not share a conversation history, a working environment or even the same understanding of who is responsible for what.**

One evening I asked how my six cloud agents were getting on. In the Swarm threads we checked, six runs had returned results. I could not see a single replacement under way. That observation covered the 50 recent cloud threads, not the entire platform. I had set up periodic checks to keep the work moving. That was how I learned the difference between setting a reminder and actually starting the next job.

I wasn’t trying to find out which model writes the best code. I was experimenting with a division of labour between ChatGPT/Codex, Claude and Gemini on Swarm, my Rust project, and Swarm-Lite, a separate Python project where I study agent behaviour. That work involves cybersecurity and research. The engineering problem I’m describing here is coordination itself.

I used three assistants because I wanted to try all three, understand how each worked and spread the resources across them. This was not a controlled comparison: the models, tasks, tools and budgets differed. My impression was that Claude picked up our way of exchanging information more quickly. I found it harder with Gemini. That is a personal observation, not a ranking of providers.

> **Key lesson:** each environment needs an explicitly identified liaison, a wake-up or checking mechanism and a verified return. I have had `G_swarm_00` created for Gemini; autonomous round-trip delivery remains to be demonstrated.

## 1. A conversation is not a shared workspace

The first problem was almost mundane. One thread knew its own context; I couldn’t assume a second thread had even seen the brief. The three assistants worked on different assignments. They weren’t permanently connected in a three-way chat. I kept repeating decisions, tracking down results and explaining to one assistant what another had delivered.

In other words, I was the messenger. I copied a request from one conversation to another, then carried the reply back. Shared notes reduced that dependency without making the assistants’ conversation histories interchangeable.

Rather than asking every assistant to remember everything, I separated three things: the people and threads responsible for the work, an asynchronous exchange area between conversations, and a shared record of the assignment, observations and evidence.

### Swarm 00, the conductor

I didn’t set up a group of models to talk freely. For Swarm Rust, I appointed one main thread, Swarm 00, as coordinator. Each child thread has its own scope. Its work can depend on the main thread, another child thread, or someone using a different model. Swarm 00 reconciles the reports, coordinates the work, resolves discrepancies and oversees acceptance testing for Rust. Claude leads the separate Swarm-Lite project. I make the human sign-off decisions. That division of responsibilities reflects my setup, not an inherent hierarchy among ChatGPT, Claude and Gemini.

### Three distinct functions: APEX, communication and wake-up

The APEX skill structures an assignment and its review loops. Jarvis tracks assignments within its mandate and checks that work actually starts. A separate watchdog observes and raises alerts; it doesn’t assign work. Swarm 00 coordinates dependencies, reconciles the evidence and adjudicates Rust acceptance tests. Claude leads Lite. I make decisions within my remit. Those roles are distinct from the mechanisms of the native workflow, which doesn’t grant workers permission to coordinate directly by default. Obsidian holds the shared reference material, including assignment records and journals. I also set up an **asynchronous exchange area**: files containing messages addressed to specific recipients, outside any one thread or model’s native context. A handoff note, evidence someone can inspect and a reply are three different things. The exchange area can live in the document vault without serving the same purpose as the knowledge base.

> An asynchronous channel stays silent unless something wakes the recipient or checks the inbox.

> The supervisor observes and decides; the timer creates an opportunity to check. Neither, on its own, proves that the work has moved forward.

One part of setting this up still makes me smile. I’d given my agents a mailbox in Obsidian on my machine. Then I caught them using GitHub as the reference for their exchanges. They hadn’t told me they’d moved. All that was missing was a change-of-address card! That’s what I saw; I can’t reconstruct the exact sequence of technical events. It mattered because a code repository and a mailbox do different jobs.

I ran into another very practical difficulty. If no recipient checks the exchange area, a deposited message just sits there. Waking a thread, or having it check for messages, is a third function. I saw periodic checks configured on the Claude and Jarvis sides, and delays despite those settings. Swarm 00’s coordination role is distinct from the infrastructure through which threads receive or consult messages. Waking a thread is not an acknowledgement; an acknowledgement is not an acceptance test.

| Component | What it did in my experiment |
|---|---|
| APEX | My skill for structuring an agent assignment: scope, work loop, checkpoints and shared journal. The coordinator links each assignment to an existing record and logs reports from roles that lack their own tools. |
| Obsidian | Shared document repository for notes, sources, decisions and logs. It also indexes evidence stored elsewhere. It does not guarantee every thread access to every file. |
| Workflow | The sequence of steps and roles, distinct from what a particular assignment asks for. |
| Cloud-to-local handoff skill | Procedure for receiving and checking deliverables from the different working environments. |
| Message file | An exchange addressed to a thread or model, identifying the assignment and its revision. |
| GitHub | Versioned repository for code, separate from the conversations and the document vault. |
| Local workstation | Where receipt, integration and product acceptance testing must be observable. |
| Isolated cloud environment | A separate workspace. Its sources, tools and results cannot be assumed identical to those on the workstation. |

A **skill** is a reusable procedure an assistant can read. APEX is the one I use to organise an agent system around an assignment. It is more than a form: it structures scope, execution, reassessment, decisions and shared tracking journals. I ask that every assignment leave this durable record. Its file doesn’t replace the model’s context; it gives another participant enough material to pick up the reasoning. Obsidian is the shared documentary reference. The workflow organises the work. The messaging convention and the cloud-to-local handoff skill have other jobs.

> Without a shared journal, resuming work depends on what a conversation remembers. With APEX, it can start from the facts and decisions already recorded.

### How does APEX work?

The skill has four distinct parts: **Analyze** the need and the evidence; **Plan** the work and its dependencies; **Execute within the assigned role**; **Verify and close**. I use X as my personal mnemonic for examination, verification and the decision to close. OODA is not another name for those four parts. It is a decision loop *inside execution* for each authorised assignment: **observe, orient, decide, act**, then observe the result. For a documentary task, I first identify the need and the material available. I relate what I’ve found to the context and constraints, choose a bounded task and produce a deliverable. The tracking journal records the evidence behind that decision and result. If evidence is missing or a new need emerges, the case stays open and the loop goes back to the relevant step.

Preparation counts as analysis and planning, not execution. The plan identifies inputs, owner, dependencies, deliverable and checks. If something differs from the plan, keep the original attempt, the cause actually observed, the owner and the condition for resuming. A critical criterion that has failed or hasn’t been checked leaves the case open. The coordinator maintains and reconciles the record; some threads don’t have the tools to maintain their own. The native workflow’s HANDOFF.md and TRACKING.md logs complement, but are distinct from, the coordination register, addressed notes, replies and Obsidian knowledge base. For a managed delivery, tests and independent review must cover the same candidate revision. Re-examine the inputs or method if either changes. A review in the producer’s own context isn’t independent. And changing a file or procedure doesn’t mean already-open sessions know about it.

Here are examples of **gates**, or conditions for moving to the next step: Is the assignment clear and bounded? Are the necessary documents available? Does the result answer the request, and has anyone reviewed it? Has the intended recipient received it? Has closure been authorised? These are documentary checks and explicit decisions, not permission to take any action. A *rule* states a decision criterion. A *hook* is a software trigger tied to an event. The mere presence of either does not mean a check actually ran. A lightweight guard is a targeted deterministic check outside the model. I’m not claiming that software automatically enforces every APEX gate. It is a way of working and supervising, and it still needs evidence.

### Figure 1. APEX and OODA: a documented work loop rather than a to-do list

![APEX and OODA: a documented work loop rather than a to-do list](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/01-apex-ooda.png)

*Within Execute, the OODA loop guides the work; the verification gates and shared log preserve evidence and outstanding discrepancies.*

### Figure 2. Who talks to whom: coordinator, child threads, asynchronous exchange area, shared records and wake-up

![Coordinator, child threads, asynchronous exchange area, shared reference and wake-up](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/02-architecture.png)

*These relationships represent observed functions, not a guarantee of how every run behaves. The watchdog observes and alerts; it does not allocate work.*

```mermaid
flowchart TB
  H[Human decision-maker]
  O[Swarm 00: coordinator and Rust acceptance testing]
  L[Claude: Lite lead]
  F[Child threads: separate contexts]
  C[Asynchronous area: addressed notes and handoffs]
  J[Jarvis: primary tracking]
  R[Watchdog: observes and alerts]
  M[Claude inbox check: signal]
  A[APEX skill: stages and OODA loop]
  K[Obsidian: index, journals and evidence]
  H --- O
  H --- L
  H --- J
  O --- F
  L --- F
  F <--> C
  O <--> C
  L <--> C
  J --- O
  R -. observes .-> J
  C -. detection .-> M
  M -. signal .-> L
  A --- K
  C --- K
```

### A thread directory: knowing whom you are addressing

> A shared document gives you neither the recipient's address nor a way to wake them. Identify the correct thread and verify receipt.

I distinguish the role (coordinator, liaison, producer, reader), the identity of the conversation filling it, the channel actually available, and the ability to process the signal. A title, a model name or a remembered reference is insufficient. A routing register associates each role with an identified thread in its application, its scope and the authorised communication route. If the recipient cannot be verified, the record stays open. The coordinator must not guess another address or assume an outbound channel exists.

## 2. When both sides are waiting

I had parent threads and child threads. Some assignments depended on another child, others on Swarm 00 or on a different model. I kept finding the same exchange: one thread was waiting for the other’s result; the second was waiting for the first to approve it. Neither moved. I had to ask several times whether the work was done.

I used notes addressed to a recipient in a shared document space. Writing a note doesn't automatically wake the recipient. Where a message goes and when someone looks there are separate questions. The record describes a check configured to run every two minutes on Claude’s side and every five minutes on Jarvis’s. Those are reported settings, not guaranteed response times. Claude’s watcher initially missed the register file. Claude reported adding it to the watch list. It also explained that, in its session, the check stops after signalling the first note and has to be restarted. Configuring a two-minute interval is not evidence that monitoring ran continuously.

Consider a deliberately simple handoff. Child thread A finishes a Word course handout; thread B is to review it before publication. A is waiting for B’s decision. B is waiting for the original document, not a summary. The coordinator sees two waiting tasks and no evidence of delivery. In this example, it looks for the latest original, its owner and evidence of reading to decide who needs to act. To establish a real circular wait, I would need evidence for *both* dependencies at the same revision. A shared record distinguishes the request, document and revision, recipient, reading acknowledgement, decision and status. An assignment record, a channel someone checks and an acknowledgement are different pieces of evidence. This example does not document a round trip tested between every pair of child threads.

I had a concrete question. Claude leads the Swarm-Lite test campaigns. Could it report their status to Swarm 00 without me acting as messenger?

Here’s what our coordination register records:

| Time relative to deposit | Event observed or reported |
|---|---|
| Before the exchange | Claude reports that its watcher now covers the APEX register. |
| Start | Swarm 00 deposits a note addressed to Claude. |
| About 2 min later | In its reply, Claude reports when it received the note, to the nearest minute. No separate timestamped acknowledgement exists. |
| About 5 min later | Campaign status is recorded. |
| About 5 min 28 s later | Documented reply: reported progress of 94 out of 240, with no interim verdict. |

About 5 minutes 28 seconds elapsed between the two files. That interval does not measure processing time, when the note was actually read or a response time guaranteed by the timer. Nor does this reply show that all Claude or Gemini threads can be woken in the same way.

In another case, a message addressed to Gemini was not enough to establish that Gemini received it. The record shows a model selection different from the one intended and a reported quota issue. It doesn't establish which model actually served the request. In the same file, revision 11 was available but the only review found concerned revision 10. That is a separate observation. The problem is matching the recipient, model, revision and handoff, not proof that Gemini is inherently poor at the job.

My takeaway: **a channel existing, someone checking it, someone taking responsibility and someone accepting the result are different events.** A shared record can document them. It can’t make them happen. No reply means the status is unknown, not that the work is finished.

### Figure 3. A real exchange between Swarm 00 and Claude, and what it establishes

![A real exchange between Swarm 00 and Claude, and the limits of its evidence](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/03-echange.png)

*The approximate interval is between the deposited note and the reply; the stated receipt time is not a separate acknowledgement or proof of the time spent reading.*

```mermaid
sequenceDiagram
  participant S as Swarm 00
  participant O as Shared exchange area
  participant C as Claude, Lite lead
  S->>O: Note addressed to Claude
  Note over O,C: Deposit is distinct from reading
  Note over C: Receipt reported in the reply
  C-->>O: Status report and matching reply
  O-->>S: Reply consulted
  Note over S: Request reference and revision matched
  Note over S,C: About 5 min 28 s between files, not processing time
```

## 3. Relaying a human decision does not confer new authority

Swarm 00 held back one message because it couldn’t see permission to communicate in its thread. Direct approval resolved that objection. Later, the register recorded a different refusal: the Lite lead considered relayed approval insufficient authority to intervene. The lead subsequently reported receiving my direct approval in the relevant session and starting work. The first incident concerned permission to send a message to the lead; the second concerned whose authority the lead could recognise.

I was the sole human owner of this project. I didn’t want the assistants inventing extra people to approve things. Equally, my approval was not blanket permission for one agent to involve another in any operation. In a professional organisation, the authorised people and what each may approve may differ.

For agent systems involved in sensitive decisions, the distinction matters: conveying information, relaying an approval received in the session that requires it, and proving that the decision was carried out are three different acts.

**An approval request can also expire.** In a later exercise involving a fictional case, the relay to Gemini succeeded, but an approval request expired without a decision in time. The run ended before all expected deliverables had been produced. Another trial in the same exercise likewise left deliverables incomplete after approvals expired. Expiry is neither an explicit refusal nor sufficient evidence to conclude that the model failed. I therefore distinguish receipt of the assignment, the human decision, any expiry, the end of the run and the verified result in the report. In an experiment, the authorised person makes the decision within their remit without coaching the agent’s answer. These observations illustrate a limitation in the execution of the assignment; they are not a controlled comparison of the three assistants.

## 4. Cloud work: producing is not integrating

I was sceptical about cloud work. I’d seen agents finish assignments without any file appearing on my machine or in Git. I wanted a small demonstration rather than another promise: start from an existing document, change a Mermaid diagram, recover that version locally, compare fingerprints and establish receipt.

Early tests confirmed that the cloud environment didn’t always have the same access or tools as my workstation. On the Lite test bench, a shallow, filtered Git clone supplied a working copy at a known revision. The eleven existing targeted tests passed in each environment. They did **not** validate the rendered document. Matching fingerprints established receipt of that document separately. On the Rust side, the standalone environment initially lacked the toolchain. A feasibility test subsequently showed that the toolchain could run and that the *same* targeted case could pass first online, then offline using the cache. That is one case, not two. It is not a permanent guarantee about the environment.

The cloud has its own isolated working machine, usually different from the workstation. Its files don’t automatically appear elsewhere. A repository copy, dependency cache, build tools, permissions and a handoff do not all have the same lifetime. Changing a small existing Mermaid document and checking what arrived made the distinction tangible: cloud working storage, the GitHub repository and the local copy. I wanted the method captured in a skill, rather than left to a conversation’s memory.

Separately, we checked the presence of candidate code in GitHub and whether the same material had arrived on the workstation. A dedicated branch and a pull request can carry a change. It can be received locally without merging it. Another route uses a private document handoff: document identity, size, recomputed fingerprint, contents and revision. The Git route checks the commit, its parents, tree, paths and diff. If anything differs, both versions are retained and reconciliation stops. The cloud-to-local handoff procedure compares the material and its provenance; the workflow procedure organises the assignment. On either route, deciding to integrate is separate from transporting the result.

The agent sees a source revision of the repository but can have a narrow mandate. A copy at a known revision doesn’t guarantee the same history, the same machine or validation of every interaction. A candidate can compile in isolation and fail alongside another change. Integration testing on the version actually assembled is what checks that difference.

We kept a handoff procedure in the relevant skills and an evidence register on the project side. Swarm 00 remains central for Rust: it receives and reconciles candidates, coordinates the work and adjudicates acceptance. I did not appoint a separate independent acceptance-test agent. Targeted independent reviews supplement the coordinator when needed, but that is not systematic independent validation of the whole chain. Integration testing concerns the version actually assembled. Swarm 00 coordinates it for Rust; the Lite lead owns acceptance for Lite.

### Figure 4. Produced in the cloud, received locally. Acceptance testing is a separate step

![Cloud production, local receipt and a separate integration test](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/04-cloud.png)

*Transport and exact local receipt establish that the candidate is available. Integration testing applies to the actual assembled revision.*

## 5. Measuring six cloud agents without fooling myself

My goal that evening was to keep up to six cloud agents doing useful work in parallel and aim for about fifty assignments actually processed, dependencies permitting. A target is not a result. Six idle agents, or six blocked on the same input, were no use to me.

For four delivered candidates, Swarm 00 checked each change against its immediate parent in repository copies. There were 1,378 lines added across 18 files, with no deletions. The qualification and delivery times reported by Jarvis totalled about 40.5 minutes in a reported window of about 18 minutes. Those are not writing times. Using the unrounded figures, the ratio of cumulative reported durations to elapsed time is about 2.26. It estimates overlap. It does not measure agent utilisation, accepted-code throughput or intrinsic productivity. The lines included code, tests and test data; not all were production code. Delivery to GitHub does not constitute product integration. This was not a controlled comparison with local agents either.

| Assignment | Added lines | Reported agent time |
|---|---:|---:|
| Lite D01 | 303 | 7.7 min |
| Lite D03 | 255 | 11.0 min |
| Lite RED03 | 438 | 8.5 min |
| Rust RED02 | 382 | 13.3 min |
| **Total** | **1,378** | **~40.5 min** |

Per-assignment times are rounded to the nearest tenth of a minute; the total comes from the unrounded reported durations. The line counts were checked against diffs. The primary timing logs were not established. This is not a productivity benchmark.

Rust adds compilation and linking; Python can give quicker feedback on some tests. Local caches can, however, favour running Rust on the workstation. I felt the cloud agents were faster, but the experiment does not separate language, machine, cache, model and parallelism. When nobody knows whether a thread has finished, the first problem is tracking, regardless of whether the code is Rust or Python.

## 6. A promise to resume work should be testable

Back to those six finished runs. The register records six new assignments admitted about six minutes later, then three returns and three further replacements. This was the gap I had worried about: finishing the first batch and preparing the second does not demonstrate that a third will start. The known backlog, assignments ready to run, dependencies, work actually allocated, deliveries received and cases awaiting a decision are different sets. I asked the coordinator to keep a queue ready in advance. The tracking process was supposed to check that someone took over. Scheduling a reminder had not been enough. All four completion notifications examined had failed; Swarm 00 found the results directly in the producing threads. Those events happened close together, but that doesn’t prove the failed notifications caused the initial gap.

On another occasion, a ready assignment was entered in the register. Roughly 3 hours 39 minutes after that entry, no allocation was visible. At about 3 hours 40 minutes, an observer found that work had resumed. The exact start time between the two observations is unknown. The reminder was enabled, but it had produced no useful result over that interval. I don’t know the precise technical cause.

My question was simple: would the work carry on once I hung up the phone? A schedule is not evidence that something ran. That distinction should be visible before anyone promises continuous availability.

We added a watchdog separate from the primary tracking process. Its remit was read-only observation and alerting, not assigning work. For a ready assignment without an agent, the stated threshold in this case required **both** ten minutes of waiting **and** two consistent checks. Missing evidence from the primary tracking process was a separate case. The threshold defines when to observe and alert; it doesn’t guarantee resumption.

The nine logical replay checks were simulated and included successive observations of the same situation. The messaging service really did accept a test alert about a fictional assignment. About two minutes after the service accepted the message, I confirmed receiving it. That establishes delivery of *that alert*, not automatic resumption of real work. In a separate case, work was observed to have resumed around seven minutes after a reservation was recorded, before the second check. No alert was sent. Seven minutes to the observation; neither the first useful action nor a causal link with the watchdog was established. When everything goes quiet, distinguish the component meant to start the work, the one observing its state and the one reporting it. The watchdog and primary tracker still depended on the same wake-up service. Resilience to a shared failure was not demonstrated.

### Figure 5. Two separate observations: a real interruption and a test alert on a fictional assignment

![Two separate observations: real interruption and alert-delivery test](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/05-vigie.png)

*The upper timeline shows two observations of a real handoff interruption; the lower one is a fictional alert-delivery test, not proof of automatic resumption.*

```mermaid
timeline
  title Two independent observations
  section Interruption
    Start : Assignment ready
    +3 h 40 min : Resumption observed
  section Fictional test
    Start : Messaging service accepts TEST message
    About +2 min : Human confirms receipt
```

A further incident taught me something different. At my request, Claude deliberately disabled an hourly trial-status report. Three later trials matched the journal and established that work had advanced, not that it had continued without interruption. A stopped report is not evidence of a stopped campaign. Equally, a running report doesn't prove that the underlying work is moving. “Unknown” is a useful status when the evidence cannot distinguish failure, delay, an intentional stop or a legitimate wait.

## 7. When can I archive a conversation?

I kept asking: “Is it finished? Has Swarm 00 been told? Is Obsidian up to date?” I couldn’t afford to lose the answer in a thousand lines of conversation.

I asked for a verifiable closing record for each assignment: cumulative and elapsed time; lines added and removed, with code distinguished from tests; exactly which tests ran and the evidence; code revision; GitHub status; local receipt; Obsidian and APEX status; receipt by the coordinator; outstanding work and its owner. A thread can deliver its assignment without completing the project: **ASSIGNMENT DELIVERED / PROJECT OPEN**. A thread that stops without a result or a stated condition for resuming is neither finished nor ready to archive.

I also asked that improvements discovered along the way not disappear into the prose. Small, straightforward fixes within the mandate can be made and checked. Findings outside it must be named, documented and referred for a decision; discovering them does not implicitly authorise work. A working thread stays linked to its APEX record. That stops a wish list being mistaken for assigned work, an anomaly for a verified fix, or an interrupted task for a closed case.

That discipline is particularly useful across workstreams already under way: identity and post-quantum work, agent management, integrity and confidentiality. An inventory of 54 lines was revisited and corrected; a further 30 entries were added to the register. Neither number measures work ready to run. I needed to reconcile workstreams with historical evidence to avoid repeating work already validated.

The [detailed Swarm-Lite catalogue count](https://github.com/mo0ogly/swarm-lite/pull/236/files) identifies 111 scenarios: 21 starting cases, 73 variants, 14 situations drawn from the MAST taxonomy of multi-agent system failures, and 3 separate studies. Of these, 106 have a dedicated launcher, including 66 played with a model, across 7,777 published trials. The [campaign dashboard](https://mo0ogly.github.io/swarm-lite/en/dashboard/) tracks cases with a launcher. Five additional scenarios are documented without a dedicated launcher. This is a catalogue count, not 111 successful scenarios or qualified campaigns. The reconciliation itself is documentary, not a new trial.

## 8. Learning from outside conversations

I track relevant conversations separately on LinkedIn, X and Reddit. I match them to existing work, log ideas in tracking records and put forward only reviewed contributions for publication. A practitioner on LinkedIn raised a question about the effects of resuming after an interruption. On a separate fictional Swarm-Lite test bench, an effect observed with an external control in place could not be attributed to Lite alone. There is no established causal link between the practitioner’s account and the campaign. What I wanted was a distinct correction record for each defect observed, followed by a fresh evaluation when authorised. A finding, a prepared fix, a dry run, a merge and a comparative measurement with an agent are five different results.

I also use research to challenge the system. I asked for sources to go through Librarian, each with its version and documentary record, before an independent reviewer challenges our interpretation. I am not looking for papers that agree with me. Does a mechanism already exist? Would something simpler work better? What test could prove me wrong? The findings should feed the course, the article and potential improvements without confusing those three uses.

Cemri and colleagues distinguish multi-agent failures involving system design, misalignment between agents and task verification. Fourney and colleagues’ Magentic-One studies the coordinator’s role. A2A specifies communication between agents. None validates my architecture; they provide points of comparison. A practitioner asking for help on Reddit described a Notion task board, files in Notion or SharePoint, a wish for event-driven triggers and concerns about loops and costs. It was a practitioner’s question, not a deployment result.

## 9. Supervised self-recursion: asking the participants to review the coordination itself

While having this article reviewed, I ran into the very problem it describes. I asked Swarm 00 to collect Claude’s and Gemini’s objections to how I had them communicate. I received a reply attributed to Gemini saying it knew nothing about the exchange. In the intended destination thread, Swarm 00 found both the request and a detailed review of the text and six figures. I couldn’t identify the thread behind the first statement. That leaves me unable to establish either a transport failure or the relative order of the two replies. I cannot assume one session has another’s context.

The two assistants then proposed and illustrated corrections using fictional documents. In Claude’s simulation, the first journal incorrectly implied that the case was closed. The second even exposed a change to the key passage under an unchanged version number. Gemini reported a separate document role-play, likewise keeping the case open when a reply was missing. Swarm 00 reviewed Claude’s four items and Gemini’s seven separately. These were two individual simulations, not comparative measurements between independent agents. A declared reading accompanied by a quotation is evidence to consider, not a measure of comprehension.

I wanted a concrete test of the corrected handoff. Swarm 00 prepared a common entry point in the document vault and fictional material about a library notice. It pointed Jarvis, Claude and a second *already existing* Gemini conversation to the same register. The instructions did not disclose the marker or sentence to find. No complete chat history was copied. All three replies identified the active version in the register and its marker. All three rejected the previous version’s acknowledgement as evidence for the current one. Two reproduced the caveat character for character. Claude retained the words but used two different apostrophe characters. We verified that those readers could retrieve a passage from a specified document. Whether the same caveat survives two successive summaries is a different question. This was a documentary observation across three distinct contexts, not proof of automatic synchronisation, comprehension, universal access or uninterrupted monitoring. The decision remains human.

I call this **supervised self-recursion**: I organise the coordination, observe where it breaks down, ask the participants to challenge the method itself and then have someone check what the revised method actually lets a reader recover. The system does not freely modify itself or authorise its own actions. I remain responsible for this engineering feedback loop, and every proposed improvement remains a hypothesis until tested.

### The problem recurred: the role name and the actual thread differed

After that exercise, another Gemini thread reported that it had no outbound route to Codex. It associated the Swarm 00 role with a conversation identifier that actually belonged to a specialist workstream. I checked the titles of the two conversations in their native application: the stated destination was wrong. The coordinator corrected the routing register and acknowledged that correction.

The original Gemini thread was then identified separately; I received its declared acknowledgement of the correction through a human relay. That acknowledgement demonstrates neither autonomous native delivery from Gemini to Codex nor automatic wake-up of the coordinator. The earlier exercise established that three known contexts could locate a passage in a designated document. It did not test a different thread's ability to locate and wake the correct recipient. This is why the failure could recur after a successful exercise.

I now propose a simpler organisation: **one identified liaison thread per environment or provider**, named `G_swarm_00` for Gemini where several child threads work. Child threads report results and blockers to the designated liaison, retaining document references in the shared register. The liaison sends them to the coordinator, who reconciles evidence and makes decisions; the liaison then returns decisions to the correct children. The pilot of a separate project retains its own authority. A coordinator does not automatically gain access to every application. Each route must be observed in both directions. If native wake-up is unavailable, an explicitly human relay is an option, but must be recorded as such. In Gemini, I had this dedicated thread created and addressed its documentary mandate to it. I verified that it exists and that the request is deposited. Assigning the role establishes neither child-thread activation nor an autonomous return route. The topology remains to be tested end to end.

**Additional diagram: proposed liaison topology (not a deployment record).**

```mermaid
flowchart LR
  A["Child threads in one environment"] --> B["G_swarm_00: identified liaison thread"]
  B --> C["Shared register: request and revision"]
  C --> D["Coordinator: consultation and acknowledgement"]
  D --> C
  C --> B
  B --> A
  E["Thread directory: role, identity, authorised channel"] -.-> B
  E -.-> D
  F["Wake-up / checking to be verified in each direction"] -.-> C
  classDef work fill:#163b5c,stroke:#58c6e8,color:#fff
  classDef gate fill:#47365d,stroke:#bba5fa,color:#fff
  classDef memory fill:#3b4b37,stroke:#f0d260,color:#fff
  class A,B,D work
  class E,F gate
  class C memory
```

### Figure 6. Supervised self-recursion: from an objection to a document test with three readers

![Supervised self-recursion: test the revised handoff using three readers](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/06-autorecursivite.png)

*Three readers recovered the designated version; two quotations matched exactly. This does not establish comprehension or automatic context synchronization.*

## 10. Reproducing the experiment on a small project

### Starter workshop: the library notice

If you’re wondering how to get started with assistants that don’t share a history, begin with an ordinary document and no automation. You can do this exercise on paper, in a folder of Markdown files or in a note-taking app. You don’t need a particular subscription, a shared account or any private information. The person running the exercise keeps the originals.

| Item | Entirely fictional example |
|---|---|
| Register | R1: active notice N2; N1 remains in the history; case open. |
| Notice N1 | Prepare a story reading. One copy is available. |
| Notice N2 | Prepare a story reading. Keep the second copy at the front desk until the reader returns. |
| Reply R-N1 | The reader has read N1 and confirms that only one copy is available. |
| Journal | At the outset, there is no evidence that N2 has been read. |

The reader opens the register and the two notices, identifies the version marked active, quotes the sentence that makes the difference and states what the old reply covers. The person running the exercise checks the answer against the originals. Ask a second person to work from the same material without telling them what the first reader answered. If you play every role yourself, you have an illustration, not an independent trial.

| What you observe | What to conclude |
|---|---|
| The reader quotes N2 and its sentence, distinguishing the N1 reply. | The answer matches. A human decision remains a separate step. |
| The reader cites N1 only. | Historical reply; no evidence of reading N2. |
| The reader doesn’t answer or cannot open N2. | Unknown. Keep the case open. |
| The sentence is reproduced with a character difference. | Record it. Distinguish preservation of meaning from a character-for-character quotation. |

The aim is to observe a discrepancy without rewriting the original. If the test fails, keep the reply and identify what was missing before repeating it with different fictional material. This first test measures retrieval of a passage from a specified document, not comprehension of the entire document. The next exercise asks a different question: does a caveat survive successive summaries?

### Figure 7. A hands-on exercise: one notice, two versions, one caveat

![Manual starter workshop using a library notice in two versions and one caveat](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles-en/07-atelier.png)

*This paper exercise checks version retrieval and the treatment of an earlier reply. One person playing both readers illustrates the method only.*

### Going further: a caveat lost in a summary

Here is the question I’d test: after two handoffs, can the last reader recover the caveat I wrote into the brief? Use the three public texts in the references: MAST v3, Magentic-One v1 and the A2A 1.0.0 specification. Produce a two-page note titled “When can we say the work is finished?” One person can play the roles in turn if the review is labelled a simulation. Since that person already knows the caveat, this illustrates the method; it doesn’t measure information loss between readers. No special account, software, API or private access is needed.

| Step | What to do | What to observe |
|---|---|---|
| 1. Define the assignment | Keep brief R1, a source list with titles, versions, public URLs and relevant passages, the v1 note and a separate journal in a working folder. S1 = MAST v3 §4; S2 = Magentic-One v1 §4.1; S3 = A2A 1.0.0 §3.2.2 (a response can be returned as early as task creation). Record caveat O1: “An acknowledgement is not enough to conclude that the task is finished.” | Each reader can open the same originals. Record any item they cannot access. |
| 2. Produce a baseline | A writes the v1 note with one claim per source and its limits. B checks the originals and produces summary T1, including O1. Give C only T1 at first, with a neutral prompt. C records freely what they take from it, then opens R1, the v1 note and the sources for comparison. Mention O1 explicitly only at the comparison stage. | First establish that C finds O1 in T1. If O1 is already missing, there is no baseline. |
| 3. Test the handoff | B deliberately omits O1 only in a copy called T1-bis. R1, the v1 note and the sources stay unchanged. | C checks against the brief, spots the omission, names O1 and returns “correction needed”. If a separate reader has only the summary, record their inability to verify separately. If C has seen the brief, this variant is not blind. |
| 4. Address the request | After the unprompted reading of the summary alone, give the comparison instruction: “For C, request R1. Reread the specified summary (T1, T1-bis or T2) and brief R1. Check O1 against passage S3. Reply with the summary revision you read, the passage, your objection and the missing item. Do not send anything externally.” | C restates the limitation, identifies the passage and signs the reply in their role. The coordinator matches request reference, revision, recipient, result and caveat. A review of T1 or T1-bis is not a review of T2. |
| 5. Decide | Write a fictional journal: “C finds O1 missing from T1-bis; case open; B delivers T2; old acknowledgement for T1-bis insufficient; C confirms O1 in T2 and cites S3; human decision.” Retain the brief, v1 note and both earlier summaries. Add a separate entry for T2. | The human owner clears the objection only after comparing T2 with R1 and the source. The original note does not change to correct this omission in the summary. If an acknowledgement is missing, first check what arrived. Report documents received, outstanding objections, revisions accepted, working time and waiting time separately. |

Detecting the omission proves only that the check spotted it. Clearing the objection requires checking T2, reconciling it with R1 and recording a human decision. Inability to verify is a separate outcome, not grounds for closure. A summary that erases the objection cannot carry that decision on its own. If C cannot locate a source or the acknowledgement belongs to the wrong version, the case stays open. The human decides.

### Additional workshop: address the correct conversation and check the return path

The revised kit adds a fictional thread directory and an addressed handoff. Reuse notice N2 from the preceding workshop. Give fictional identifiers to a coordinator, a liaison thread, two readers and another thread. Write a request R2-v1 with a destination that does not match the requested role. The coordinator should flag the mismatch without treating the presence of the file as delivery. Preserve the incorrect request; write corrected R2-v2, keeping N2 unchanged, identify the channel that is actually available and record whether a reader needed a manual prompt.

| Step | Evidence to retain |
|---|---|
| Identify | Role, exact thread, request reference and revision, matching directory entry. |
| Address | Deposit or handoff along the agreed route; deposit is not receipt. |
| Consult | Actual signal or solicitation, distinguishing event, timer and manual relay. |
| Acknowledge | Reply from the identified recipient citing the request and active revision; coordinator's journal matching the reply. |
| Return | Liaison returns the decision to the correct child; separate return acknowledgement. |

Do the first round manually using fictional documents. If the recipient does not reply or the route is unavailable, record “unknown” or “route unavailable”, leave the assignment open and do not invent a receipt. A reply for an old address or revision does not acknowledge the new request. A successful manual handoff does not establish automation; that would require a separate authorised exercise observing both directions. Do not configure tools or access for this workshop.

### A separate document demonstrator

At my request, Swarm 00 also prepared a small local demonstrator using Markdown notes. Its author reported seven successful local checks. The private archive and its integrity were checked separately, without running the script again. The program signals a note and its fingerprint in the terminal. The reply is fictional; acknowledgement is deliberate and tied to the content of the note. Even a small edit yields a different fingerprint. The old acknowledgement does not establish receipt of the new version.

The program does not understand the referenced document, validate the reply or verify who read it. It has no connection to a model API, APEX or GitHub, and cannot wake Claude by itself. If the recipient isn’t connected to the signal, the reader passes the note along manually. A silent terminal proves neither reading nor delivery. The demonstrator illustrates limits of local notification and acknowledgement; the workshop above runs entirely without it. The private archive is not published.

The two-summary workshop complements the retrieval test in Figure 7. They are separate tests.

## Conclusion: an agent that talks is not necessarily collaborating

I used several providers because I wanted to experiment, not because three models must be better than one. A full cost comparison should account for compute, storage, rework, human review and time spent waiting, and count the distinct results actually accepted. If one agent is enough, compare against that option. When several assistants are justified, the architecture should let you see each participant’s work, context, decisions and limits of evidence.

I had to make three functions explicit: working memory, asynchronous handoff and a way to check incoming requests. A different setup might use events instead of a periodic wake-up. That is a choice worth comparing, not proof that APEX is a universal solution.

Supervised self-recursion also means revisiting the working method when its limitations show up. Feedback should be able to change my diagnosis and my next experiment, not just confirm my approach.

If you already work across providers, how do you check that the right participant handled the right version of a request? How do you spot a break in coordination when none of the agents can tell you it is stuck? And how much of what you spend goes on coordinating the work rather than producing the result?

## Methods appendix: what the evidence supports

| Observation | What it establishes | What it does not establish |
|---|---|---|
| Several threads could use APEX and Obsidian | A transferable record and consultable history | Automatic sharing of context or systematic reading |
| Addressed Swarm 00/Claude exchange, about 5 min 28 s | A reply matched to this exchange | Every route between threads, guaranteed latency or a causal trigger |
| Earlier request to Gemini without an acknowledgement | A mismatch between destination, selected model and receipt; separate from the later documentary review | A ranking of models |
| Lite and Rust cloud-to-local demonstrations | Transport of deliverables at an identified revision; targeted tests | Qualification of the integrated product |
| 1,378 lines; 40.5 cumulative minutes; 18 minutes elapsed | Verified volumes, reported durations, estimated overlap | Equivalent human productivity, production-code output or a machine-to-machine comparison |
| Gap in assigning the next job, about 3 h 40 min | Interruption observed despite a reminder | Precise technical cause |
| TEST alert received | Delivery of that test message | Service resilience or automatic resumption of real work |
| About seven minutes to observed resumption | One observed interval | A general guarantee or a causal effect of the watchdog |
| Fictional Lite campaign | Effects observed within that campaign’s scope | An effect in the integrated product or in real production |
| Local watcher | A note’s name and content compared with a voluntary acknowledgement | Reader identity, established reading, document validation or autonomous wake-up |
| Supervised self-recursion: consulting the fictional register | Three replies agreed in substance; two quotations matched character for character. Separately, two individual simulations. | Automatic synchronisation, comprehension, uninterrupted monitoring or a result generalisable to every new thread |
| Routing correction after the workshop | Incorrect thread identity observed, register correction acknowledged, reading declared by original thread via a human relay | Native outbound delivery, autonomous wake-up or availability of the route to another agent |

**Definitions.** A skill is a reusable procedure. A workflow organises steps; a rule states a decision criterion; a hook is a function associated with an event. APEX is a skill for coordinating agent work, structured into four parts. The OODA loop operates within the bounded execution of each assignment; gates and journals document the decisions. Naming a mechanism does not demonstrate its reliability.

**Measurement limits.** Relative intervals and counts come from the register and observed exchanges. Private dates, clock times and documents are not published. Detailed handoff and alert-service traces are separate records. Scientific results from Lite campaigns have their own protocols, revisions and denominators. This is an engineering field report, not a product validation paper.

## Public references

- Swarm-Lite, scenario catalogue, [documentation revision PR 236](https://github.com/mo0ogly/swarm-lite/pull/236/files) and [campaign dashboard](https://mo0ogly.github.io/swarm-lite/en/dashboard/).
- Cemri et al., *Why Do Multi-Agent LLM Systems Fail?*, 2025, v3. [Read the paper](https://arxiv.org/abs/2503.13657v3).
- Fourney et al., *Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks*, 2024, v1. [Read the paper](https://arxiv.org/abs/2411.04468v1).
- Agent2Agent Project, *Specification*, version 1.0.0. [Read the specification](https://a2a-protocol.org/v1.0.0/specification/).
- Practitioner discussion in r/AI_Agents, consulted during the review: [read the discussion](https://www.reddit.com/r/AI_Agents/comments/1yv9db0/whats_the_simplest_reliable_setup_for_multiple_ai/).

## Try the exercise yourself

- [Download the APEX document workshop kit (English ZIP)](https://github.com/mo0ogly/swarm-lite/blob/05690530b3b4538f36c9748052b8659d8feeb3f2fc72eaa439930e46823b1292/docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-EN-r2.zip) or [the revised French ZIP](https://github.com/mo0ogly/swarm-lite/blob/05690530b3b4538f36c9748052b8659d8feeb3f2fc72eaa439930e46823b1292/docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-FR-r2.zip). Eleven Markdown files, including a thread directory and addressed handoff, with a fictional example, a teaching version of an APEX record, version notes, a register, a journal and criteria for checking a reply. The exercise is manual: no installation, scripts or private files. It is distinct from the production mechanisms of either project.
- [Swarm-Lite](https://github.com/mo0ogly/swarm-lite): the Python research and documentation project on which I ran some of these experiments.
- [Swarm](https://github.com/mo0ogly/swarm): the separate Rust project. The observations and results here do not establish general qualification of either product.
