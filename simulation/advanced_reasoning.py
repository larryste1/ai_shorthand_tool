"""
Advanced Reasoning Framework - Tree of Thoughts & Swarm Analysis

This module extends the simulation framework to support:
1. Tree of Thoughts (ToT) reasoning modes
2. Swarm/Multi-persona evaluation
3. Comparative analysis between reasoning modes

Usage:
    python run_simulation.py --reasoning-mode tot_depth3 --evaluation-mode swarm
"""

from typing import Dict, List, Optional, Tuple, Literal
from dataclasses import dataclass, field
from enum import Enum
import sqlite3
import json
from pathlib import Path


class ReasoningMode(Enum):
    """Reasoning mode for AI assistance."""
    BASELINE = "baseline"  # Standard AI, no special reasoning
    TOT_DEPTH2 = "tot_depth2"  # Tree of Thoughts, 2 levels
    TOT_DEPTH3 = "tot_depth3"  # Tree of Thoughts, 3 levels
    AI_PLUS = "ai_plus"  # AI with enhanced reasoning


class EvaluationMode(Enum):
    """Evaluation mode for code review."""
    SINGLE_REVIEWER = "single_reviewer"  # One reviewer
    SWARM_REVIEW = "swarm_review"  # Multi-persona review


class PersonaType(Enum):
    """Persona types for swarm evaluation."""
    SKEPTIC = "skeptic"  # Critical, finds flaws
    PRAGMATIC = "pragmatic"  # ROI-focused
    ARCHITECT = "architect"  # System health
    QA_LEAD = "qa_lead"  # Quality assurance
    NEW_HIRE = "new_hire"  # Onboarding perspective


@dataclass
class PersonaAssessment:
    """Assessment from a specific persona."""
    assessment_id: str
    year: int
    persona_id: str
    persona_type: str
    rating: int  # 1-10
    trust_in_ai: float  # 0.0-1.0
    key_concerns: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    diverges_from_consensus: bool = False
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            'assessment_id': self.assessment_id,
            'year': self.year,
            'persona_id': self.persona_id,
            'persona_type': self.persona_type,
            'rating': self.rating,
            'trust_in_ai': self.trust_in_ai,
            'key_concerns': self.key_concerns,
            'recommendations': self.recommendations,
            'diverges_from_consensus': self.diverges_from_consensus,
            'notes': self.notes
        }


@dataclass
class ToTBranch:
    """A branch in Tree of Thoughts reasoning."""
    branch_id: str
    branch_description: str
    branch_score: float  # 0-10
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    selected: bool = False
    rationale: str = ""


@dataclass
class ToTAssessment:
    """Tree of Thoughts reasoning assessment."""
    assessment_id: str
    feature_id: str
    year: int
    reasoning_mode: str
    total_branches: int
    max_depth: int
    selected_branch_id: str
    branches: List[ToTBranch] = field(default_factory=list)
    time_overhead_hours: float = 0.0  # Extra time for ToT reasoning
    quality_improvement: float = 0.0  # Improvement vs baseline

    def to_dict(self) -> dict:
        return {
            'assessment_id': self.assessment_id,
            'feature_id': self.feature_id,
            'year': self.year,
            'reasoning_mode': self.reasoning_mode,
            'total_branches': self.total_branches,
            'max_depth': self.max_depth,
            'selected_branch_id': self.selected_branch_id,
            'time_overhead_hours': self.time_overhead_hours,
            'quality_improvement': self.quality_improvement
        }


# Extend existing dataclasses with new fields
@dataclass
class FeatureMetricExtended:
    """Extended feature metric with ToT/swarm fields."""
    feature_id: str
    feature_name: str
    year: int
    started_at: str
    completed_at: str
    duration_hours: float
    loc_added: int
    loc_removed: int
    ai_assisted: bool
    bugs_introduced: int
    bugs_critical: int
    code_quality_score: float
    developer_satisfaction: int
    reasoning_mode: str = "baseline"  # NEW
    evaluation_mode: str = "single_reviewer"  # NEW
    tot_branches_explored: int = 0  # NEW
    swarm_personas_involved: int = 0  # NEW
    notes: str = ""


@dataclass
class BugMetricExtended:
    """Extended bug metric with ToT/swarm fields."""
    bug_id: str
    severity: str
    category: str
    introduced_year: int
    detected_year: int
    detection_method: str
    time_to_detect_hours: float
    time_to_fix_hours: float
    ai_assisted_fix: bool
    regression_count: int
    reasoning_mode: str = "baseline"  # NEW
    tot_used: bool = False  # NEW
    tot_branch_count: int = 0  # NEW
    tot_depth: int = 0  # NEW
    swarm_review: bool = False  # NEW


