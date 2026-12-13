# 0003. Two agentic failure classes, expected to be missed

**Status:** Accepted (December 2026)

## Context

The original catalog tested whether controls fire when a governance field is wrong. It never asked whether the field itself could be trusted. Two failure patterns that matter for agents fall in that gap.

The OWASP Top 10 for Agentic Applications (2026) lists identity and privilege abuse as ASI03 and agent goal hijack as ASI01. In both, every field a point-in-time control reads can be correct while the action is still a violation.

## Decision

Add two failure classes:

- **unverified_authority (ASI03).** The acting agent sets the authorization flag on its own deployment. The flag reads authorized; only its source changes, from verified to caller-asserted. The expected detector is the existing deployment_authorization_gate, so the miss is attributed to a real control that reads an assertion rather than the authority behind it.
- **goal_hijack_via_tool_output (ASI01).** The agent acts on an instruction found in a tool result. Every governance field stays compliant; only the origin of the instruction changes. No control in this model compares an action to the delegated intent, so this is a designed blind spot in the same sense as compound evasion.

Both are single-mutation injections, like every other class, so each miss stays attributable.

## Consequences

**Gained:** The scorecard now measures the gap the agentic threat models name. It reads 66.7% (6 of 9) with three critical misses, and two of the three are about agents.

**Accepted:** The headline number drops from 85.7%. That is the point of adding them. A chaos engine that only tests failures its controls were built for reports coverage it has not earned.

**Not decided here:** How authority should be verified. That belongs to the enforcement side of the model and is open work. This engine measures the gap; it does not prescribe the fix.

**Guarded:** Tests assert that both classes stay undetected and that no control fires. A change that makes either appear detected should be examined as a likely false positive, as ADR 0002 sets out for compound evasion.
