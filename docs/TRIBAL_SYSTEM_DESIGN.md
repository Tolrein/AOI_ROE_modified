# NY Tribal System — design draft 0.2
Status: design only; no runtime changes. Existing NY Core smoke tests passed selected checks. Await engine audit before implementing government or diplomacy APIs.

## Player loop
Independent highland communities negotiate cooperation, maintain local autonomy, respond to raids and tribute demands, and appoint temporary judges. Shared identity does not require political unity. Confederation can dissolve; monarchy is optional. Biblical narratives inspire scenarios, not a fixed chronology or a claim that twelve territorial tribes existed in 1200 BCE.

## State model
Each member remains an independent country initially. Proposed country variables (0–100): existing ny_israelite_identity, ny_tribal_autonomy, ny_centralization; new ny_confederation_trust, ny_external_threat, ny_war_exhaustion, ny_judge_authority. Membership and judge office are separate from these indices. Do not equate government type with diplomatic membership. No automatic annexation. Levites are a dispersed institutional network, not a territorial tribe.

## Institutions
Zekenim: local elders approve obligations; Gibborim: military leaders; Lewijim and Kohanim: overlapping religious networks with differing local interests. Szofet: temporary crisis leader, not hereditary king. Candidate selection should consider popularity, military competence, local legitimacy and support; exact character scopes await audit. A judge can lose support, resign, die or seek permanent rule. No fixed theological preferences by faction.

## Prototype balance (not historical measurements)
Eligibility for voluntary cooperation: identity >= 40, trust >= 50, external threat >= 30. These are provisional tuning values. Each invitation is accepted separately; refusal does not automatically start war. Cooperation increases trust by 5; broken commitments decrease trust by 10. Clamp all indices to 0–100. Threat increases urgency but does not itself increase identity. Autonomy is preserved unless explicitly negotiated. No compulsory annual convergence.

## Crisis loop
Threat -> council deliberation -> optional judge appointment -> invitations -> military response -> peace settlement -> demobilization -> office review. Use actual wars and levies only after validating engine support; no fabricated troops or automatic war declarations in first prototype. If native coalition cannot support offensive participation, use explicit diplomatic events and validated war effects or retain defensive-only prototype.

## Progression
Local chiefdom -> voluntary confederation -> optional permanent institutions -> optional monarchy. Native tribal category is preferred if custom subtype is supported; otherwise use existing tribal government plus scripted state. Do not change global government definitions before audit. Monarchy requires separate consent and legitimacy tests; no mandatory historical outcome.

## Implementation gates
P1: isolated MAM test of trust, threat and bounded cooperation, using confirmed variable syntax. No automatic hooks.
P2: test two independent tags, invitation, acceptance/refusal and persistence; validate country scope and membership representation.
P3: temporary judge office, character death and succession; validate character scopes.
P4: actual defensive/offensive mobilization and AI; validate diplomacy effects.
P5: government subtype and GUI; audit before integration.
P6: long-run balance, map and chronology integration.

## Acceptance tests
Fresh initialization; repeat initialization preserves state; threshold boundaries; acceptance/refusal; no membership duplication; no annexation; judge death cleanup; save/reload; AI participation; compare error logs against base mod. Test MAM first at existing start date; it is a technical fixture, not a historical Judges-era setup.
