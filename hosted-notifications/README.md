# Academic Weapon hosted reminders

This is a separate, small notification service. It does not host the student's documents or chatbot. The local app synchronizes a whitelist of reminder fields through a signed-in, protected browser connection after email verification and hosted-delivery selection.

## Stack and setup

Next.js + Vercel Workflow 5 + private Vercel Blob + Resend HTTP API. Versions are pinned in package-lock.json. Deploy this folder as the project root. In the hosting dashboard configure the names in .env.example; never commit secret values. The private store is required. AW_ALLOWED_EMAILS is an explicit comma-separated beta allowlist; no public open enrollment is supported in this revision. Resend's sandbox sender only supports the provider account's own recipient; add/verify a domain before enabling other students.

Use `npm ci`, `npm test`, then `npm run build`. No Vercel paid-plan upgrade or external cron service is required by this design. Platform/provider account quotas still apply. A deployed build and configured flags alone do not verify actual sending, durable wakeup or inbox delivery.

## Connection and schedule

1. The local app creates a random device token in its private data directory (0600). It is never put in GitHub or a URL. For the protected browser bridge it passes briefly through app/page memory to the exact trusted service origin; it is not written to browser storage. The separate private self-test page uses a test device token in sessionStorage so a reload can retain that test subscription. The HTTPS service hashes it to address one private subscription record.
2. Request a six-digit code for an approved email. Codes expire in 15 minutes; attempts are limited, with per-email cooldown/daily caps. The provider key remains server-side.
3. Verify the code. The client sends only selected assignment titles/classes/dates/conflict flags, preferences, captured source-change metadata and an optional recorded practice summary. Source text, transcripts, conversations, grades/profile and AI keys are not uploaded. Scores are labelled AI-assessed/student-recorded; neither is an official grade.
4. A durable workflow sleeps until the next local-time delivery slot, using timezone-aware DST handling. It reads the latest snapshot after waking. The laptop can be closed. It does not use the free daily cron as a minute-accurate scheduler. Weekly is Sunday; important-only filters milestones and unseen selected updates. Empty reports are skipped.
5. State changes to time/frequency/on-off invalidate the old generation. Snapshot changes such as Mark done are read at send time. Starting/retrying the same workflow uses a deterministic start hook. The workflow rolls over to another run every 30 occurrences to bound event history. A snapshot not refreshed for 120 days expires; reopening/syncing can restart it.
6. Compare-and-swap private storage writes reserve a slot before send, and Resend receives a stable idempotency key. There is no automatic resend after an uncertain provider result. Pending/accepted means the provider accepted the request; delivered means the provider reports acceptance by the receiving mail server, not proof that the person read it or that it avoided spam. The recipient's inbox is the final check.
7. The email has a signed, scope-limited unsubscribe link. GET shows a confirmation; POST turns delivery off. Subsequent automatic sync cannot undo unsubscribe. Explicit off→on in the local app can reactivate. A send already in flight may finish.

API: POST `/api/reminders`, bearer device token, JSON action `enroll`, `verify`, `sync`, `status`, or `test`. Cross-origin requests to the service API are rejected. The browser bridge calls it from the service’s own origin with the device token and the browser’s existing Vercel login. `test` additionally needs explicit consent, a stable request ID and verified enabled subscription; three test messages/day maximum. The 60-second test uses the actual durable workflow, not a browser timer. `/api/health` returns configuration flags only. Private student storage is never exposed as a public URL.

Outer hosting login protection is distinct from the service's own authentication. Vercel SSO stays enabled: local synchronization uses the protected browser bridge, and unsubscribe links also require authorized Vercel sign-in. Do not expose bypass tokens, copy browser sessions or leak provider credentials to avoid that boundary.

## Testing and limits

`npm test` includes verification/rate limits, tenant isolation, 50 concurrent duplicate attempts, provider uncertainty, disabled generations, persistent unsubscribe, DST/scheduling, snapshot minimization, saved date conflicts and safe rendering. Tests use memory storage and a fake provider; they do not prove actual Blob consistency or inbox delivery. Python client tests cover private token storage, no redirects, minimal upload payload, cancellation and no local-SMTP fallback. A real test must verify the hosted API, private storage, provider receipt and recipient inbox independently.

Local source sync remains necessary to learn new Brightspace changes. The service reminds from saved data, shows the source sync timestamp and never invents a newer deadline. Cancel/off while the local machine has no connection cannot reach the server; use the email unsubscribe link. A source/course removed locally is excluded after the next successful sync. Rate/verification records and the latest reminder snapshot live privately in Blob; delivery history is capped at 90 records. This beta does not provide account recovery, an institutional integration, a guaranteed delivery SLA or automatic coursework submissions.


## Protected connection (Vercel SSO stays enabled)

The final beta keeps the outer Vercel login wall. `/connect` is a protected popup opened by the local app. It exchanges messages only with its opener, an exact loopback origin, and a random session nonce. The app accepts replies only from the exact service origin/window/nonce. It never extracts, stores or forwards Vercel cookies, nor uses an exposed hosting bypass token. After login the browser performs same-origin API calls; device/email verification remains required inside the service.

Keep this connection open while using the app to synchronize new reminder data. Scheduled cloud sends continue after the connection and local app are closed. If it is closed or login expires, new changes wait for the next protected sync; the UI must not describe a failed cancellation as confirmed. A first login can detach a popup; return to the app and retry the connection after signing in.

This is a private beta: participants need authorized Vercel access. General student signup without a Vercel account is not implemented. `/self-test` provides a protected owner-only test with fictional assignments, practice scores off, explicit verification/send controls and a Stop test reminders action. Verifying another device for the same email deactivates the prior device subscription, preventing reinstall/new-user tests from accumulating duplicate reminder subscriptions.


Build integrity: `npm run build` also validates the generated registration manifest. The installed compiler discovers directive statements on their own lines; keep `use step` and `use workflow` directives formatted that way. The build fails if either workflow or any of the four application steps is absent. This check addresses the missing-step failure found in the first live delayed test; fixture mail tests alone did not catch it.


Live owner-beta check (Dec 8): protected sign-in and application verification succeeded. Two separately requested delayed fictional reminders reached the authorized Gmail inbox; the final delivery record persisted accepted, and turning off persisted after refresh. A delivered provider event was not established. The first run failed packaging and sent nothing; the next exposed a version-write issue, corrected with fresh uncompressed reads while retaining conditional writes. See TEST_LOG.md. Sandbox delivery added provider tracking; the template alone must not be described as a tracker-free delivered email. Local Mac bridge interaction, broader enrollment and long-term scheduling remain separate acceptance checks.
