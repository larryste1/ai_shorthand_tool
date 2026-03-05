# 5-Year Codebase Evolution Simulation - Measurement Framework

"""
Torture Test Measurement Infrastructure

This framework tracks:
- Feature implementation time (with/without AI)
- Bug introduction and detection rates
- Code quality metrics
- Technical debt accumulation
- Developer experience scores

All data is logged for final analysis.
"""

import json
import time
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
import sqlite3


@dataclass
class FeatureMetric:
    """Track feature implementation metrics."""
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
    code_quality_score: float  # 1-10
    developer_satisfaction: int  # 1-10
    notes: str = ""


@dataclass
class BugMetric:
    """Track bug metrics."""
    bug_id: str
    severity: str  # critical, high, medium, low
    category: str  # logic, ui, performance, security
    introduced_year: int
    detected_year: int
    detection_method: str  # manual, ai, test, user_report
    time_to_detect_hours: float
    time_to_fix_hours: float
    ai_assisted_fix: bool
    regression_count: int  # bugs introduced by fix


@dataclass
class CodebaseState:
    """Snapshot of codebase state."""
    year: int
    timestamp: str
    total_loc: int
    total_files: int
    total_functions: int
    total_classes: int
    duplication_percentage: float
    complexity_average: float
    test_coverage_percentage: float
    technical_debt_ratio: float
    build_time_seconds: float
    performance_score: float  # 1-100


@dataclass
class DeveloperExperience:
    """Developer experience survey."""
    year: int
    developer_id: str
    ai_assisted: bool
    task_type: str  # feature, bugfix, refactor, onboard
    satisfaction_score: int  # 1-10
    cognitive_load: int  # 1-10 (lower is better)
    confidence_level: int  # 1-10
    would_use_again: bool
    feedback: str = ""


