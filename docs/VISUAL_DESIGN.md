# Human curiosity: glass UI iteration

This branch changes presentation on top of Daniel's tested PR #10 commit 1210757. The tutor, retrieval, import, credential and semester-selection implementations are retained. Only the local static asset routes change in the server.

## Reference interpretation

- Soft onboarding reference: one question at a time, circular selectable goals, a clear Continue/Back path and a small decorative companion.
- Human/robot reference: an original hand-connection hero image with actual HTML copy and buttons layered on top; image text is not used for functional content.
- Liquid button references: translucent panels, an illuminated circular navigation icon, pill actions, restrained hover/press feedback and visible keyboard focus.
- Green orb/organic surface references: local CSS glass sculptures, mint/lime depth and soft lighting. A small lavender decorative companion adds warmth without replacing labels or controls.

Home stays practical: classes, connection status, source coverage, calendar and the study partner remain real controls. Account, permission and missing-source messages are not hidden by the theme. CSS motion does not call any provider, change saved goals, trigger sync or send analytics. Input hit targets do not continuously float.

## Assets and performance

`academic_assistant/static/hand-connection.webp` is an original generated hero, approximately 90 KB, served locally. No remote image URLs, fonts, animation frameworks, trackers or runtime CDN dependencies were added. `glass.css` is a separate presentation layer so the earlier theme and app logic remain easy to compare. A solid background and normal borders remain usable when backdrop-filter is unavailable.

Original image prompt: "Premium photorealistic 3D editorial composition of a natural human hand from the left and an articulated chrome robotic hand from the right, index fingertips nearly touching. Small mint glow, pale ivory/mist background and translucent green/lime glass forms. Extra-wide 3:1 hero, clear upper-left negative space for real HTML copy, hands mostly lower half. No text, logos or watermark." Generated with the built-in image generation tool, then encoded as WebP for the app; source PNG is retained in the working files. Reference screenshots are inspiration rather than embedded assets.

## Accessibility and checks

- Existing form inputs, labels, data consent, API-key setup, navigation and DOM IDs remain intact.
- Decorative art has empty alt text/aria-hidden; functional copy is selectable HTML.
- Keyboard focus, selected checks and text labels accompany visual effects.
- Small-screen breakpoints adapt sidebar navigation, glass panels, cards and onboarding.
- `prefers-reduced-motion` disables decorative animation and hover motion. Higher-contrast mode provides opaque panels and stronger borders.

The existing 177 Python tests pass after the redesign. JavaScript syntax and provider UI checks pass; HTML reference/duplicate/nesting checks pass. Local asset endpoints are checked separately. No executable browser is available in this development environment: responsive appearance, contrast over imagery and actual pointer/keyboard usability still need a Mac browser review before merging. No new live AI or connector success is claimed by the theme.
