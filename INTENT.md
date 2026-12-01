# INTENT.md: one-page product brief

**Product:** Academic Weapon Bot · **Team:** Jacobo and Daniel

## 1. Who is it for?

**User:** Daniel, an NYU Stern senior taking 6 courses. Outside testing: 2-3
additional NYU students before December 8; recruitment pending.

## 2. Their workflow today, and with the product

**Today (Daniel's self-reported estimate, not a timed baseline):** To see what is
due, Daniel opens Brightspace, enters each course and opens its Assignments tab:
~30 seconds per course, 6 courses, about twice a day (~6 minutes/day, ~40 minutes/week). Brightspace's calendar shows posted due dates
across courses, but only what professors enter into Brightspace, not what they
say in lecture about requirements, changes or difficulty. Several deadlines this
semester caught him off guard, and heavy assignments got crammed because he
underestimated them.

**With the product (planned):** One page would list every upcoming assignment across all 6
courses. After each class, a fixed prompt asks his Granola lecture notes what was
said about assignments; those comments are attached to the matching assignment
with the professor's words quoted as evidence. Each assignment would receive a suggested
light/medium/heavy effort label with an evidence-based reason, editable by the
student; this feature proposal has not been implemented or validated.

Current foundation only supports terminal setup, saved profiles and
deadline-record comparison.

## 3. Core claim
Reduce manual steps and time to find course information while matching or improving deadline accuracy and source support versus a fair plain-chat baseline. Not demonstrated yet.

## 4. Why not plain AI chat?

A plain AI chat without connected course sources requires manually supplying
context. Some AI products already support connected notes, so our claim is the
combined course workflow: planned source retrieval, coded date comparisons,
lecture-to-assignment linking, editable effort suggestions and source references.
The current checker compares saved records only. Connections, evidence search
and AI answers remain pending; any advantage must be measured against a fair baseline.

## 5. Where a person checks the AI
Student resolves ambiguous source conflicts and signs in when a refresh requires it. Saved evidence remains usable offline with last-sync labels. Sources are not reconnected for every chat. No autonomous submissions or calendar/grade changes. Answer-review logic must flag unsupported claims; it cannot guarantee zero hallucinations.

## 6. What one run costs
No paid calls in the current skeleton. Integrated cost per run: [not measured]. Budget: no additional API spending without approval. No cloud model or local model selected yet.

## 7. First 50 users
Proposed: NYU classmates and student groups after successful outside testing. Distribution and support plan: [untested].

## 8. Not building yet
Scheduled refresh prompts, exam notifications and external research tools are deferred. Next priorities are source-access feasibility, graphical onboarding, course search, verified answers and calendar/Granola connections. No finished chat agent or dashboard exists yet.

## 9. Riskiest assumption
NYU Brightspace access can support a reliable initial import and practical refresh without frequent manual uploads or sign-ins. Test one AI Lab course before expanding scope.

Personalization: three setup questions cover main uses, semester goals and study schedule preferences; course priorities follow import. Store answers locally, reload for every request and let users edit them.
