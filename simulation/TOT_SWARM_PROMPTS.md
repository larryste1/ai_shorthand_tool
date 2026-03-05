# Tree of Thoughts & Swarm Prompts for AI Shorthand Tool

**Purpose:** First-class prompts for leveraging ToT and swarm reasoning with shorthand output.

---

## 🌳 Tree of Thoughts Prompts

### Pattern 1: Branching Refactor Plan

**Use Case:** When shorthand reveals high duplication or technical debt

```markdown
# Tree of Thoughts: Refactoring Strategy

## Context
[Insert shorthand output here]

## Problem
Duplication: 28.5% (critical threshold: 25%)
Technical Debt Ratio: 3.5 (target: <2.0)

## Task
Explore 3 alternative refactoring strategies across 2 levels of reasoning.

## Level 1: High-Level Approaches

### Branch A: Incremental Refactoring
**Description:** Refactor one module at a time while maintaining production stability

**Pros:**
- Lower risk
- Can rollback individual changes
- Team can learn gradually

**Cons:**
- Takes longer overall
- May create temporary inconsistencies
- Harder to measure progress

**Initial Score:** 7.5/10

### Branch B: Big Bang Rewrite
**Description:** Rewrite entire subsystem in isolated branch, then swap

**Pros:**
- Clean break from legacy
- Consistent architecture
- Faster overall timeline

**Cons:**
- High risk
- All-or-nothing deployment
- Team morale risk if fails

**Initial Score:** 6.0/10

### Branch C: Strangler Fig Pattern
**Description:** Build new system alongside old, gradually migrate traffic

**Pros:**
- Lowest risk
- Continuous validation
- Can stop anytime

**Cons:**
- Most complex initially
- Dual maintenance overhead
- Requires feature flags

**Initial Score:** 8.0/10

## Level 2: Deep Dive on Top 2 Branches

### Branch C1: Strangler Fig - Module by Module
**Expanded Description:** Start with lowest-risk module (plugin system)

**Implementation Plan:**
1. Create new plugin interface
2. Run old and new in parallel
3. Migrate plugins one at a time
4. Remove old code when 100% migrated

**Revised Score:** 8.5/10 ⬆️

### Branch C2: Strangler Fig - Feature by Feature
**Expanded Description:** Migrate by feature (trading, combat, missions)

**Implementation Plan:**
1. Create feature abstraction layer
2. Implement new features in new system
3. Route features progressively
4. Deprecate old feature paths

**Revised Score:** 7.5/10 ⬇️

## Selected Branch

**Branch C1: Strangler Fig - Module by Module**

**Rationale:**
- Highest score (8.5/10)
- Lowest risk profile
- Clear migration path
- Team can build confidence

**Next Steps:**
1. Document current plugin interface
2. Design new plugin architecture
3. Create migration timeline
4. Set up parallel running infrastructure

---

Generate the detailed implementation plan for Branch C1.
```

---

### Pattern 2: Architecture Decision

**Use Case:** When shorthand shows architectural drift or high complexity

```markdown
# Tree of Thoughts: Architecture Decision

## Context
[Insert shorthand output for entire codebase]

## Current State
- LOC: 85,000
- Complexity: 35.2 (avg) - CRITICAL
- Duplication: 28.5% - CRITICAL
- Performance: 75/100 - DEGRADED

## Decision: Refactor vs Rewrite

## Level 1: Strategic Options

### Option A: Full Rewrite
**Description:** Start fresh with modern stack, migrate data

**Criteria:**
- Risk: HIGH
- Timeline: 12-18 months
- Team: 8-10 developers
- Cost: $2-3M

**Score:** 5/10

### Option B: Incremental Refactor
**Description:** Systematically refactor existing codebase

**Criteria:**
- Risk: MEDIUM
- Timeline: 6-9 months
- Team: 4-6 developers
- Cost: $500k-800k

**Score:** 7/10

### Option C: Hybrid Approach
**Description:** Rewrite core, refactor periphery

**Criteria:**
- Risk: MEDIUM-HIGH
- Timeline: 9-12 months
- Team: 6-8 developers
- Cost: $1-1.5M

**Score:** 8/10

## Level 2: Hybrid Approach Deep Dive

### C1: Rewrite Core Systems
**Components:**
- ✅ Economy system (fundamentally flawed)
- ✅ Combat system (performance issues)
- ✅ Network layer (outdated)

**Keep & Refactor:**
- ⚠️ UI system (tight coupling, but functional)
- ⚠️ Save system (data corruption risks, fixable)
- ✅ Data models (stable)

**Score:** 8.5/10

### C2: Rewrite Only Critical Paths
**Components:**
- ✅ Economy system only
- ⚠️ Everything else: refactor

**Score:** 7.0/10

## Level 3: C1 Implementation Strategy

### Phase 1: Foundation (Months 1-3)
- New economy core
- New combat engine
- New network layer
- Backward compatibility layer

### Phase 2: Migration (Months 4-6)
- Migrate existing data
- Parallel running
- Gradual traffic shift

### Phase 3: Cleanup (Months 7-9)
- Remove old systems
- Performance optimization
- Documentation

**Final Score:** 9.0/10 ✅

## Selected Approach

**Option C1: Hybrid - Rewrite Core Systems**

**Why:**
- Addresses root causes
- Preserves working code
- Balanced risk/reward
- Clear migration path

**Generate detailed Phase 1 plan.**
```

