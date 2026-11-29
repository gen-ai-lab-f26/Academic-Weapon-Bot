# Academic Weapon Bot

A local academic assistant being built to help NYU students track deadlines, organize course information and study from their own materials.

[Code](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot) · [Testing log](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/TEST_LOG.md)

**Status: foundation only.** Terminal onboarding and saved-deadline comparison work. Brightspace, Granola, calendar connections, AI answers and a graphical dashboard are pending.

## Who it's for
**Initial users:** Jacobo and Daniel; 2–3 outside NYU student testers still to recruit.

**Today:** Students check course pages, lecture notes and calendars separately, repeatedly supplying context to AI chats.

**Intended experience:** Connect sources once, ask a question, and receive a direct answer with evidence and visible freshness. Study recommendations reflect editable local preferences.

## See it work
[Product screenshot and 90-second demo video pending. The template demo image is not evidence of our product.]

To try the foundation locally, follow the repository README. No hosted agent is available.

## How it works
1. Ask three short setup questions and save a local profile.
2. Reload that profile for each request; current command displays a workflow plan.
3. Compare already-normalized saved deadline records with code; flag conflicts and missing timezones.
4. Student reviews ambiguity and decides when to reconnect expired source sessions.
5. Planned: direct AI answers with course references, Granola passages, calendar context and freshness labels.

## Evidence
Baseline planned: plain ChatGPT with the same underlying materials; separately compare end-to-end manual effort. No comparative product results yet.

| Check | Plain-chat baseline | Current foundation |
| --- | --- | --- |
| Persistent preferences | [Pending] | Automated unit check passed on Nov 28 |
| Conflicting deadlines | [Pending] | Saved-record unit check passed on Nov 28 |
| Timezone equivalence | [Pending] | Saved-record unit check passed on Nov 28 |
| Stale evidence | [Pending] | Saved-record unit check passed on Nov 28 |
| Missing timezone / incomplete source | [Pending] | Saved-record unit check passed on Nov 28 |

These unit tests are not real-user evaluation or proof of superiority.

### Outside testers
[Pending 2–3 uncoached testers outside the team.]

### What broke, and what we changed
[Pending a real observed user failure and a validated fix.]

## What it costs
Current foundation makes no paid API calls. Full cost per integrated run and at 50 users: [not measured].

## Our call
**Needs another round.** A working foundation exists, but source access and the end-to-end assistant have not been demonstrated.

## Build log
### Initial foundation · November 28
Created terminal onboarding, persistent local preferences, request planning and saved-deadline comparison. Nine automated tests and an onboarding smoke check passed. Source connections and dashboard were not built.

### Template migration · November 29
Prepared transfer to the professor's public template-based repository, retaining website configuration and the original repository's history separately. No source integrations added.

### Build studio · December 1
[Pending.]

### Final demo · December 8
[Pending.]

## Who did what
[Jacobo and Daniel to record individual ownership and meaningful contributions.]

Models and tools used: Codex for implementation; Python standard library for runtime. No runtime AI model connected.