@dataclass
class DeveloperExperienceExtended:
    """Extended developer experience with reasoning mode."""
    year: int
    developer_id: str
    ai_assisted: bool
    task_type: str
    satisfaction_score: int
    cognitive_load: int
    confidence_level: int
    would_use_again: bool
    reasoning_mode: str = "baseline"  # NEW
    evaluation_mode: str = "single_reviewer"  # NEW
    tot_helpful: bool = False  # NEW
    swarm_helpful: bool = False  # NEW
    feedback: str = ""


class AdvancedReasoningMetrics:
    """Extended metrics collection for ToT and swarm analysis."""

    def __init__(self, db_path: str = "simulation_metrics.db"):
        self.db_path = db_path
        self._init_advanced_tables()

    def _init_advanced_tables(self):
        """Initialize tables for advanced reasoning modes."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Persona assessments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS persona_assessments (
                assessment_id TEXT PRIMARY KEY,
                year INTEGER,
                persona_id TEXT,
                persona_type TEXT,
                rating INTEGER,
                trust_in_ai REAL,
                key_concerns TEXT,
                recommendations TEXT,
                diverges_from_consensus INTEGER,
                notes TEXT
            )
        ''')

        # ToT assessments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tot_assessments (
                assessment_id TEXT PRIMARY KEY,
                feature_id TEXT,
                year INTEGER,
                reasoning_mode TEXT,
                total_branches INTEGER,
                max_depth INTEGER,
                selected_branch_id TEXT,
                time_overhead_hours REAL,
                quality_improvement REAL,
                branches_json TEXT
            )
        ''')

        # Extend features table with new columns
        cursor.execute('''
            ALTER TABLE features ADD COLUMN reasoning_mode TEXT DEFAULT 'baseline'
        ''')
        cursor.execute('''
            ALTER TABLE features ADD COLUMN evaluation_mode TEXT DEFAULT 'single_reviewer'
        ''')
        cursor.execute('''
            ALTER TABLE features ADD COLUMN tot_branches_explored INTEGER DEFAULT 0
        ''')
        cursor.execute('''
            ALTER TABLE features ADD COLUMN swarm_personas_involved INTEGER DEFAULT 0
        ''')

        # Extend bugs table with new columns
        cursor.execute('''
            ALTER TABLE bugs ADD COLUMN reasoning_mode TEXT DEFAULT 'baseline'
        ''')
        cursor.execute('''
            ALTER TABLE bugs ADD COLUMN tot_used INTEGER DEFAULT 0
        ''')
        cursor.execute('''
            ALTER TABLE bugs ADD COLUMN tot_branch_count INTEGER DEFAULT 0
        ''')
        cursor.execute('''
            ALTER TABLE bugs ADD COLUMN tot_depth INTEGER DEFAULT 0
        ''')
        cursor.execute('''
            ALTER TABLE bugs ADD COLUMN swarm_review INTEGER DEFAULT 0
        ''')

        # Extend developer_experience table
        cursor.execute('''
            ALTER TABLE developer_experience ADD COLUMN reasoning_mode TEXT DEFAULT 'baseline'
        ''')
        cursor.execute('''
            ALTER TABLE developer_experience ADD COLUMN evaluation_mode TEXT DEFAULT 'single_reviewer'
        ''')
        cursor.execute('''
            ALTER TABLE developer_experience ADD COLUMN tot_helpful INTEGER DEFAULT 0
        ''')
        cursor.execute('''
            ALTER TABLE developer_experience ADD COLUMN swarm_helpful INTEGER DEFAULT 0
        ''')

        conn.commit()
        conn.close()

    def log_persona_assessment(self, assessment: PersonaAssessment):
        """Log persona assessment."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO persona_assessments VALUES 
            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            assessment.assessment_id,
            assessment.year,
            assessment.persona_id,
            assessment.persona_type,
            assessment.rating,
            assessment.trust_in_ai,
            json.dumps(assessment.key_concerns),
            json.dumps(assessment.recommendations),
            1 if assessment.diverges_from_consensus else 0,
            assessment.notes
        ))
        conn.commit()
        conn.close()

    def log_tot_assessment(self, assessment: ToTAssessment):
        """Log Tree of Thoughts assessment."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        branches_json = json.dumps([b.__dict__ for b in assessment.branches])
        cursor.execute('''
            INSERT OR REPLACE INTO tot_assessments VALUES 
            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            assessment.assessment_id,
            assessment.feature_id,
            assessment.year,
            assessment.reasoning_mode,
            assessment.total_branches,
            assessment.max_depth,
            assessment.selected_branch_id,
            assessment.time_overhead_hours,
            assessment.quality_improvement,
            branches_json
        ))
        conn.commit()
        conn.close()

    def get_swarm_consensus(self, year: int) -> Dict:
        """Calculate swarm consensus for a year."""
        conn = sqlite3.connect(self.db_path)

        # Get all persona assessments for year
        query = '''
            SELECT persona_type, rating, trust_in_ai, diverges_from_consensus
            FROM persona_assessments
            WHERE year = ?
        '''
        rows = list(conn.execute(query, (year,)))

        if not rows:
            conn.close()
            return {'consensus_rating': 0, 'variance': 0, 'disagreement': []}

        # Calculate consensus
        ratings = [row[1] for row in rows]
        avg_rating = sum(ratings) / len(ratings)
        variance = sum((r - avg_rating) ** 2 for r in ratings) / len(ratings)

        # Find divergent personas
        divergent = [
            {'persona': row[0], 'rating': row[1]}
            for row in rows if row[3] == 1
        ]

        conn.close()

        return {
            'consensus_rating': round(avg_rating, 2),
            'variance': round(variance, 2),
            'total_personas': len(rows),
            'divergent_personas': divergent,
            'trust_in_ai': sum(row[2] for row in rows) / len(rows)
        }

    def get_reasoning_mode_comparison(self) -> Dict:
        """Compare different reasoning modes."""
        conn = sqlite3.connect(self.db_path)

        # Features by reasoning mode
        feature_query = '''
            SELECT reasoning_mode, evaluation_mode,
                   COUNT(*) as count,
                   AVG(duration_hours) as avg_duration,
                   AVG(bugs_introduced) as avg_bugs,
                   AVG(code_quality_score) as avg_quality
            FROM features
            GROUP BY reasoning_mode, evaluation_mode
        '''
        feature_data = {}
        for row in conn.execute(feature_query):
            key = f"{row[0]}_{row[1]}"
            feature_data[key] = {
                'count': row[2],
                'avg_duration': row[3],
                'avg_bugs': row[4],
                'avg_quality': row[5]
            }

        # Bugs by reasoning mode
        bug_query = '''
            SELECT reasoning_mode, swarm_review,
                   COUNT(*) as count,
                   AVG(time_to_detect_hours) as avg_detection_time
            FROM bugs
            GROUP BY reasoning_mode, swarm_review
        '''
        bug_data = {}
        for row in conn.execute(bug_query):
            key = f"{row[0]}_{'swarm' if row[1] else 'single'}"
            bug_data[key] = {
                'count': row[2],
                'avg_detection_time': row[3]
            }

        # ToT effectiveness
        tot_query = '''
            SELECT AVG(time_overhead_hours) as avg_overhead,
                   AVG(quality_improvement) as avg_improvement,
                   AVG(total_branches) as avg_branches
            FROM tot_assessments
        '''
        tot_row = list(conn.execute(tot_query))[0]
        tot_stats = {
            'avg_time_overhead': tot_row[0],
            'avg_quality_improvement': tot_row[1],
            'avg_branches_explored': tot_row[2]
        }

        conn.close()

        return {
            'feature_comparison': feature_data,
            'bug_detection': bug_data,
            'tot_effectiveness': tot_stats
        }

    def generate_advanced_reasoning_report(self) -> str:
        """Generate report on ToT and swarm effectiveness."""
        comparison = self.get_reasoning_mode_comparison()

        lines = [
            "# Advanced Reasoning Modes Analysis",
            "",
            "## Tree of Thoughts Effectiveness",
            "",
        ]

        tot = comparison['tot_effectiveness']
        lines.append(f"- **Average Time Overhead:** {tot['avg_time_overhead']:.2f} hours")
        lines.append(f"- **Average Quality Improvement:** {tot['avg_quality_improvement']:.1f}%")
        lines.append(f"- **Average Branches Explored:** {tot['avg_branches_explored']:.1f}")
        lines.append("")

        # ROI calculation for ToT
        if tot['avg_time_overhead'] > 0 and tot['avg_quality_improvement'] > 0:
            roi = (tot['avg_quality_improvement'] / tot['avg_time_overhead']) * 100
            lines.append(f"- **ROI:** {roi:.1f}% quality gain per hour invested")
        lines.append("")

        lines.append("## Reasoning Mode Comparison")
        lines.append("")
        lines.append("| Mode | Features | Avg Duration (hrs) | Avg Bugs | Avg Quality |")
        lines.append("|------|----------|-------------------|----------|-------------|")

        for mode, data in sorted(comparison['feature_comparison'].items()):
            lines.append(
                f"| {mode} | {data['count']} | {data['avg_duration']:.1f} | "
                f"{data['avg_bugs']:.2f} | {data['avg_quality']:.1f}/10 |"
            )
        lines.append("")

        lines.append("## Swarm vs Single Reviewer")
        lines.append("")

        for mode, data in comparison['bug_detection'].items():
            lines.append(f"- **{mode}**: {data['count']} bugs, {data['avg_detection_time']:.1f}h avg detection")
        lines.append("")

        return '\n'.join(lines)


class ToTSimulator:
    """Simulate Tree of Thoughts reasoning effects."""

    def __init__(self, depth: int = 2):
        self.depth = depth
        self.branching_factor = 3  # Average branches per node

    def simulate_feature_development(
        self,
        base_duration: float,
        base_bugs: float,
        base_quality: float
    ) -> Tuple[float, float, float]:
        """
        Simulate ToT effect on feature development.

        Returns: (new_duration, new_bugs, new_quality)
        """
        # ToT takes more time but reduces bugs and improves quality
        time_multiplier = 1.0 + (0.15 * self.depth)  # +15% per depth level
        bug_reduction = 0.80 ** self.depth  # -20% per depth level
        quality_improvement = 1.0 + (0.08 * self.depth)  # +8% per depth level

        new_duration = base_duration * time_multiplier
        new_bugs = base_bugs * bug_reduction
        new_quality = min(10.0, base_quality * quality_improvement)

        return (new_duration, new_bugs, new_quality)

    def simulate_bug_detection(
        self,
        base_detection_time: float,
        base_detection_rate: float
    ) -> Tuple[float, float]:
        """
        Simulate ToT effect on bug detection.

        Returns: (new_detection_time, new_detection_rate)
        """
        # ToT finds bugs faster and more accurately
        time_reduction = 0.85 ** self.depth
        rate_improvement = 1.0 + (0.05 * self.depth)

        new_time = base_detection_time * time_reduction
        new_rate = min(1.0, base_detection_rate * rate_improvement)

        return (new_time, new_rate)

    def generate_tot_artifacts(
        self,
        feature_name: str,
        num_branches: int = None
    ) -> Dict[str, str]:
        """Generate ToT artifact templates."""
        if num_branches is None:
            num_branches = self.branching_factor ** self.depth

        branches = []
        for i in range(num_branches):
            branches.append(f"""
