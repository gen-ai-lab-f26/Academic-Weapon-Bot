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

## December 7 — simpler Home and general class artwork

Jacobo requested removing the moving geometric class forms and the duplicate Home sections. This is follow-up product feedback, not a third outside test or a retest result. Home now contains Academic Weapon Bot hero → four quick actions (Brightspace, lecture notes, goals, setup help) → My classes this semester. Old connection tiles, calendar/chat shortcuts and goals-summary card are removed; connection status and semester selection remain in Settings.

Class title buttons open saved materials; each card retains source coverage/disclosures and has Let’s study plus Add materials. CSS-generated spheres/rings/waves and floating glyphs are removed. Class covers use a reusable pool of original still artwork (water, forest, architectural glass, earlier glass swirl), with stored identity choices and bounded crop/color variants. New choices are seeded from arbitrary course IDs with collision handling, never a hardcoded course-name list. Existing stored identities remain stable. A finite image pool can be reused when classes exceed its size; each course is not claimed to have a unique generated image.

New local assets: academic_assistant/static/card-water.webp (91 KB), card-forest.webp (154 KB), card-architecture.webp (105 KB). Built-in image generation used generic prompts with no class/private information: wide editorial cobalt water ripples; blue-hour pine canopy/mist; ribbed blue architectural glass/steel. Each prompt specified a darker lower third for HTML text, no UI/text/logos/people/floating primitives. Original PNGs retained; WebP copies served locally, no runtime image service.

Checks: 185 Python tests pass. JS syntax, provider/keyless UI, motion lifecycle, upcoming-date and stable class-visual checks pass. Home structure, script-target/unique IDs and exact-byte/content-type HTTP serving of the three assets passed. No live paid/connector calls or rendered browser/outside-user retest performed.


## Liquid-glass onboarding

Jacobo rejected the flat layered onboarding blobs and supplied a short glossy liquid-orb recording as the motion reference. Replaced the blobs with an original local WebGL scene: deforming three-dimensional surface, moving blue/orange/white studio reflections, refraction and a subtle change across survey stages. The recording/player itself is not embedded or published. No new app dependencies, network assets, provider calls or student data are involved.

Survey questions now use a restrained dark layout, three-line progress indicator, rounded selection tiles with explicit checked state, staggered entrances and short selection pulses. Input targets stay still; existing question IDs, choices and save workflow are retained. Mobile uses a smaller art panel above the questions. Motion pauses off-screen, in hidden tabs, with the global pause control and for reduced-motion preference. Resolution is capped at 440px/320px, drawing at most 25fps; WebGL failure/context loss shows a static fallback without blocking the form.

Validation: 189 Python tests and all five JS checks pass (provider, existing motion, upcoming agenda, class visuals, new survey lifecycle). New coverage exercises stage changes, pause/resume, hidden tabs, off-screen state, reduced motion, unavailable WebGL, compilation failure and context loss. Exact-byte/MIME HTTP checks and HTML unique-ID/script-file checks pass. The shader was compiled and rendered offline via EGL at 0, 4 and 8 seconds and visually inspected; this is not a browser layout/performance or outside-user retest. Mac browser appearance and interaction still require review.


## December 7 — merge review, larger text and blue setup/chat refinement

At Jacobo’s request, reviewed Daniel’s PR #13 before UI work, corrected calendar-origin authority wording and private benchmark output handling, approved and merged via merge commit f45c861. Daniel’s benchmark/quality evidence remains attributed to him and was not rerun with a paid model here.

New user-requested changes: larger body/control text and 18–19px survey priorities; blue raised/inset setup surfaces inspired by the supplied light reference; transparent animated-orb exterior instead of a black square. Every setup step shares the blue material. The study view keeps class selection on the left, help/provider/thread/consent/source/repair controls and conversations, with a compact title, restrained dark-blue surfaces, subtle central orb and simpler composer. Responsive class navigation becomes a horizontal list on narrow screens.