class SimulationMetrics:
    """Central metrics collection and analysis."""

    def __init__(self, db_path: str = "simulation_metrics.db"):
        self.db_path = db_path
        self.start_time = datetime.now()
        self._init_database()

    def _init_database(self):
        """Initialize SQLite database for metrics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Features table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS features (
                feature_id TEXT PRIMARY KEY,
                feature_name TEXT,
                year INTEGER,
                started_at TEXT,
                completed_at TEXT,
                duration_hours REAL,
                loc_added INTEGER,
                loc_removed INTEGER,
                ai_assisted INTEGER,
                bugs_introduced INTEGER,
                bugs_critical INTEGER,
                code_quality_score REAL,
                developer_satisfaction INTEGER,
                notes TEXT
            )
        ''')

        # Bugs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bugs (
                bug_id TEXT PRIMARY KEY,
                severity TEXT,
                category TEXT,
                introduced_year INTEGER,
                detected_year INTEGER,
                detection_method TEXT,
                time_to_detect_hours REAL,
                time_to_fix_hours REAL,
                ai_assisted_fix INTEGER,
                regression_count INTEGER
            )
        ''')

        # Codebase state table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS codebase_state (
                year INTEGER PRIMARY KEY,
                timestamp TEXT,
                total_loc INTEGER,
                total_files INTEGER,
                total_functions INTEGER,
                total_classes INTEGER,
                duplication_percentage REAL,
                complexity_average REAL,
                test_coverage_percentage REAL,
                technical_debt_ratio REAL,
                build_time_seconds REAL,
                performance_score REAL
            )
        ''')

        # Developer experience table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS developer_experience (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER,
                developer_id TEXT,
                ai_assisted INTEGER,
                task_type TEXT,
                satisfaction_score INTEGER,
                cognitive_load INTEGER,
                confidence_level INTEGER,
                would_use_again INTEGER,
                feedback TEXT
            )
        ''')

        conn.commit()
        conn.close()

    def log_feature(self, metric: FeatureMetric):
        """Log feature implementation metric."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO features VALUES 
            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            metric.feature_id,
            metric.feature_name,
            metric.year,
            metric.started_at,
            metric.completed_at,
            metric.duration_hours,
            metric.loc_added,
            metric.loc_removed,
            1 if metric.ai_assisted else 0,
            metric.bugs_introduced,
            metric.bugs_critical,
            metric.code_quality_score,
            metric.developer_satisfaction,
            metric.notes
        ))
        conn.commit()
        conn.close()

    def log_bug(self, metric: BugMetric):
        """Log bug metric."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO bugs VALUES 
            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            metric.bug_id,
            metric.severity,
            metric.category,
            metric.introduced_year,
            metric.detected_year,
            metric.detection_method,
            metric.time_to_detect_hours,
            metric.time_to_fix_hours,
            1 if metric.ai_assisted_fix else 0,
            metric.regression_count
        ))
        conn.commit()
        conn.close()

    def log_codebase_state(self, state: CodebaseState):
        """Log codebase state snapshot."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO codebase_state VALUES 
            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            state.year,
            state.timestamp,
            state.total_loc,
            state.total_files,
            state.total_functions,
            state.total_classes,
            state.duplication_percentage,
            state.complexity_average,
            state.test_coverage_percentage,
            state.technical_debt_ratio,
            state.build_time_seconds,
            state.performance_score
        ))
        conn.commit()
        conn.close()

    def log_developer_experience(self, exp: DeveloperExperience):
        """Log developer experience survey."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO developer_experience VALUES 
            (NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            exp.year,
            exp.developer_id,
            1 if exp.ai_assisted else 0,
            exp.task_type,
            exp.satisfaction_score,
            exp.cognitive_load,
            exp.confidence_level,
            1 if exp.would_use_again else 0,
            exp.feedback
        ))
        conn.commit()
        conn.close()

    def get_yearly_comparison(self) -> Dict[str, Any]:
        """Get year-over-year comparison."""
        conn = sqlite3.connect(self.db_path)

        # Features by year
        features_query = '''
            SELECT year, 
                   COUNT(*) as total_features,
                   AVG(duration_hours) as avg_duration,
                   AVG(bugs_introduced) as avg_bugs,
                   AVG(code_quality_score) as avg_quality,
                   AVG(developer_satisfaction) as avg_satisfaction,
                   SUM(CASE WHEN ai_assisted = 1 THEN 1 ELSE 0 END) as ai_assisted_count
            FROM features
            GROUP BY year
        '''
        features_data = {row[0]: {
            'total_features': row[1],
            'avg_duration': row[2],
            'avg_bugs': row[3],
            'avg_quality': row[4],
            'avg_satisfaction': row[5],
            'ai_assisted_count': row[6]
        } for row in conn.execute(features_query)}

        # Codebase state by year
        state_query = '''
            SELECT year, total_loc, duplication_percentage, 
                   technical_debt_ratio, performance_score
            FROM codebase_state
            ORDER BY year
        '''
        state_data = {row[0]: {
            'total_loc': row[1],
            'duplication_percentage': row[2],
            'technical_debt_ratio': row[3],
            'performance_score': row[4]
        } for row in conn.execute(state_query)}

        # Bug detection by method
        bug_query = '''
            SELECT detection_method, COUNT(*), AVG(time_to_detect_hours)
            FROM bugs
            GROUP BY detection_method
        '''
        bug_data = {row[0]: {
            'count': row[1],
            'avg_detection_time': row[2]
        } for row in conn.execute(bug_query)}

        conn.close()

        return {
            'features_by_year': features_data,
            'codebase_state_by_year': state_data,
            'bug_detection': bug_data
        }

    def generate_summary_report(self) -> str:
        """Generate summary report."""
        comparison = self.get_yearly_comparison()

        lines = [
            "# Simulation Metrics Summary Report",
            "",
            f"Generated: {datetime.now().isoformat()}",
            "",
            "## Features by Year",
            "",
        ]

        for year, data in sorted(comparison['features_by_year'].items()):
            lines.append(f"### Year {year}")
            lines.append(f"- Total Features: {data['total_features']}")
            lines.append(f"- Avg Duration: {data['avg_duration']:.1f} hours")
            lines.append(f"- Avg Bugs: {data['avg_bugs']:.2f}")
            lines.append(f"- Avg Quality: {data['avg_quality']:.1f}/10")
            lines.append(f"- AI-Assisted: {data['ai_assisted_count']}")
            lines.append("")

        lines.append("## Codebase Evolution")
        lines.append("")

        for year, data in sorted(comparison['codebase_state_by_year'].items()):
            lines.append(f"### Year {year}")
            lines.append(f"- LOC: {data['total_loc']:,}")
            lines.append(f"- Duplication: {data['duplication_percentage']:.1f}%")
            lines.append(f"- Tech Debt Ratio: {data['technical_debt_ratio']:.2f}")
            lines.append(f"- Performance Score: {data['performance_score']:.0f}/100")
            lines.append("")

        lines.append("## Bug Detection Effectiveness")
        lines.append("")

        for method, data in comparison['bug_detection'].items():
            lines.append(f"### {method.replace('_', ' ').title()}")
            lines.append(f"- Bugs Found: {data['count']}")
            lines.append(f"- Avg Detection Time: {data['avg_detection_time']:.1f} hours")
            lines.append("")

        return '\n'.join(lines)

    def export_json(self, output_path: str = "simulation_results.json"):
        """Export all metrics to JSON."""
        comparison = self.get_yearly_comparison()

        data = {
            'generated_at': datetime.now().isoformat(),
            'simulation_duration_hours': (datetime.now() - self.start_time).total_seconds() / 3600,
            'results': comparison
        }

        Path(output_path).write_text(json.dumps(data, indent=2))
        return output_path


def calculate_roi(ai_time_saved_hours: float, developer_hourly_rate: float = 75) -> Dict[str, float]:
    """Calculate ROI of AI assistance."""
    labor_cost_saved = ai_time_saved_hours * developer_hourly_rate
    tool_cost = 0  # Open source
    roi = ((labor_cost_saved - tool_cost) / tool_cost * 100) if tool_cost > 0 else float('inf')

    return {
        'time_saved_hours': ai_time_saved_hours,
        'labor_cost_saved': labor_cost_saved,
        'tool_cost': tool_cost,
        'roi_percentage': roi,
        'payback_period_days': 0  # Immediate for open source
    }


if __name__ == "__main__":
    # Test metrics framework
    metrics = SimulationMetrics("test_simulation.db")

    # Log sample data
    metrics.log_feature(FeatureMetric(
        feature_id="feat_001",
        feature_name="Add Graphical UI",
        year=1,
        started_at=datetime.now().isoformat(),
        completed_at=datetime.now().isoformat(),
        duration_hours=40.0,
        loc_added=2000,
        loc_removed=100,
        ai_assisted=True,
        bugs_introduced=2,
        bugs_critical=0,
        code_quality_score=8.0,
        developer_satisfaction=8,
        notes="AI helped with pygame integration"
    ))

    metrics.log_codebase_state(CodebaseState(
        year=1,
        timestamp=datetime.now().isoformat(),
        total_loc=7000,
        total_files=15,
        total_functions=85,
        total_classes=12,
        duplication_percentage=8.5,
        complexity_average=15.2,
        test_coverage_percentage=65.0,
        technical_debt_ratio=1.2,
        build_time_seconds=5.3,
        performance_score=85.0
    ))

    print("✅ Metrics framework initialized")
    print(metrics.generate_summary_report())