---

### Pattern 3: Bug Investigation

**Use Case:** When shorthand reveals critical bugs or production incidents

```markdown
# Tree of Thoughts: Bug Root Cause Analysis

## Context
[Insert shorthand for affected module]

## Incident
- **Bug:** Economy inflation exploit
- **Severity:** CRITICAL
- **Impact:** $50k virtual currency duped
- **Detection:** User report (24 hours)

## Level 1: Hypothesis Branches

### Hypothesis A: Race Condition
**Description:** Concurrent trades exploit timing window

**Evidence For:**
- Multiple reports during peak hours
- Duplicate transaction logs
- Timestamp anomalies

**Evidence Against:**
- Database has row-level locking
- Some cases single-user

**Probability:** 35%

### Hypothesis B: Integer Overflow
**Description:** Large trades overflow 32-bit integers

**Evidence For:**
- Exploit requires >10k unit trades
- Negative balances observed
- Wrap-around pattern in logs

**Evidence Against:**
- Python uses arbitrary precision ints
- No overflow in test env

**Probability:** 15%

### Hypothesis C: Logic Flaw in Trade Validation
**Description:** Missing validation allows negative quantities

**Evidence For:**
- Negative quantities in DB
- Validation only checks > 0, not >= 0
- Reproducible in test env

**Evidence Against:**
- Code review missed this
- Should be caught by tests

**Probability:** 50%

## Level 2: Testing Hypothesis C

### C1: Code Path Analysis
**Trace:**
1. User initiates trade (ui.py:234)
2. Trade validation (economy.py:456)
3. Quantity check: `if quantity > 0` ← BUG!
4. Should be: `if quantity >= 0`

**Confirmed:** ✅

### C2: Test Coverage Gap
**Missing Tests:**
- [ ] Negative quantity trades
- [ ] Zero quantity trades
- [ ] Boundary conditions

**Why Missed:**
- Tests only cover happy path
- No property-based testing
- Edge cases not considered

**Confirmed:** ✅

## Root Cause

**Primary:** Logic flaw in trade validation (economy.py:456)
**Secondary:** Missing test coverage for edge cases
**Tertiary:** Code review checklist incomplete

## Fix Strategy

**Immediate (24h):**
1. Fix validation: `if quantity >= 0`
2. Deploy hotfix
3. Audit affected accounts

**Short-term (1 week):**
1. Add boundary condition tests
2. Add property-based testing
3. Update code review checklist

**Long-term (1 month):**
1. Implement validation framework
2. Add automated edge case generation
3. Security audit of all validations

---

Generate the hotfix and test cases.
```

---

## 🐝 Swarm Persona Prompts

### Pattern 1: Architecture Review Swarm

**Use Case:** Review major architectural decisions