Google report: source inspection did not reproduce a Google handler intentionally routing to Brightspace. The screenshot showed missing Google OAuth registration. Missing registration now opens explicit Google setup without a blank popup; ready accounts use a Google-only validated OAuth destination. Blocked popups do not start an OAuth attempt, errors close the blank popup, configuration refreshes readiness, and status stays visible after authorization. Existing Drive sync continues to use /api/drive/sync; unconfigured Drive opens setup step 3, never the Brightspace step. This is regression-tested routing, not proof of successful authorization on the student’s Mac. Google registration/allowed-account credentials are still required; none were supplied or created in this review.

Validation: 201 Python tests pass, and all seven JS checks pass (provider readiness, existing motion lifecycle, agenda, class visuals, rich text, survey lifecycle and Google/Drive routing). HTML IDs/script references/form ownership and exact-byte/MIME HTTP serving pass. Offline EGL compilation/render confirms the orb’s exterior pixels have zero RGBA and object pixels remain opaque. No browser visual/performance walkthrough, live Google login/folder import, outside-user retest or paid AI call was performed.


## December 7 — approved survey style across the workspace

Jacobo approved the blue survey design and asked for that same background texture, type scale, raised/inset surfaces and simplicity throughout the completed app. Shared blue styling now covers navigation, Home cards/actions, Calendar, materials, settings, dialogs and Study. Existing status colors and source/conflict disclosures remain meaningful.

Study replaces the separate particle scene and spark icon with the same liquid-glass shader as onboarding: a clear central blob above the welcome message, class navigation at the side, restrained composer and secondary provider/help-mode/thread controls under Conversation settings. All existing control IDs, class scoping, AI consent, source search, repair and conversation actions are retained. Study launch icons now use the same liquid image.

Rendering uses one local WebGL surface copied into visible 2D canvases, so adding class buttons does not create many GPU contexts. It draws at most 25fps with a maximum 440px desktop/320px mobile surface, and scales down when only small icons are visible. Newly inserted icons are observed; removed or hidden canvases do not keep the loop alive. Global pause, system reduced motion, hidden tabs and WebGL fallback/context-loss handling apply to every instance. No remote artwork, video, API call or dependency is added.

Validation: 201 Python tests pass; all seven JS checks pass. Updated motion checks exercise one GPU context shared across survey/study/icons, hidden-target exclusion, dynamic icon addition/removal, stage isolation, pause/reduced-motion and failure fallback. HTML IDs/control references/form ownership and exact-byte/MIME serving passed. JavaScript syntax passed. No rendered Mac browser review or outside-user retest was performed here; user’s supplied screenshots are the style reference, not a test of this new revision.


## Follow-up — distinct Home course images

Jacobo added participant feedback that repeated class-cover images with changed shading looked unprofessional despite the liked visual style. Recorded as additional feedback on the same sessions, not another session or retest; no individual participant attribution was supplied.

Root cause: 12 distinct visual IDs resolved through modulo four to four actual files. Corrected to a one-to-one eight-image pool, with a versioned local-storage mapping and collision repair for active classes. Images remain stable across reload/reorder and filters; arbitrary class names work. No tint/crop variants are used as substitute identities. More than eight simultaneous classes necessarily reuse this finite pool. Covers are clipped to their own card, with explicit image/gradient/title layering.

Added original static WebP assets in academic_assistant/static/: card-mountain.webp (alpine ridge), card-dunes.webp (desert at dusk), card-moon.webp (lunar surface) and card-ice.webp (Arctic ice channel). Built-in image generation used four separate generic prompts with no private content. Shared prompt: editorial photorealistic wide 3:2 course-card image, restrained cobalt/navy/silver palette, distinct subject silhouette, dark quiet lower third for HTML titles, no text/UI/symbols/logos/people/watermark/collage. Subject prompts respectively specified a misty jagged alpine ridge at blue hour; sweeping dusk dunes with silver highlights; a cratered lunar horizon against navy space; translucent vertical iceberg walls reflected in dark Arctic water. Original generated PNGs were retained; optimized local WebP files are the app assets.

Checks: 206 Python tests and all nine JS checks pass. The visual identity test now verifies eight distinct actual image URLs and asset existence, not only numeric IDs. Eight distinct image hashes and exact-byte/image-webp HTTP serving checks pass. New artwork was visually inspected as a contact sheet; full Mac layout review and participant retest remain pending.
