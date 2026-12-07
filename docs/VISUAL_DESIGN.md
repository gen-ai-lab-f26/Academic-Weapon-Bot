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

## Visible-motion revision

The first companion was confined to goals setup. This revision adds a larger waving/blinking companion directly on Home, so it is visible during normal use. Navigation, connection icons, goal glyphs and Home action symbols now have visible but restrained looping motion.

Class cards use full-bleed rounded illustrated covers inspired by the Panora composition: saved-file count pills, large real class names, colour palettes and moving organic sculptures. These are CSS artwork rather than copied mountain photographs. Syllabus/slide gaps remain visible; detailed source controls remain in an expandable section and repair remains a direct action.

The study partner has a dark masthead and interface with a locally drawn 1,000-point rotating/rippling orb. Its brighter state is tied only to an actual pending chat request. This is decorative art, not an audio/microphone feature or an indication that AI is configured. No fake voice controls or generated study answers were added.

A persistent Motion control pauses decorative CSS effects and the orb loop. System reduced-motion settings default to a static presentation. The orb throttles to roughly 30 frames per second and stops scheduling frames when off-screen or the tab is hidden. No class text is used in the artwork; colour comes from a local stable hash of the class name. No network/analytics/AI calls are made by the motion code.

Checks: all 177 existing Python tests pass. JavaScript syntax/provider checks and HTML reference/nesting checks pass. A new motion test exercises pause/resume, persisted preference, reduced motion, hidden-tab suspension and off-screen suspension with a mocked drawing context. Local motion CSS/JS endpoints return expected content. The cloud browser could not connect to the local preview and the follow-up error page was not controllable under browser policy; no visual browser or mobile screenshot result is claimed. A real Mac view remains required before merge.

## Living artwork, touching hands and upcoming calendar panel

Added independently animated transparent human/robot hand layers that approach and touch, an original generated green glass-swirl sculpture in class covers, and the user-supplied halftone cloud texture drifting behind the interface. New local WebP assets total approximately 586 KB. The two artwork assets were generated with the built-in image tool; the cloud texture was supplied by Jacobo. Existing static hero is retained for comparison.

Study entry points now share the particle-orb renderer with the main chatbot. Dynamic canvases are observed, throttled and suspended offscreen/when hidden. Pause-motion and system reduced-motion cover the new effects. The calendar uses a glass capsule with the next saved date, real upcoming counts, category badges and original conflict warnings; unknown times remain unknown and all-day display dates do not shift to the prior day. No invented productivity statistics, API calls, timers or completion states are introduced.

Validation: all 177 Python tests passed. JS syntax, provider readiness, motion lifecycle and new upcoming-date filtering checks passed. HTML checks and local asset endpoint checks passed. Real desktop/mobile visual review remains outstanding: the cloud browser could not reach the local server. No live provider, Brightspace, Drive or outside-tester success is claimed.

## Neutral clouds and settled reach revision

User screenshot showed green from several composited layers: page base, pointer wash, ambient orbs, cloud colour filter and hero gradient. Removed the page wash/orbs and cloud tint, using a charcoal background with grayscale clouds and a neutral ivory/silver hero. Removed the purple decorative companion from Home/setup. Study entry particle orbs remain.

The hands now reach once on entry and hold contact. Short staggered starts, shallow arcs and deceleration replace the repeated in/out translation. This remains layered 2D artwork, not rigged finger animation. Reference: IBM classic animation principles (https://www.ibm.com/design/language/animation/classic-principles/) for arcs, overlapping timing and settling. Reduced motion shows the final touch pose.

Validation: JS provider/motion/upcoming checks passed; no backend behavior changed. Visual review on a Mac is still required; no rendered browser result is claimed.

## Cobalt hand reference revision

Replaced the hero hand artwork with an original transparent, blue rim-lit human hand and graphite/chrome robot with cyan joints. Asset: academic_assistant/static/hands-cobalt.webp. Generated with the built-in image tool from Jacobo's reference; prompt requested a 3:1 transparent pair, human left, robot right, centered near-touch, natural skin, graphite metal, cyan joints and no text/background. Original PNG retained. Cobalt gradient/grid and centered live HTML copy now match the reference mood. Recalibrated split and final translations for the new asset; single reach and reduced-motion final pose retained. No functionality or provider changes. Browser visual review remains outstanding.

## Consistent deep-blue workspace

Added cobalt.css as the final shared palette layer. Sidebar, class covers/bodies, setup/preferences, connection panels, calendar/agenda, inputs, dialogs and tutor now use navy surfaces, pale text and cyan highlights. All class swirls retain motion with one coherent blue treatment; status warnings retain amber/red distinction and text labels. Cloud contrast is reduced to support reading. Existing hero, source controls, consent and provider logic are retained. No extra animation or network dependency.

Validation: provider, motion and upcoming UI checks passed; Python compile and static route wiring checked. Visual desktop/mobile review remains outstanding; no browser rendering or contrast certification claimed.
