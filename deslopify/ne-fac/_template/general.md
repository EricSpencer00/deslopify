<!-- Generated from rules/*.json. Edit the rule record, then regenerate. -->

## Choose color from the brand, not a default gradient (`avoid-default-gradient-styling`)

**Taste · Don’t · All models**

**When:** Web and app interfaces. An established brand that uses these gradients keeps them.

Do not reach for gradient headline text or a purple-to-pink or indigo-to-blue wash when no brand or content reason calls for it.

**Example — follows the rule:**

A solid headline color taken from the product’s existing palette, with one accent reserved for the primary action.

**Counterexample — breaks the rule:**

A landing page with gradient-filled headline text over a purple-to-pink hero and matching gradient buttons.

**Why:** This styling is a common generated default, so it says little about the product. It is a preference, not an error.

**Evidence / source:** Illustrative example, not a recorded model output.

## State the point without announcing it (`cut-announcement-phrases`)

**Writing · Don’t · All models**

**When:** Expository prose, emails, and page copy. Keep a transition that carries real logic, such as a contrast or a cause.

Do not preface a point with phrases that only say a point is coming, such as “It’s important to note that”, “In today’s fast-paced world”, or “Let’s dive in”.

**Example — follows the rule:**

Deleting a workspace also deletes its backups.

**Counterexample — breaks the rule:**

It’s important to note that, in today’s fast-paced digital landscape, deleting a workspace also deletes its backups.

**Why:** The preamble delays the fact and adds nothing to it.

**Evidence / source:** Illustrative example, not a recorded model output.

## Do not use polish as proof of authorship (`dont-diagnose-authorship-by-polish`)

**Writing · Don’t · All models**

**When:** Any writing

Do not treat punctuation, polish, or a single word or phrase as proof that writing is AI-generated. Judge whether the wording serves the reader.

**Example — follows the rule:**

Assess what a sentence says and whether its wording fits the context.

**Counterexample — breaks the rule:**

Declare a passage AI-generated solely because it uses an em dash.

**Why:** Punctuation and polish alone do not establish authorship.

**Evidence / source:** Migrated from existing repository guidance: `deslopify/ne-fac/_template/general.md`. Examples are illustrative.

## Do not manufacture human errors (`dont-fake-human-errors`)

**Writing · Don’t · All models**

**When:** Paper writing

Do not add typos, tangents or invented details to imitate a human.

**Example — follows the rule:**

Preserve the supported result and the writer’s actual qualification.

**Counterexample — breaks the rule:**

Add a deliberate typo and an invented personal story to sound human.

**Why:** Fabricated mistakes and details damage meaning and accuracy.

**Evidence / source:** Migrated from existing repository guidance: `deslopify/ne-fac/_template/general.md`. Examples are illustrative.

## Avoid automatic aphorism endings (`dont-repeat-aphorisms`)

**Writing · Don’t · All models**

**When:** Any writing

Do not end every paragraph by restating its point as an aphorism.

**Example — follows the rule:**

End the paragraph after the result and its needed limitation.

**Counterexample — breaks the rule:**

Append “Ultimately, progress is the art of possibility” after every paragraph.

**Why:** A repeated closing flourish adds little information.

**Evidence / source:** Migrated from existing repository guidance: `deslopify/ne-fac/_template/general.md`. Examples are illustrative.

## Fill or remove template placeholders (`fill-template-placeholders`)

**Writing · Don’t · All models**

**When:** Anything about to be sent or published. Keep placeholders in a template that is meant to stay a template.

Do not send bracketed blanks such as “[Your Name]” or “[Company]”. Ask the author for the value or remove the sentence; never invent it.

**Example — follows the rule:**

Best regards, Priya

**Counterexample — breaks the rule:**

Best regards, [Your Name]

**Why:** An unfilled blank shows the reader that nobody checked the message.

**Evidence / source:** Illustrative example, not a recorded model output.

## Deliver the text without chatbot framing (`no-chatbot-framing`)

**Writing · Don’t · All models**

**When:** Any draft handed to a reader, including emails, documents, and page copy. Keep a greeting, offer, or question the author actually means to send.

Do not leave assistant preambles or sign-offs such as “Great question!”, “Certainly! Here’s a draft”, or “I hope this helps!” in the deliverable.

**Example — follows the rule:**

The invoice is attached. Payment is due on 14 March.

**Counterexample — breaks the rule:**

Certainly! Here’s a polished version of your email: The invoice is attached. I hope this helps!

**Why:** The reader is not the person who asked the assistant for a draft.

**Evidence / source:** Illustrative example, not a recorded model output.

## Remove tool and model leftovers (`no-model-artifacts`)

**Writing · Don’t · All models**

**When:** Any published or sent text. Quoting these strings to discuss them is fine; put them in code or a quotation.

Remove citation tokens, assistant self-reference, training-cutoff disclaimers, and chatbot tracking parameters in links. Check that the claim they were attached to still has a real source.

**Example — follows the rule:**

Rainfall rose 8% in 2024 ([agency report](https://example.org/report)).

**Counterexample — breaks the rule:**

As an AI language model, I cannot verify this, but rainfall rose 8% :contentReference[oaicite:0]{index=0}.

**Why:** These strings are production errors, and a missing citation can hide an unsupported claim.

**Evidence / source:** Illustrative example, not a recorded model output.

## Omit unneeded version history (`omit-unneeded-version-history`)

**Writing · Don’t · All models**

**When:** Public-facing frontend copy

Omit history about old versions, retired pages, migrations, or redesigns when users can use the current experience without it, especially in prominent notices. Prefer the current action or a transparent redirect. Keep migration notices needed for user action, data loss, compatibility, or service impact.

**Example — follows the rule:**

Current navigation works, so omit the old-pages notice. Keep “Export your data by June 30 to avoid losing access” when action is required.

**Counterexample — breaks the rule:**

The older pages of this site now live on the home page. Start there.

**Why:** Keep notices when they communicate an actual consequence or required action.

**Evidence / source:** Migrated from existing SKILL.md guidance. Examples are illustrative; see deslopify/examples/website-copy.md.

## Keep internal accounting out of storefronts (`public-copy-without-diagnostics`)

**Writing · Don’t · All models**

**When:** Public-facing frontend copy

Remove the provider/catalog count and render accounting from the storefront, or move them to internal diagnostics. If a design selector works, keep its label in ordinary language, for example `Choose a design`. Omit an unusable control; do not imply it works.

**Example — follows the rule:**

Choose a design / Mountain print

**Counterexample — breaks the rule:**

Swap design / Mountain print / Provider catalog: 120 items · 240 / 240 rendered

**Why:** A shopper needs the working choice and product information.

**Evidence / source:** Migrated from existing SKILL.md guidance. Examples are illustrative; see deslopify/examples/website-copy.md.

## Let layout and content communicate (`remove-redundant-ui-copy`)

**Design · Don’t · All models**

**When:** Public-facing frontend copy

Let photos, content, layout, and working interactions carry their meaning. Do not add titles, labels, or marketing copy merely to fill space or explain what they already communicate. Remove decorative headings and redundant UI narration.

**Example — follows the rule:**

Mountain print — 12 × 18 in matte poster. / Choose a size before adding to cart. / Add to cart

**Counterexample — breaks the rule:**

Explore Our Stunning Collection / Artwork Preview / Mountain print — 12 × 18 in matte poster. / Choose a size before adding to cart. / Add to cart

**Why:** Redundant labels compete with the useful content and controls.

**Evidence / source:** Migrated from existing SKILL.md guidance. Examples are illustrative; see deslopify/examples/website-copy.md.

## Do not ship placeholder content or dead controls (`ship-real-content`)

**Design · Don’t · All models**

**When:** Interfaces shown to users. Prototypes may use placeholders when they are labelled as prototypes.

Do not leave lorem ipsum, links that go nowhere, or invented people, quotes, and metrics in a shipped page.

**Example — follows the rule:**

A pricing link that opens the pricing page, and testimonials only when a real customer gave one.

**Counterexample — breaks the rule:**

A “Pricing” link pointing to “#” above a lorem ipsum testimonial.

**Why:** Placeholder content misleads visitors and breaks the path they tried to take.

**Evidence / source:** Illustrative example, not a recorded model output.

## State the claim instead of staging it (`state-claims-directly`)

**Writing · Don’t · All models**

**When:** Explanatory and persuasive prose. Keep a contrast when the rejected idea is one the reader actually holds.

Do not build a claim out of a denial nobody made (“It’s not just X, it’s Y”) or a self-answered teaser (“The result? Faster builds.”).

**Example — follows the rule:**

The cache cuts median build time from 90 to 40 seconds.

**Counterexample — breaks the rule:**

It’s not just a cache. It’s a whole new way to build. The result? Speed.

**Why:** The staged contrast spends words on a position the reader did not have.

**Evidence / source:** Illustrative example, not a recorded model output.

## Do not decorate headings and features with emoji (`use-meaningful-icons`)

**Design · Don’t · All models**

**When:** Product interfaces and marketing pages. Keep emoji that are user content or part of an established playful voice.

Do not prefix headings, buttons, or feature cards with emoji used as stand-in icons.

**Example — follows the rule:**

A heading that reads “Export reports”, with a consistent icon set only where it helps scanning.

**Counterexample — breaks the rule:**

Feature cards headed “🚀 Blazing Fast”, “🔒 Secure”, and “✨ Magical”.

**Why:** Emoji render differently across systems, are read aloud by screen readers, and rarely add information.

**Evidence / source:** Illustrative example, not a recorded model output.
