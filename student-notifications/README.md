# Student-owned scheduled email

This optional path runs in each student's own Google Apps Script project. There is no shared developer sender, Vercel account, Resend account, sending domain or paid email API key. After setup, Google runs the timer even when the local app and computer are closed. Source imports still need the local app: the schedule uses the latest successfully synced reminder snapshot, not a live Brightspace connection.

**Status: implementation and simulated tests complete; live Google authorization, deployment, delayed sending and inbox receipt have not yet been verified for this new route.** The earlier successful Resend tests validate the separate hosted beta, not this script. Do not present it as a finished one-click Google integration.

## In-app setup

1. Use your own local profile and Google account. Browser incognito does not create a separate app profile; shared Macs need a separate `ACADEMIC_ASSISTANT_DATA_DIR` outside Git.
2. In Setup & help → Email notifications, choose **My Google account** and save your notification address/preferences.
3. Select **Prepare my private installer** and **Copy installer**. The generated installer includes a unique per-profile pairing key. Do not put this generated copy in GitHub, screenshots or a shared Google project. Only the placeholder template `Code.gs` belongs in Git.
4. Create a new private project at https://script.google.com/home/start in your own account. Replace Code.gs with the generated installer. Run **setupAcademicWeapon** in the editor and review Google's authorization. The script uses MailApp (send only, no inbox read), the effective account identity and its own timers. If your school/Google policy blocks approval, stop; do not bypass a block.
5. Deploy → New deployment → Web app. Execute as **Me**, with endpoint access **Anyone**. This makes the endpoint addressable; the generated pairing key is required on every read/sync/test request. It does not make your project source or saved reminder data publicly readable. Someone who obtains the generated installer/key can control reminders and read their stored metadata: keep it private.
6. Paste the resulting HTTPS `/exec` URL into the app and select **Connect my reminders**. The app checks the installation identity and that its Google account matches your notification address. No Google password or OAuth token is copied into the local app.
7. Confirm a test email in the app. It schedules a one-off Google timer after about a minute; Google timing is approximate. Check actual inbox receipt independently. Accepted means the send API returned, not confirmed inbox placement.

Setup requires these manual Google steps; it is not one-click. Students need their own compatible Google account. School policies and Google quotas can limit availability. Changing script code requires updating the deployed version, not just saving in the editor.

## Scheduling and privacy

A single recurring timer checks about every 15 minutes after the chosen local time. Daily, Sunday weekly and important-only use the saved selected-class dates and category choices. All-day/unknown times stay labelled; conflicts stay flagged. At most one ordinary digest per local date and three explicit tests per UTC day are allowed. Empty digests are skipped; snapshots expire after 120 days without refresh. These are best-effort reminders, not a deadline/availability guarantee.

Only title/class/date/conflict metadata, preferences and selected optional recorded practice/update summaries leave the Mac for the student's private Google project. Documents, full chat history, provider keys and credentials are excluded. No AI call is made for scheduling or composing a reminder. Private snapshots are chunked below Google's per-property limit, staged under a lock and published with a checked pointer. Mail is fixed to the Google project owner's email; remote input cannot choose recipients, CC/BCC or a different sender. No tracking pixel or remote image is added by this template; mail-provider behavior is outside this claim.

The timer reserves each send before invoking MailApp. Uncertain delivery pauses future sends instead of retrying automatically. Off and the scope-limited email unsubscribe survive background sync; explicit off→on can reactivate. Turn off & disconnect does not claim success until Google confirms; failed cancellation retains the private connection so it can be retried. A send already in progress may finish.

Run **stopAcademicWeapon** directly in your Google project to stop delivery and remove its timers. You can revoke project authorization in your Google account or delete the deployment/project to remove the endpoint. Removing the local app alone does not cancel an already enabled Google schedule. Unsubscribe links grant only the ability to turn emails off; they cannot sync or read data.

## Checks

`node tests/test_student_scheduler.cjs` runs the script with simulated Google services. It covers 50 duplicate scheduler executions, fixed owner recipient, wrong-key refusal, snapshot minimization, staged storage failure, property sizes, explicit-test idempotency, timezone formatting, quota failure, uncertain delivery, off persistence and stale-data expiry. Python tests cover private key files, separate profiles, endpoint restrictions, safe Google response redirects, matching installation/account, cancellation failure and no SMTP fallback. These checks do not prove actual Google authorization, deployment, timer latency or delivery.

Official references: [MailApp](https://developers.google.com/apps-script/reference/mail/mail-app), [installable triggers](https://developers.google.com/apps-script/guides/triggers/installable), [web apps](https://developers.google.com/apps-script/guides/web), [quotas](https://developers.google.com/apps-script/guides/services/quotas).