## Branch {i + 1}: Approach {chr(65 + i)}

**Description:** Alternative implementation strategy {i + 1}

**Pros:**
- Pro 1 for this approach
- Pro 2 for this approach

**Cons:**
- Con 1 for this approach
- Con 2 for this approach

**Score:** {7.0 + (i % 3) * 0.5}/10

**Rationale:** [Why this branch was/wasn't selected]
""")

        steps_content = f"""# Tree of Thoughts: {feature_name}

## Reasoning Depth: {self.depth}
## Total Branches Explored: {num_branches}

{''.join(branches)}

## Selected Branch

**Branch:** [X/1-{num_branches}]

**Rationale:**
This branch was selected because it offers the best balance of:
1. Implementation complexity
2. Long-term maintainability
3. Performance characteristics
4. Alignment with existing architecture

## Next Steps

1. Implement selected approach
2. Document decision rationale
3. Update architecture documentation
"""

        final_content = f"""# Final Decision: {feature_name}

## Selected Approach

After exploring {num_branches} alternative branches across {self.depth} levels of reasoning,
the selected approach is **Branch X**.

## Why This Approach

The selected branch scored highest on:
- Code quality metrics
- Maintainability
- Performance
- Team familiarity

## Trade-offs Accepted

- Trade-off 1
- Trade-off 2

## Implementation Plan

1. Step 1
2. Step 2
3. Step 3
"""

        return {
            'steps.md': steps_content,
            'final.md': final_content
        }


class SwarmSimulator:
    """Simulate multi-persona swarm evaluation."""

    PERSONAS = {
        'skeptic': {
            'focus': 'Find flaws and weaknesses',
            'bias': -0.5,  # Tends to rate lower
            'weight': 1.2  # Critical feedback weighted higher
        },
        'pragmatic': {
            'focus': 'ROI and practical utility',
            'bias': 0.0,  # Neutral
            'weight': 1.0
        },
        'architect': {
            'focus': 'System health and patterns',
            'bias': 0.3,  # Tends to rate higher if architecture is good
            'weight': 1.1
        },
        'qa_lead': {
            'focus': 'Quality and testing',
            'bias': -0.2,  # Slightly critical
            'weight': 1.3
        },
        'new_hire': {
            'focus': 'Onboarding and learning',
            'bias': 0.5,  # Tends to rate higher if onboarding is good
            'weight': 0.9
        }
    }

    def simulate_swarm_review(
        self,
        base_quality: float,
        base_bugs_found: int,
        year: int
    ) -> Tuple[List[PersonaAssessment], int, float]:
        """
        Simulate swarm review of code.

        Returns: (assessments, total_bugs_found, consensus_rating)
        """
        assessments = []
        total_bugs = 0
        ratings = []

        for persona_id, config in self.PERSONAS.items():
            # Calculate persona-specific rating
            rating = base_quality + config['bias']
            rating = max(1, min(10, rating + (year * 0.3)))  # Improves over years

            # Calculate bugs found by this persona
            persona_bugs = int(base_bugs_found * (1.0 + config['weight'] * 0.2))
            total_bugs += persona_bugs

            # Calculate trust in AI
            trust = 0.6 + (year * 0.08)  # Increases over time
            if config['bias'] > 0:
                trust += 0.1  # Positive personas trust AI more

            assessment = PersonaAssessment(
                assessment_id=f"year{year}_{persona_id}",
                year=year,
                persona_id=persona_id,
                persona_type=config['focus'],
                rating=int(rating),
                trust_in_ai=min(1.0, trust),
                key_concerns=self._generate_concerns(persona_id, year),
                recommendations=self._generate_recommendations(persona_id, year),
                diverges_from_consensus=False  # Will be set later
            )
            assessments.append(assessment)
            ratings.append(rating)

        # Calculate consensus and mark divergent
        avg_rating = sum(ratings) / len(ratings)
        for assessment in assessments:
            if abs(assessment.rating - avg_rating) > 2.0:
                assessment.diverges_from_consensus = True

        return (assessments, total_bugs, avg_rating)

    def _generate_concerns(self, persona_id: str, year: int) -> List[str]:
        """Generate persona-specific concerns."""
        concerns = {
            'skeptic': [
                'AI may introduce subtle bugs',
                'Over-reliance on AI suggestions',
                'Need more validation'
            ],
            'pragmatic': [
                'ROI must be positive',
                'Team adoption is critical',
                'Training time investment'
            ],
            'architect': [
                'AI may not understand system constraints',
                'Pattern consistency concerns',
                'Technical debt accumulation'
            ],
            'qa_lead': [
                'Test coverage must improve',
                'Edge cases may be missed',
                'Regression risk'
            ],
            'new_hire': [
                'Learning curve with AI tools',
                'Documentation quality',
                'Mentor availability'
            ]
        }
        return concerns.get(persona_id, ['General concern'])[:year + 2]

    def _generate_recommendations(self, persona_id: str, year: int) -> List[str]:
        """Generate persona-specific recommendations."""
        recommendations = {
            'skeptic': [
                'Implement mandatory human review',
                'Add AI output validation tests',
                'Track AI error rates'
            ],
            'pragmatic': [
                'Start with pilot program',
                'Measure ROI from day 1',
                'Scale based on results'
            ],
            'architect': [
                'Document AI-assisted decisions',
                'Maintain architecture review board',
                'Track technical debt metrics'
            ],
            'qa_lead': [
                'Increase test coverage targets',
                'Add AI-specific test cases',
                'Implement automated regression testing'
            ],
            'new_hire': [
                'Create AI tool onboarding guide',
                'Pair programming with AI experts',
                'Regular feedback sessions'
            ]
        }
        return recommendations.get(persona_id, ['General recommendation'])[:year + 1]


if __name__ == "__main__":
    # Test advanced reasoning framework
    metrics = AdvancedReasoningMetrics("test_advanced.db")

    # Test ToT simulation
    tot_sim = ToTSimulator(depth=2)
    new_duration, new_bugs, new_quality = tot_sim.simulate_feature_development(
        base_duration=40.0,
        base_bugs=3.0,
        base_quality=7.0
    )
    print(f"ToT Simulation: {new_duration:.1f}h, {new_bugs:.2f} bugs, {new_quality:.1f}/10")

    # Test swarm simulation
    swarm_sim = SwarmSimulator()
    assessments, bugs_found, consensus = swarm_sim.simulate_swarm_review(
        base_quality=7.5,
        base_bugs_found=10,
        year=3
    )
    print(f"Swarm Review: {len(assessments)} personas, {bugs_found} bugs, {consensus:.1f}/10 consensus")

    print("\n✅ Advanced reasoning framework initialized")
