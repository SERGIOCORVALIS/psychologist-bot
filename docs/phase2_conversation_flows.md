## Phase 2 — Conversation Flows & Onboarding UX

### Objectives
- Deliver structured, empathetic conversation flows that guide users through onboarding, topic selection, and self-help exercises.
- Ensure bilingual experience parity with adaptive tone, culturally aware examples, and clear navigation.
- Provide deterministic checkpoints for safety escalation and data consent.

### User Journeys
1. **First-Time User Onboarding**
   - Entry via `/start` command → welcome message with tone aligned to "Male Club" branding.
   - Language detection prompts (auto-detect from user input, confirm with quick reply buttons).
   - Consent and disclaimer cards (summaries in chosen language, link to full policy on web landing page).
   - Quick assessment: 3-4 multiple-choice questions on mood, stressors, and desired support type.
   - Personalization summary (acknowledgment + next steps) stored in user profile.

2. **Returning User Check-in**
   - Greeting referencing previous interaction summary.
   - Option list: continue last topic, start new topic, access exercises, speak with specialist, settings.
   - Short wellbeing pulse (Likert scale) captured for analytics.

3. **Topic Exploration Flow**
   - Display carousel of topics (stress, relationships, work pressure, self-esteem, etc.) with bilingual descriptions.
   - Upon selection, orchestrate dialogue sequence: psychoeducation snippet → reflective question → recommended exercise → follow-up reflection.
   - Inject RAG-based insights when user provides open-ended input.

4. **Exercise Delivery**
   - Support step-by-step instructions with inline buttons (Next, Repeat, Save Progress).
   - Offer optional journaling prompts recorded in user history.
   - Provide completion summary, encouragement, and suggestions for future sessions.

5. **Settings & Preferences**
   - Toggle language, notification preferences, data retention choices.
   - Provide option to request data export or deletion (link to web form or in-chat guided flow).

### Flow Assets
- **Flowcharts**: Mermaid diagrams stored under `docs/diagrams/` describing onboarding, topic exploration, crisis detection path.
- **Copy Deck**: Centralized bilingual copy in localization files (`locales/en.yaml`, `locales/ru.yaml`) with placeholders for dynamic data.
- **Quick Reply Templates**: JSON definitions for Telegram inline keyboards mapped to flow states.
- **Exercise Scripts**: Structured markdown in `content/exercises/` with metadata (language, theme, duration, difficulty).

### State Management Strategy
- Use Redis-backed session store keyed by user ID to track:
  - Current flow node and stack for nested dialogs.
  - Language preference and consent flags.
  - Latest wellbeing pulse and exercise progress.
- Persist completed interactions and journal entries in PostgreSQL for long-term analytics (with user consent).
- Generate conversation summaries after each session for compact context passed to the LLM.

### Safety Checkpoints
- Consent gate must be accepted before any personalized advice is delivered.
- Crisis trigger phrases (suicidal ideation, immediate danger) reroute to crisis flow regardless of current state.
- Provide clear option to connect with human professional or hotline when risk is detected.
- Respect user request to stop/cancel at any moment and provide resources.

### UX Principles
- **Empathy**: Affirmations, non-judgmental language, validation of emotions.
- **Clarity**: Short messages, optional detailed expansions, avoid jargon.
- **Control**: Users can navigate backward, save progress, and opt out of data retention.
- **Inclusivity**: Address diverse male experiences, respect cultural nuances, avoid stereotypes.
- **Accessibility**: Use simple formatting, optional audio summaries (future phase), ensure compatibility with Telegram accessibility settings.

### Metrics & Instrumentation
- Track onboarding completion rate, language distribution, drop-off points, exercise completion.
- Log consent status changes, crisis flow activations, and manual escalations.
- Collect qualitative feedback via periodic in-chat surveys.

### Exit Criteria
- Flow diagrams and copy deck reviewed by Psychology Lead and Product Lead.
- Localization assets validated by native speakers for tone and clarity.
- Session state transitions covered by integration tests in bot orchestration layer.
- Crisis flow tested with scripted scenarios ensuring immediate escalation.

### Post-Phase Recommendations
- Gather conversational analytics weekly to refine drop-off points and update copy.
- Conduct moderated usability sessions in both languages to validate flow comprehension.
- Expand exercise library with monthly content sprints informed by user feedback.

