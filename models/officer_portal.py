"""
Credit Officer Portal Module
Allows credit officers to input qualitative notes and observations
that can adjust the final risk score.
"""

from typing import Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class OfficerNote:
    """Represents a credit officer's note or observation."""
    id: str
    category: str  # visit, conversation, document, intelligence
    subject: str
    content: str
    impact: str  # positive, negative, neutral
    score_adjustment: int  # -20 to +20
    timestamp: str
    officer_name: str = "Credit Officer"


class OfficerPortal:
    """
    Credit Officer Portal for qualitative inputs.
    Officers can add notes during due diligence that affect scoring.
    """
    
    # Category configurations
    CATEGORIES = {
        'factory_visit': {
            'label': '🏭 Factory/Unit Visit',
            'impact_range': (-15, 15),
            'examples': [
                'Factory operating at full capacity',
                'Factory operating at 40% capacity - concern',
                'Machinery appears old/unmaintained',
                'New machinery observed',
                'Labor shortage noted'
            ]
        },
        'management_meeting': {
            'label': '🤝 Management Meeting',
            'impact_range': (-15, 15),
            'examples': [
                'Professional and transparent',
                'Reluctant to share details',
                'Strong management team',
                'Experienced but conservative',
                'High promoter involvement'
            ]
        },
        'market_intelligence': {
            'label': '📊 Market Intelligence',
            'impact_range': (-20, 20),
            'examples': [
                'Strong market position',
                'Facing stiff competition',
                'Losing market share',
                'New entrant in market',
                'Pricing pressure noted'
            ]
        },
        'document_review': {
            'label': '📄 Document Review',
            'impact_range': (-15, 15),
            'examples': [
                'Records well maintained',
                'Incomplete documentation',
                'Audited financials available',
                'Qualified audit opinion',
                'Recent restructuring noted'
            ]
        },
        'reference_check': {
            'label': '📞 Reference Check',
            'impact_range': (-15, 15),
            'examples': [
                'Good repayment track record',
                'Delayed payments reported',
                'Difficult to contact',
                'Good relationship with bankers',
                'History of disputes'
            ]
        },
        'collateral_visit': {
            'label': '🏠 Collateral Visit',
            'impact_range': (-10, 10),
            'examples': [
                'Property in good condition',
                'Property occupied by third party',
                'Clear title documents',
                'Title documents pending',
                'Valuation seems fair'
            ]
        },
        'general': {
            'label': '📝 General Observation',
            'impact_range': (-10, 10),
            'examples': [
                'Positive overall impression',
                'Concerns noted',
                'Additional due diligence needed',
                'Standard assessment',
                'No red flags'
            ]
        }
    }
    
    def __init__(self):
        self.notes: List[OfficerNote] = []
        self.score_adjustments: Dict[str, int] = {}
    
    def add_note(
        self,
        category: str,
        subject: str,
        content: str,
        impact: str,
        score_adjustment: int,
        officer_name: str = "Credit Officer"
    ) -> OfficerNote:
        """
        Add a new note from the credit officer.
        
        Args:
            category: Category of the note
            subject: Brief subject line
            content: Detailed observation
            impact: Impact type (positive/negative/neutral)
            score_adjustment: Score adjustment (-20 to +20)
            officer_name: Name of the officer
            
        Returns:
            Created OfficerNote object
        """
        note_id = f"NOTE-{len(self.notes) + 1:04d}"
        
        note = OfficerNote(
            id=note_id,
            category=category,
            subject=subject,
            content=content,
            impact=impact,
            score_adjustment=score_adjustment,
            timestamp=datetime.now().isoformat(),
            officer_name=officer_name
        )
        
        self.notes.append(note)
        self._recalculate_adjustments()
        
        return note
    
    def _recalculate_adjustments(self):
        """Recalculate total score adjustments."""
        self.score_adjustments = {
            'total': sum(n.score_adjustment for n in self.notes),
            'positive': sum(n.score_adjustment for n in self.notes if n.impact == 'positive'),
            'negative': sum(n.score_adjustment for n in self.notes if n.impact == 'negative'),
            'neutral': sum(n.score_adjustment for n in self.notes if n.impact == 'neutral'),
            'note_count': len(self.notes)
        }
    
    def get_notes(self, category: str = None) -> List[OfficerNote]:
        """Get all notes, optionally filtered by category."""
        if category:
            return [n for n in self.notes if n.category == category]
        return self.notes
    
    def get_total_adjustment(self) -> int:
        """Get total score adjustment from all notes."""
        return self.score_adjustments.get('total', 0)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of officer inputs."""
        summary = {
            'total_notes': len(self.notes),
            'total_adjustment': self.get_total_adjustment(),
            'by_category': {},
            'by_impact': {
                'positive': 0,
                'negative': 0,
                'neutral': 0
            }
        }
        
        # Count by category
        for cat in self.CATEGORIES:
            notes_in_cat = [n for n in self.notes if n.category == cat]
            if notes_in_cat:
                summary['by_category'][cat] = {
                    'count': len(notes_in_cat),
                    'adjustment': sum(n.score_adjustment for n in notes_in_cat)
                }
        
        # Count by impact
        for note in self.notes:
            summary['by_impact'][note.impact] += 1
        
        return summary
    
    def generate_officer_report(self) -> str:
        """Generate a text report of officer observations."""
        if not self.notes:
            return "No officer notes recorded."
        
        lines = []
        lines.append("=" * 60)
        lines.append("CREDIT OFFICER DUE DILIGENCE REPORT")
        lines.append("=" * 60)
        lines.append("")
        
        # Summary
        summary = self.get_summary()
        lines.append(f"Total Notes: {summary['total_notes']}")
        lines.append(f"Net Score Adjustment: {summary['total_adjustment']:+d} points")
        lines.append("")
        
        # By category
        lines.append("-" * 60)
        lines.append("OBSERVATIONS BY CATEGORY")
        lines.append("-" * 60)
        
        for cat, data in summary['by_category'].items():
            cat_label = self.CATEGORIES.get(cat, {}).get('label', cat)
            lines.append(f"\n{cat_label}:")
            lines.append(f"  Notes: {data['count']}, Adjustment: {data['adjustment']:+d}")
        
        lines.append("")
        lines.append("-" * 60)
        lines.append("DETAILED NOTES")
        lines.append("-" * 60)
        
        for note in self.notes:
            lines.append(f"\n[{note.id}] {note.subject}")
            lines.append(f"Category: {note.category}")
            lines.append(f"Impact: {note.impact.upper()} ({note.score_adjustment:+d})")
            lines.append(f"Content: {note.content}")
            lines.append(f"Date: {note.timestamp}")
        
        return "\n".join(lines)
    
    def adjust_base_score(self, base_score: int) -> int:
        """
        Adjust a base score based on officer notes.
        
        Args:
            base_score: The calculated base score
            
        Returns:
            Adjusted score
        """
        adjustment = self.get_total_adjustment()
        adjusted = base_score + adjustment
        return max(0, min(100, adjusted))


# Pre-defined note templates for quick entry
NOTE_TEMPLATES = {
    'factory_visit': [
        ("Excellent infrastructure", "positive", 10),
        ("Operating at capacity >80%", "positive", 8),
        ("Operating at 50-80% capacity", "neutral", 0),
        ("Operating at <50% capacity", "negative", -10),
        ("Machinery appears old", "negative", -8),
        ("Workers present but low activity", "negative", -12)
    ],
    'management_meeting': [
        ("Professional presentation", "positive", 8),
        ("Transparent and open", "positive", 10),
        ("Reluctant to answer questions", "negative", -8),
        ("Inconsistent responses", "negative", -12),
        ("Strong industry knowledge", "positive", 6),
        ("First generation entrepreneur", "neutral", 0)
    ],
    'market_intelligence': [
        ("Market leader in segment", "positive", 10),
        ("Strong brand recall", "positive", 8),
        ("Facing pricing pressure", "negative", -6),
        ("Losing market share", "negative", -10),
        ("New competitor entry", "negative", -5),
        ("Export opportunities", "positive", 8)
    ],
    'document_review': [
        ("Clean audit report", "positive", 8),
        ("Qualified audit opinion", "negative", -10),
        ("All documents complete", "positive", 6),
        ("Missing documents", "negative", -8),
        ("Audited financials available", "positive", 5),
        ("Only provisional financials", "negative", -5)
    ]
}


def create_portal() -> OfficerPortal:
    """Create a new officer portal."""
    return OfficerPortal()

