"""
Debug Intelligence - AI-powered debugging and feature assistance.

Features:
- Pattern-based bug prediction
- Code smell detection
- Feature addition suggestions
- Interactive debugging assistant
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
import json

from .ast_parser import FunctionSignature, ClassSignature
from .pattern_scanner import Pattern
from .code_intelligence import CodeIntelligence, AIConfig, CodeInsight


@dataclass
class DebugSession:
    """Interactive debugging session."""
    session_id: str
    file_path: str
    function_name: str
    issue_description: str
    insights: List[CodeInsight] = field(default_factory=list)
    conversation: List[Dict[str, str]] = field(default_factory=list)
    resolved: bool = False


@dataclass
class CodeSmell:
    """Detected code smell."""
    smell_type: str  # duplication, complexity, long_method, etc.
    severity: str  # low, medium, high, critical
    location: str
    description: str
    suggestion: str
    confidence: float


class DebugIntelligence:
    """AI-powered debugging intelligence."""

    CODE_SMELL_PATTERNS = {
        "duplication": ["similar", "duplicate", "copy", "repeat"],
        "complexity": ["complex", "nested", "deep", "complicated"],
        "long_method": ["long", "many lines", "verbose"],
        "large_class": ["large", "many methods", "god class"],
        "missing_tests": ["no test", "untested", "missing coverage"],
        "hardcoded": ["hardcode", "literal", "magic number"],
    }

    def __init__(self, ai_config: AIConfig = None):
        self.ai = CodeIntelligence(ai_config)
        self.sessions: Dict[str, DebugSession] = {}

    def analyze_for_bugs(
        self,
        signatures: List[FunctionSignature],
        patterns: List[Pattern],
        code: str = ""
    ) -> List[CodeInsight]:
        """
        Analyze code for potential bugs.

        Args:
            signatures: Function signatures
            patterns: Detected patterns
            code: Optional full code for deeper analysis

        Returns:
            List of bug insights
        """
        insights = []

        # AI-powered bug prediction
        ai_bugs = self.ai.predict_bugs(signatures, patterns)
        insights.extend(ai_bugs)

        # Pattern-based bug detection
        for pattern in patterns:
            if pattern.frequency > 10 and pattern.similarity > 90:
                insights.append(CodeInsight(
                    insight_type="bug",
                    confidence=80.0,
                    description=f"High duplication detected: {pattern.description}",
                    location=pattern.occurrences[0] if pattern.occurrences else "unknown",
                    suggestion="Consider extracting common logic to a shared function",
                    references=pattern.occurrences[:5]
                ))

        # Detect suspicious function names
        suspicious_names = ["temp", "foo", "bar", "baz", "test", "debug"]
        for sig in signatures:
            for suspicious in suspicious_names:
                if suspicious in sig.name.lower() and sig.body_lines > 10:
                    insights.append(CodeInsight(
                        insight_type="bug",
                        confidence=60.0,
                        description=f"Suspicious function name '{sig.name}' with substantial logic",
                        location=f"{sig.file}:{sig.full_name}",
                        suggestion="Rename function to better reflect its purpose",
                        references=[f"{sig.file}:{sig.full_name}"]
                    ))

        return insights

    def detect_code_smells(
        self,
        signatures: List[FunctionSignature],
        patterns: List[Pattern]
    ) -> List[CodeSmell]:
        """
        Detect code smells in codebase.

        Args:
            signatures: Function signatures
            patterns: Detected patterns

        Returns:
            List of detected code smells
        """
        smells = []

        # Long methods
        for sig in signatures:
            if sig.body_lines > 50:
                smells.append(CodeSmell(
                    smell_type="long_method",
                    severity="high" if sig.body_lines > 100 else "medium",
                    location=f"{sig.file}:{sig.full_name}",
                    description=f"Method has {sig.body_lines} lines",
                    suggestion="Break down into smaller, focused methods",
                    confidence=90.0
                ))

        # Deep nesting (detected via docstring keywords)
        for sig in signatures:
            doc = (sig.docstring or "").lower()
            if any(word in doc for word in ["nested", "deep", "complex"]):
                smells.append(CodeSmell(
                    smell_type="complexity",
                    severity="medium",
                    location=f"{sig.file}:{sig.full_name}",
                    description="Potentially complex nested logic",
                    suggestion="Simplify control flow, consider early returns",
                    confidence=70.0
                ))

        # Duplicate patterns
        for pattern in patterns:
            if pattern.frequency > 5:
                smells.append(CodeSmell(
                    smell_type="duplication",
                    severity="high" if pattern.frequency > 10 else "medium",
                    location=pattern.occurrences[0] if pattern.occurrences else "unknown",
                    description=f"{pattern.description} appears {pattern.frequency} times",
                    suggestion="Consolidate duplicate logic",
                    confidence=pattern.similarity
                ))

        # Large classes
        class_methods: Dict[str, List[FunctionSignature]] = {}
        for sig in signatures:
            if sig.class_name:
                key = f"{sig.file}:{sig.class_name}"
                class_methods.setdefault(key, []).append(sig)

        for location, methods in class_methods.items():
            if len(methods) > 20:
                smells.append(CodeSmell(
                    smell_type="large_class",
                    severity="high",
                    location=location,
                    description=f"Class has {len(methods)} methods",
                    suggestion="Consider splitting into smaller, focused classes",
                    confidence=85.0
                ))

        return smells

    def start_debug_session(
        self,
        file_path: str,
        function_name: str,
        issue_description: str
    ) -> DebugSession:
        """
        Start an interactive debugging session.

        Args:
            file_path: Path to file
            function_name: Function with issue
            issue_description: Description of the problem

        Returns:
            DebugSession object
        """
        import hashlib
        session_id = hashlib.md5(
            f"{file_path}:{function_name}:{issue_description}".encode()
        ).hexdigest()[:8]

        session = DebugSession(
            session_id=session_id,
            file_path=file_path,
            function_name=function_name,
            issue_description=issue_description
        )

        self.sessions[session_id] = session
        return session

    def debug_session_ask(
        self,
        session_id: str,
        question: str,
        code_context: str = ""
    ) -> str:
        """
        Ask a question in a debugging session.

        Args:
            session_id: Session ID
            question: Question to ask
            code_context: Optional code context

        Returns:
            AI-generated answer
        """
        if session_id not in self.sessions:
            return "Session not found"

        session = self.sessions[session_id]

        prompt = f"""Debugging Session: {session_id}

