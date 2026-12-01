# Competitive Teardown (Phase 1, section 10)

**Pricing Analysis:**
- What does the competitor charge? (Free, freemium, subscription, one-time purchase)
- What is the likely cost structure? (Infrastructure, third-party APIs, support staff)
- Where is there margin to undercut or offer more for less?

**Technical Debt Indicators:**
- What patterns suggest the app was built with older technology?
- What features feel bolted-on rather than native to the architecture?
- What performance or UX issues suggest architectural limitations?
- When was the app last updated? Does it feel actively maintained?

**Our Advantages:**
- What can we do better with a modern stack?
- What features can we add that the competitor cannot easily add due to their architecture?
- What can we automate that they likely do manually?
- What can we offer for free that they charge for?

**Feature Triage for Our Build:**
For each feature from the MVP Feature Breakdown (section 2), assign one of:
- **CLONE:** Replicate exactly — this is table stakes.
- **IMPROVE:** Build this but make it meaningfully better. State how.
- **CUT:** Do not build this. State why (low value, high cost, or irrelevant).
- **ADD:** New feature not in the competitor. State the competitive advantage.

This produces the master feature list that drives all subsequent phases.

If building from scratch (no competitor), skip the competitive teardown but still
produce the Feature Triage with CLONE replaced by MUST-HAVE.
