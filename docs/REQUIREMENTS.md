# Assignment requirements and product status

Audit date: December 1, 2026. Source: professor's Final Project Outline, supplied by the team. Final hand-in: December 8 at 5 p.m. Eastern. This file accompanies the proposed UI iteration; new UI code is not on main until its PR is merged.

Legend: ✅ verified setup/artifact; 🟡 partial/draft/in progress; ⬜ pending; ❔ team must confirm. A file's existence does not mean its evidence is complete.

| Requirement | Status | Evidence / remaining work |
| --- | --- | --- |
| Team of 1–3 | ✅ | Jacobo and Daniel |
| Submit project prep in Icerynk | ❔ | Cannot verify course-site submission |
| Form/join submission group in Icerynk | ❔ | Team must confirm |
| Class organization access | ✅ | Repo in gen-ai-lab-f26 |
| Public repository created from project-template | ✅ | Academic-Weapon-Bot |
| Teammates have write access | ✅ | Both authors have pushed project contributions |
| Keep one active shared project | 🟡 | New repo active; old repo retained as history backup; update submission links |
| GitHub Pages from main /docs | ✅ | Setup and successful deployment checked Nov 29 |
| Product Page pitch | 🟡 | Draft; reconcile with current brief and implementation |
| Product Page real screenshot | ⬜ | No real-product screenshot yet |
| Product Page demo link and evidence | ⬜ | Video/real-user comparison pending |
| INTENT.md one-page brief | 🟡 | Required sections drafted; check final length, costs and evidence |
| Specific reachable user | ✅ | Daniel, with self-reported six-course workflow |
| Before/after workflow | ✅ | Documented; after workflow labeled planned |
| Falsifiable core claim / value over plain chat | 🟡 | Defined; advantage not measured |
| Trust and human review | 🟡 | Source/conflict behavior specified; complete review not implemented |
| Cost per run, measured over repeated runs | ⬜ | No paid foundation calls; full run cost unmeasured |
| First-50-users plan | 🟡 | Proposed classmates/student groups; flesh out credible distribution/support |
| Working prototype end to end on real inputs | 🟡 | Real user profile works; no integrated course question/answer yet |
| Real tools/code for unreliable model tasks | 🟡 | Saved-record verifier works; live source import/extraction pending |
| Secrets outside GitHub and .env.example | ✅ | Placeholder/exclusion setup; continue checking each change |
| Coding-agent instructions (AGENTS.md) | ✅ | Template rules and local-data requirements retained |
| TEST_LOG.md | 🟡 | Automated results recorded; baseline/outside evidence incomplete |
| Fair manual/plain-chat baseline | ⬜ | Plan exists; comparison not run |
| At least five structured product checks | ⬜ | Planned checks; unit tests alone do not satisfy end-to-end evaluation |
| At least one adversarial/failure test | 🟡 | Invalid/missing-source unit cases exist; product-level test pending |
| 2–3 uncoached outside testers | ⬜ | Tester plan exists; teammates' dry runs do not count |
| At least one real outside-test failure fixed and retested | ⬜ | Daniel found README friction; initial fix proposed here, outside retest pending |
| 90-second backup video | ⬜ | Pending |
| Slides accessible to NYU or PDF | ⬜ | Pending |
| Two lines explaining individual ownership | ⬜ | Final ownership needs recording |
| 5-minute live demo + 2–3-minute Q&A | ⬜ | Due Dec 8; show real task, working product, failure/fix and honest readiness |
| Submit repo, live page, brief, log, video and slides | ⬜ | Dec 8, 5 p.m. ET |
| Jacobo: two commit days Nov 24–30 | 🟡 | Nov 29 on main; Nov 30 in PR #4 pending merge; grading subject to professor |
| Daniel: two commit days Nov 24–30 | ❔ | Nov 30 visible in active repo; check earlier old-repo history |
| Each person: two commit days Dec 1–7 | 🟡 | Dec 1 contributions recorded; each needs another day |
| Git name/email attribution | ✅ | Linked author accounts visible; configure each local checkout too |
| Individual teammate feedback | ⬜ | Each submits by Dec 9, 5 p.m. ET |
| Learning with AI 5 in Cave | ✅ | Jacobo reported completion; Daniel must confirm his own |

## Product features (team choices, not extra professor requirements)

| Feature | Status |
| --- | --- |
| Persistent local profile and Terminal onboarding | ✅ Implemented; user demonstrated profile reload |
| Saved-record deadline comparison | ✅ Implemented and unit-tested |
| Button onboarding and local dashboard | 🟡 Added in this UI PR; browser/Mac test pending |
| Workflow preview | ✅ Planner implemented; UI added here; no AI answers |
| Course snapshot list in dashboard | 🟡 Implemented here; tested with fictional local files |
| Brightspace connection probe | 🟡 PR #4 open; live NYU access untested |
| Actual assignment/file import and refresh | ⬜ Not implemented |
| Course search and source-linked AI chat/tutor | ⬜ Not implemented |
| Granola transcripts and calendar connections | ⬜ Not implemented |
| Corrected-deadline refresh and change history | ⬜ Not implemented |
| Answer evidence reviewer | ⬜ Not implemented |
| Weekly rundown, study plan and progress report | ⬜ Not implemented |
| Daily/weekly notifications | ⬜ Deferred; no automation scheduled |
| Effort suggestions and external research | ⬜ Later feature proposals |

Rubric: user problem/product case 25 points; working prototype/guardrails 25; evaluation/real-person testing 25; live demo/clarity 25. Missing a weekly individual commit requirement costs 5 points; skipping teammate feedback costs 5 points. Final readiness is not established by the setup checkmarks.
