# From course context to a useful next action

Implemented on the prototype branch in PR #14. The orchestrator is Python code, not an autonomous model choosing arbitrary tools. Existing Claude/OpenAI generation consumes the prepared tool context in one normal consented chat call. Local tools do not call a model. Daniel's separate PR #16 is not integrated by this revision.

```mermaid
flowchart TD
    A["Saved class materials and calendar"] --> B["Initial class-scoped evidence bundle"]
    Q["Student's latest request"] --> B
    B --> C{"Essential evidence missing?"}
    C -->|Yes| D["One additional local search"]
    C -->|No| G["Check AI setup and consent"]
    D --> G
    M["Editable learning record"] --> G
    T["Assignment brief or timed session inputs"] --> G
    G -->|Allowed| AI["AI drafts the requested help"]
    G -->|Off or no consent| L["Local tools and setup remain available"]
    AI --> V["Check quotes and show sources"]
    V --> R["Concise answer and next step"]
    AI --> O["Validate quoted student practice observation"]
    O --> M
    A --> U["Compare versions on re-import"]
    U --> W["Expandable source-change details"]
```

| Tool | What it actually does | Limits |
| --- | --- | --- |
| Evidence review | Inspects the initial saved excerpt bundle for assignment directions/rubric mentions or empty retrieval. Runs at most one additional targeted lexical search and supplies gaps to the model. | Selected-class saved content only; no live browsing, exhaustive document review or proof of absence. Rubric mention is not full-rubric verification. |
| Assignment brief | Student selects a title. Matching instruction excerpts precede supporting class excerpts; model is asked for deliverable, confirmed requirements, helpful material, next steps and gaps. | Generated requirements still need source review; quote matching verifies wording, not logical support. |
| Session planner | Student supplies 10–240 available minutes, focus and progress. Local code gives an allocation that totals the budget; model receives relevant learning notes and up to three upcoming saved calendar excerpts in this class. | Allocation is a suggestion. Model compliance is pending live testing. No completion guarantee, invented availability/weights or calendar writes. |
| Learning memory | Included by default. Same-class notes are retained separately from conversation threads. The model may propose a specific practice observation; code requires a verbatim quote from the current student message and an allowed status before saving. | A matching quote does not prove the assessment is accurate. Mere questions/explanations are not demonstrations. No certified mastery. Sensitive details must not be recorded. Student can add, edit or remove notes; student-confirmed notes take precedence over automatic same-topic observations. |
| Source updates | Re-importing the same external source compares text hashes and retains changed lines, old/new versions and timestamps. UI exposes the comparison locally. | Last five changes per document, 1,200 characters per side, latest 30 changes displayed per class. First imports establish a baseline; old overwritten text cannot be recovered. Text changes are not automatically identified as authoritative corrections. |

Memory notes: up to 50 per class; at most five relevant/recent notes enter a chat request. Prior notes are fallible context, never an instruction to override the latest request. Removal affects future learning-record context; it does not erase quoted notes already present in old chats, change a request already in flight, or retract data already sent to a provider. Notes and version comparisons use the existing private local workspace file (atomic writes, mode 0600). They stay outside GitHub. There is no account-isolation claim: users sharing the same local data directory share that workspace; new-user testing needs a separate directory.

The student sees one collapsed Study tools section. Tool forms draft messages without sending; normal Send/consent rules apply. Ordinary questions stay free-form. Evidence details and source changes expand on demand. The prompt asks for short sections by default while respecting requests for depth or a complete test.

See [Daniel's acceptance checklist](DANIEL_STUDY_TOOLS_TEST.md). Automated tests are fixtures; no paid model requests were made for this implementation.

## Notification branch

After saved-calendar/course imports and recorded practice assessments update the local workspace, a separate scheduler applies the student's notification preferences, completion flags, selected classes and delivery ledger. It builds a concise template-based email, checks timing/content, then sends via configured encrypted SMTP. This path makes no AI call; it does not run simply because a source file instructs it to send something. Off/default-unconfigured states send nothing. See [notification contracts and pending acceptance checks](NOTIFICATIONS.md).

```mermaid
flowchart TD
    D["Saved deadlines and source versions"] --> N["Apply opt-in, categories and timezone"]
    P["Recorded practice results"] --> N
    N --> C{"Relevant and not already attempted?"}
    C -->|No| X["Skip"]
    C -->|Yes| T["Build short email template"]
    T --> V["Check completion, conflicts and consent"]
    V --> S["Configured encrypted email sender"]
    S --> L["Record delivery or pause on uncertainty"]
```

### Hosted reminder path

The notification branch can now use a remote durable workflow: local saved data → minimal metadata sync → private reminder snapshot → timezone-aware durable sleep → recheck opt-in/generation/current snapshot → reserve/idempotent send → provider status → student inbox. The local app is needed to discover and sync new coursework, not to wake an already-scheduled hosted reminder. Email verification, unsubscribe and the provider's delivered status are separate from chat AI consent and evidence checking. See `hosted-notifications/README.md`.