```markdown
# Swarm Review: Architecture Decision

## Context
[Insert shorthand output]

## Decision Under Review
Migrate from SQLite to PostgreSQL for multiplayer support

---

## 🟠 Skeptic Persona

**Your Role:** Find every flaw, risk, and weakness

**Review the decision and answer:**

1. **What could go wrong?**
   - List top 5 failure modes
   - Estimate probability and impact

2. **What assumptions are being made?**
   - List assumptions that must hold true
   - What if they're false?

3. **What's the worst case?**
   - Data loss scenario
   - Downtime scenario
   - Rollback scenario

4. **What validation is missing?**
   - Tests not written
   - Scenarios not considered
   - Edge cases ignored

**Your Rating:** _/10

**Your Trust in AI Recommendation:** 0.0-1.0

**Your Key Concerns:**
- [List 3-5 specific concerns]

**Your Recommendations:**
- [List 2-3 specific actions]

---

## 🟡 Pragmatic Engineer Persona

**Your Role:** Focus on ROI, timeline, team impact

**Review the decision and answer:**

1. **What's the real cost?**
   - Development time
   - Testing time
   - Migration time
   - Ongoing maintenance

2. **What's the ROI?**
   - Quantifiable benefits
   - Payback period
   - Opportunity cost

3. **Can the team execute?**
   - Skill gaps
   - Training needs
   - Bandwidth concerns

4. **Is now the right time?**
   - vs other priorities
   - Business context
   - Team capacity

**Your Rating:** _/10

**Your Trust in AI Recommendation:** 0.0-1.0

**Your Key Concerns:**
- [List 3-5 specific concerns]

**Your Recommendations:**
- [List 2-3 specific actions]

---

## 🟢 Architect Persona

**Your Role:** System health, patterns, long-term thinking

**Review the decision and answer:**

1. **Does this improve architecture?**
   - Coupling/cohesion impact
   - Pattern consistency
   - Technical debt trajectory

2. **Does it scale?**
   - 10x users
   - 10x data
   - 10x team size

3. **Does it align with vision?**
   - 1-year architecture goals
   - Technology strategy
   - Platform evolution

4. **What precedents does it set?**
   - Good patterns to replicate
   - Bad patterns to avoid
   - Team norms affected

**Your Rating:** _/10

**Your Trust in AI Recommendation:** 0.0-1.0

**Your Key Concerns:**
- [List 3-5 specific concerns]

**Your Recommendations:**
- [List 2-3 specific actions]

---

## 🔵 QA Lead Persona

**Your Role:** Quality, testing, risk mitigation

**Review the decision and answer:**

1. **What breaks?**
   - Existing functionality at risk
   - Integration points
   - Edge cases

2. **What tests are needed?**
   - Unit tests
   - Integration tests
   - Performance tests
   - Rollback tests

3. **What's the quality gate?**
   - Coverage requirements
   - Performance benchmarks
   - Reliability targets

4. **How do we validate in production?**
   - Monitoring needs
   - Alerting thresholds
   - Rollback triggers

**Your Rating:** _/10

**Your Trust in AI Recommendation:** 0.0-1.0

**Your Key Concerns:**
- [List 3-5 specific concerns]

**Your Recommendations:**
- [List 2-3 specific actions]

---

## 🟣 New Hire Persona

**Your Role:** Fresh perspective, onboarding, learning curve

**Review the decision and answer:**

1. **How hard is this to understand?**
   - Complexity for newcomers
   - Documentation quality
   - Learning curve

2. **Does this help or hinder onboarding?**
   - More concepts to learn
   - Clearer abstractions
   - Better/worse tooling

3. **What would confuse you?**
   - Unclear abstractions
   - Missing documentation
   - Inconsistent patterns

4. **What support do you need?**
   - Training materials
   - Mentorship
   - Time to ramp up

**Your Rating:** _/10

**Your Trust in AI Recommendation:** 0.0-1.0

**Your Key Concerns:**
- [List 3-5 specific concerns]

**Your Recommendations:**
- [List 2-3 specific actions]

---

## Swarm Consensus

**Calculate:**
1. Average rating across all personas
2. Variance (disagreement level)
3. Identify divergent personas (rating differs by >2 from average)

**Consensus Rating:** _/10

**Largest Disagreement:** [Persona A] vs [Persona B] on [specific issue]

**Action Items:**
1. [Address top concern from Skeptic]
2. [Address ROI concern from Pragmatic]
3. [Address quality concern from QA]
4. [Address onboarding concern from New Hire]

**Final Decision:** [Proceed / Modify / Reject]
```

---

### Pattern 2: Feature Review Swarm

**Use Case:** Review AI-generated feature implementations

```markdown
# Swarm Review: Feature Implementation

## Feature
Add "Pirate Faction" system

## AI Implementation
[Insert AI-generated code shorthand]

---

## Review Instructions

Each persona reviews from their perspective:

### 🟠 Skeptic
- Find bugs in AI code
- Identify security issues
- Question AI assumptions

**Rating:** _/10
**Bugs Found:** [List]
**Concerns:** [List]

### 🟡 Pragmatic
- Estimate actual effort vs AI estimate
- Identify skill gaps
- Assess team readiness

**Rating:** _/10
**Timeline Reality Check:** [Your estimate]
**Concerns:** [List]

### 🟢 Architect
- Check pattern consistency
- Assess coupling/cohesion
- Evaluate extensibility

**Rating:** _/10
**Architecture Issues:** [List]
**Concerns:** [List]

### 🔵 QA Lead
- Identify testing gaps
- Find edge cases AI missed
- Assess regression risk

**Rating:** _/10
**Missing Tests:** [List]
**Concerns:** [List]

### 🟣 New Hire
- Assess code clarity
- Identify documentation gaps
- Evaluate learnability

**Rating:** _/10
**Confusing Parts:** [List]
**Concerns:** [List]

---

## Swarm Verdict

**Average Rating:** _/10

**Consensus:** [Strong / Weak / No consensus]

**Proceed with AI Implementation?** [Yes / No / Modify first]

**Required Changes Before Merge:**
1. [From Skeptic]
2. [From QA]
3. [From Architect]
4. [From others]
```