File: {session.file_path}
Function: {session.function_name}
Issue: {session.issue_description}

Code Context:
{code_context}

Question: {question}

Provide a helpful debugging response with:
1. Potential causes
2. How to diagnose
3. Suggested fixes"""

        answer = self.ai._call_llm(prompt, system="You are an expert debugging assistant.")

        # Add to conversation
        session.conversation.append({
            "role": "user",
            "content": question
        })
        session.conversation.append({
            "role": "assistant",
            "content": answer
        })

        return answer

    def suggest_feature_additions(
        self,
        signatures: List[FunctionSignature],
        shorthand: str,
        user_request: str = ""
    ) -> List[CodeInsight]:
        """
        Suggest feature additions based on codebase analysis.

        Args:
            signatures: Function signatures
            shorthand: Code shorthand
            user_request: Optional user feature request

        Returns:
            List of feature suggestions
        """
        context = f"User request: {user_request}" if user_request else ""
        return self.ai.suggest_features("", shorthand, context)

    def generate_refactoring_plan(
        self,
        smells: List[CodeSmell],
        bugs: List[CodeInsight]
    ) -> str:
        """
        Generate a prioritized refactoring plan.

        Args:
            smells: Detected code smells
            bugs: Detected bugs

        Returns:
            Markdown refactoring plan
        """
        lines = [
            "# Refactoring Plan",
            "",
            "## Priority 1: Critical Issues",
            "",
        ]

        # Critical bugs
        critical_bugs = [b for b in bugs if b.confidence > 80]
        if critical_bugs:
            for i, bug in enumerate(critical_bugs[:5], 1):
                lines.append(f"{i}. **{bug.location}**")
                lines.append(f"   - Issue: {bug.description}")
                lines.append(f"   - Fix: {bug.suggestion}")
                lines.append("")
        else:
            lines.append("No critical bugs detected.")
            lines.append("")

        # High severity smells
        lines.append("## Priority 2: Code Smells")
        lines.append("")

        high_severity = [s for s in smells if s.severity in ["high", "critical"]]
        if high_severity:
            for i, smell in enumerate(high_severity[:5], 1):
                lines.append(f"{i}. **{smell.smell_type.replace('_', ' ').title()}** - {smell.location}")
                lines.append(f"   - {smell.description}")
                lines.append(f"   - Suggestion: {smell.suggestion}")
                lines.append("")
        else:
            lines.append("No high-severity code smells.")
            lines.append("")

        # Medium priority
        lines.append("## Priority 3: Improvements")
        lines.append("")

        medium_severity = [s for s in smells if s.severity == "medium"]
        if medium_severity:
            lines.append(f"{len(medium_severity)} medium-priority improvements identified.")
            lines.append("")
            for smell in medium_severity[:3]:
                lines.append(f"- {smell.location}: {smell.description}")
        else:
            lines.append("No medium-priority improvements.")

        lines.append("")
        lines.append("---")
        lines.append("*Generated by AI Debug Intelligence*")

        return '\n'.join(lines)

    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """Get summary of a debugging session."""
        if session_id not in self.sessions:
            return {"error": "Session not found"}

        session = self.sessions[session_id]
        return {
            "session_id": session.session_id,
            "file": session.file_path,
            "function": session.function_name,
            "issue": session.issue_description,
            "messages": len(session.conversation),
            "resolved": session.resolved,
            "insights": [i.to_dict() for i in session.insights]
        }

    def export_debug_report(
        self,
        bugs: List[CodeInsight],
        smells: List[CodeSmell],
        output_path: Path
    ) -> str:
        """
        Export comprehensive debug report.

        Args:
            bugs: Detected bugs
            smells: Detected code smells
            output_path: Output file path

        Returns:
            Path to exported report
        """
        lines = [
            "# Debug Intelligence Report",
            "",
            "## Executive Summary",
            "",
            f"- **Bugs Detected:** {len(bugs)}",
            f"- **Code Smells:** {len(smells)}",
            f"- **Critical Issues:** {len([b for b in bugs if b.confidence > 80])}",
            "",
        ]

        # Bug details
        lines.append("## Bug Analysis")
        lines.append("")
        for bug in sorted(bugs, key=lambda b: b.confidence, reverse=True)[:10]:
            lines.append(f"### {bug.location}")
            lines.append(f"- **Type:** {bug.insight_type}")
            lines.append(f"- **Description:** {bug.description}")
            lines.append(f"- **Confidence:** {bug.confidence:.0f}%")
            lines.append(f"- **Suggestion:** {bug.suggestion}")
            lines.append("")

        # Code smell details
        lines.append("## Code Smells")
        lines.append("")
        for smell in sorted(smells, key=lambda s: s.confidence, reverse=True)[:10]:
            lines.append(f"### {smell.smell_type.replace('_', ' ').title()}")
            lines.append(f"- **Location:** {smell.location}")
            lines.append(f"- **Severity:** {smell.severity}")
            lines.append(f"- **Description:** {smell.description}")
            lines.append(f"- **Suggestion:** {smell.suggestion}")
            lines.append("")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text('\n'.join(lines))

        return str(output_path)