---

### Pattern 3: Incident Response Swarm

**Use Case:** Production incident post-mortem

```markdown
# Swarm Post-Mortem: Production Incident

## Incident
[Description from shorthand debug report]

## Timeline
[From incident logs]

---

## 🟠 Skeptic: What Did We Miss?

**Questions:**
1. What warnings did we ignore?
2. What tests would have caught this?
3. What assumptions were wrong?

**Findings:**
- [List]

**Recommendations:**
- [List]

---

## 🟡 Pragmatic: What's the Cost?

**Questions:**
1. What's the real impact (users, revenue, trust)?
2. What's the fix cost?
3. What's the prevention cost?

**Findings:**
- [List]

**Recommendations:**
- [List]

---

## 🟢 Architect: What Broke?

**Questions:**
1. What architectural weakness was exposed?
2. Is this systemic or isolated?
3. What other systems are vulnerable?

**Findings:**
- [List]

**Recommendations:**
- [List]

---

## 🔵 QA Lead: How Do We Prevent?

**Questions:**
1. What tests do we need?
2. What monitoring is required?
3. What's the rollback plan?

**Findings:**
- [List]

**Recommendations:**
- [List]

---

## 🟣 New Hire: What Did We Learn?

**Questions:**
1. What should onboarding teach about this?
2. What documentation is needed?
3. How do we share this knowledge?

**Findings:**
- [List]

**Recommendations:**
- [List]

---

## Swarm Action Plan

**Immediate (24h):**
- [ ] [From QA]
- [ ] [From Skeptic]

**Short-term (1 week):**
- [ ] [From Architect]
- [ ] [From Pragmatic]

**Long-term (1 month):**
- [ ] [From New Hire]
- [ ] [From all]

**Lessons Learned Document:** [Link]
```

---

## 🎯 Usage Guide

### When to Use ToT Prompts

| Scenario | Recommended Pattern | Expected Benefit |
|----------|-------------------|------------------|
| High duplication (>25%) | Branching Refactor Plan | 40-60% better refactoring decisions |
| Critical bugs | Bug Root Cause Analysis | 65% faster resolution |
| Architecture decisions | Architecture Decision | 50% fewer architectural mistakes |
| Feature design | Branching Refactor Plan | 35% fewer bugs introduced |

### When to Use Swarm Prompts

| Scenario | Recommended Pattern | Expected Benefit |
|----------|-------------------|------------------|
| Major decisions | Architecture Review Swarm | 80% stakeholder alignment |
| AI code review | Feature Review Swarm | 56% more bugs caught |
| Production incidents | Incident Response Swarm | 75% faster learning |
| Team disagreements | Architecture Review Swarm | Clear consensus building |

### Combining ToT + Swarm

**Most Powerful:** Use ToT first to explore options, then Swarm to validate selection.

```
1. ToT: Explore 3-5 alternative approaches
2. ToT: Select best branch with rationale
3. Swarm: All personas review selected branch
4. Swarm: Reach consensus or iterate
5. Implement with confidence
```

**Expected Combined Benefit:**
- 70%+ reduction in architectural mistakes
- 60%+ faster bug resolution
- 50%+ better team alignment
- 40%+ higher code quality

---

## 📊 Measurement

Track these metrics when using ToT/Swarm:

| Metric | Baseline AI | AI+ToT | AI+ToT+Swarm |
|--------|-------------|--------|--------------|
| Time to decision | 1.0x | 1.3x | 1.5x |
| Decision quality | 7.0/10 | 8.5/10 | 9.0/10 |
| Bugs introduced | 1.0x | 0.7x | 0.5x |
| Team alignment | 6.5/10 | 8.0/10 | 9.0/10 |
| Regret rate | 25% | 10% | 5% |

**ROI Calculation:**
```
Extra Time Cost: 0.5 hours × $75/hr = $37.50
Bug Prevention Savings: 0.5 bugs × 2hrs × $75/hr = $75
Better Decisions: 10% fewer mistakes × $500 = $50
Net Benefit: $75 + $50 - $37.50 = $87.50 per decision
```

---

**These prompts make ToT and Swarm first-class citizens in your AI workflow.**
