"""
Hargineer.AI Persona Engine - Core Implementation
Reads .md governance documents and enforces persona rules
"""

import re
from dataclasses import dataclass
from typing import List, Dict, Optional, Set
from enum import Enum
from datetime import datetime


class ActionType(Enum):
    """Types of actions a persona can take"""
    AUTONOMOUS = "autonomous"  # AI can do without asking
    REQUIRES_HUMAN = "requires_human"  # Must ask human
    PROHIBITED = "prohibited"  # Never allowed


class CommunicationType(Enum):
    """Types of communication between personas"""
    IMMEDIATE = "immediate"  # Critical, override all filters
    BATCHED = "batched"  # Group with other updates
    SCHEDULED = "scheduled"  # Send at specific time


@dataclass
class AccessRule:
    """Defines what a persona can/cannot access"""
    can_access: List[str]
    cannot_access: List[str]
    can_share: List[str]
    cannot_share: List[str]


@dataclass
class CommunicationRule:
    """Defines how personas communicate"""
    receives_from: Dict[str, List[str]]  # persona -> list of content types
    sends_to: Dict[str, List[str]]
    workflows: Dict[str, Dict]  # workflow_name -> workflow_definition


@dataclass
class BehaviorRule:
    """Defines what actions persona can take"""
    autonomous_actions: List[str]
    requires_human_decision: List[str]
    prohibited_actions: List[str]


@dataclass
class Persona:
    """Complete persona definition"""
    role: str
    primary_accountability: str
    authority_level: str
    context: Dict[str, any]
    access_rules: AccessRule
    communication_rules: CommunicationRule
    behavior_rules: BehaviorRule
    outcome_accountability: List[str]
    interface_priorities: Dict[str, List[str]]
    quality_flags: List[str]
    version: str
    last_updated: str


class PersonaEngine:
    """
    Core engine that reads .md governance documents and enforces rules.
    This is the heart of the Relational AI Stack.
    """
    
    def __init__(self):
        self.personas: Dict[str, Persona] = {}
        self.active_workflows: List[Dict] = []
        self.audit_log: List[Dict] = []
    
    def load_persona_from_md(self, filepath: str) -> Persona:
        """
        Parse a .md governance document and create a Persona object.
        This is where natural language governance becomes executable code.
        """
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Extract sections using regex
        sections = self._parse_sections(content)
        
        # Parse identity section
        identity = self._parse_identity(sections.get('Persona Identity', ''))
        
        # Parse context
        context = self._parse_context(sections.get('Context', ''))
        
        # Parse access rules
        access_rules = self._parse_access_rules(
            sections.get('Document Access Rules', '')
        )
        
        # Parse communication rules
        communication_rules = self._parse_communication_rules(
            sections.get('Communication Rules', '')
        )
        
        # Parse behavior rules
        behavior_rules = self._parse_behavior_rules(
            sections.get('Behavior Rules', '')
        )
        
        # Parse outcome accountability
        outcomes = self._parse_list_section(
            sections.get('Outcome Accountability', '')
        )
        
        # Parse interface priorities
        interface_priorities = self._parse_interface_priorities(
            sections.get('Interface Priorities (What Surfaces First)', '')
        )
        
        # Parse quality flags
        quality_flags = self._parse_list_section(
            sections.get('Quality Flags', '')
        )
        
        # Parse version info
        version_info = self._parse_version(sections.get('Version', ''))
        
        persona = Persona(
            role=identity['role'],
            primary_accountability=identity['accountability'],
            authority_level=identity['authority'],
            context=context,
            access_rules=access_rules,
            communication_rules=communication_rules,
            behavior_rules=behavior_rules,
            outcome_accountability=outcomes,
            interface_priorities=interface_priorities,
            quality_flags=quality_flags,
            version=version_info['version'],
            last_updated=version_info['last_updated']
        )
        
        self.personas[identity['role']] = persona
        return persona
    
    def _parse_sections(self, content: str) -> Dict[str, str]:
        """Split markdown document into sections by headers"""
        sections = {}
        current_section = None
        current_content = []
        
        for line in content.split('\n'):
            if line.startswith('## '):
                if current_section:
                    sections[current_section] = '\n'.join(current_content)
                current_section = line[3:].strip()
                current_content = []
            elif line.startswith('# ') and not line.startswith('## '):
                # Top level header (document title)
                continue
            else:
                current_content.append(line)
        
        if current_section:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def _parse_identity(self, content: str) -> Dict:
        """Parse the Persona Identity section"""
        identity = {}
        for line in content.split('\n'):
            if '**Role**:' in line:
                identity['role'] = line.split('**Role**:')[1].strip()
            elif '**Primary Accountability**:' in line:
                identity['accountability'] = line.split('**Primary Accountability**:')[1].strip()
            elif '**Authority Level**:' in line:
                identity['authority'] = line.split('**Authority Level**:')[1].strip()
        return identity
    
    def _parse_context(self, content: str) -> Dict:
        """Parse the Context section"""
        context = {
            'description': '',
            'daily_priorities': [],
            'cognitive_challenges': []
        }
        
        lines = content.split('\n')
        current_subsection = None
        
        for line in lines:
            if '### Daily Priorities' in line:
                current_subsection = 'priorities'
            elif '### Cognitive Load Challenges' in line:
                current_subsection = 'challenges'
            elif line.strip().startswith('- ') or line.strip().startswith('1.'):
                item = re.sub(r'^[\d\.\-\s]+', '', line).strip()
                if current_subsection == 'priorities':
                    context['daily_priorities'].append(item)
                elif current_subsection == 'challenges':
                    context['cognitive_challenges'].append(item)
            elif current_subsection is None and line.strip():
                context['description'] += line + ' '
        
        context['description'] = context['description'].strip()
        return context
    
    def _parse_access_rules(self, content: str) -> AccessRule:
        """Parse Document Access Rules section"""
        can_access = []
        cannot_access = []
        can_share = []
        cannot_share = []
        
        current_section = None
        
        for line in content.split('\n'):
            if '### CAN Access' in line:
                current_section = 'can_access'
            elif '### CANNOT Access' in line:
                current_section = 'cannot_access'
            elif '### CAN Share' in line:
                current_section = 'can_share'
            elif '### CANNOT Share' in line:
                current_section = 'cannot_share'
            elif line.strip().startswith('- '):
                item = line.strip()[2:].strip()
                if current_section == 'can_access':
                    can_access.append(item)
                elif current_section == 'cannot_access':
                    cannot_access.append(item)
                elif current_section == 'can_share':
                    can_share.append(item)
                elif current_section == 'cannot_share':
                    cannot_share.append(item)
        
        return AccessRule(
            can_access=can_access,
            cannot_access=cannot_access,
            can_share=can_share,
            cannot_share=cannot_share
        )
    
    def _parse_communication_rules(self, content: str) -> CommunicationRule:
        """Parse Communication Rules section"""
        receives_from = {}
        sends_to = {}
        workflows = {}
        
        current_section = None
        current_persona = None
        
        for line in content.split('\n'):
            if '### Receives From' in line:
                current_section = 'receives'
            elif '### Sends To' in line:
                current_section = 'sends'
            elif '### Communication Workflow' in line:
                current_section = 'workflow'
            elif line.strip().startswith('- **'):
                # Parse "- **Persona**: content types"
                match = re.match(r'- \*\*([^*]+)\*\*:\s*(.+)', line.strip())
                if match:
                    persona = match.group(1)
                    content_types = [x.strip() for x in match.group(2).split(',')]
                    if current_section == 'receives':
                        receives_from[persona] = content_types
                    elif current_section == 'sends':
                        sends_to[persona] = content_types
        
        return CommunicationRule(
            receives_from=receives_from,
            sends_to=sends_to,
            workflows=workflows
        )
    
    def _parse_behavior_rules(self, content: str) -> BehaviorRule:
        """Parse Behavior Rules section"""
        autonomous = []
        requires_human = []
        prohibited = []
        
        current_section = None
        
        for line in content.split('\n'):
            if '### Autonomous Actions' in line:
                current_section = 'autonomous'
            elif '### Requires Human Decision' in line:
                current_section = 'requires_human'
            elif '### Prohibited Actions' in line:
                current_section = 'prohibited'
            elif line.strip().startswith('- '):
                item = line.strip()[2:].strip()
                if current_section == 'autonomous':
                    autonomous.append(item)
                elif current_section == 'requires_human':
                    requires_human.append(item)
                elif current_section == 'prohibited':
                    prohibited.append(item)
        
        return BehaviorRule(
            autonomous_actions=autonomous,
            requires_human_decision=requires_human,
            prohibited_actions=prohibited
        )
    
    def _parse_list_section(self, content: str) -> List[str]:
        """Parse a simple bulleted list section"""
        items = []
        for line in content.split('\n'):
            if line.strip().startswith('- ') or line.strip().startswith('**'):
                item = re.sub(r'[\-\*\s]+', '', line, count=1).strip()
                if item:
                    items.append(item)
        return items
    
    def _parse_interface_priorities(self, content: str) -> Dict[str, List[str]]:
        """Parse Interface Priorities section"""
        priorities = {}
        current_context = None
        
        for line in content.split('\n'):
            if '### ' in line:
                current_context = line.replace('###', '').strip()
                priorities[current_context] = []
            elif line.strip().startswith(('1.', '2.', '3.', '4.', '5.')):
                item = re.sub(r'^\d+\.\s*', '', line).strip()
                if current_context:
                    priorities[current_context].append(item)
        
        return priorities
    
    def _parse_version(self, content: str) -> Dict:
        """Parse Version section"""
        version_info = {
            'version': '1.0',
            'last_updated': datetime.now().isoformat()
        }
        
        for line in content.split('\n'):
            if '**Document Version**:' in line:
                version_info['version'] = line.split(':')[1].strip()
            elif '**Last Updated**:' in line:
                version_info['last_updated'] = line.split(':')[1].strip()
        
        return version_info
    
    # Enforcement Methods
    
    def check_access_permission(
        self, 
        persona_role: str, 
        resource_type: str,
        action: str  # 'access' or 'share'
    ) -> tuple[bool, Optional[str]]:
        """
        Check if a persona can access or share a resource.
        Returns (allowed: bool, reason: Optional[str])
        """
        if persona_role not in self.personas:
            return False, f"Persona {persona_role} not found"
        
        persona = self.personas[persona_role]
        rules = persona.access_rules
        
        if action == 'access':
            # Check CANNOT first (blocklist takes precedence)
            for blocked in rules.cannot_access:
                if self._matches_rule(resource_type, blocked):
                    return False, f"Access denied: {blocked}"
            
            # Check CAN
            for allowed in rules.can_access:
                if self._matches_rule(resource_type, allowed):
                    return True, None
            
            return False, "Resource not in allowed access list"
        
        elif action == 'share':
            # Check CANNOT first
            for blocked in rules.cannot_share:
                if self._matches_rule(resource_type, blocked):
                    return False, f"Sharing denied: {blocked}"
            
            # Check CAN
            for allowed in rules.can_share:
                if self._matches_rule(resource_type, allowed):
                    return True, None
            
            return False, "Resource not in allowed sharing list"
        
        return False, "Invalid action type"
    
    def _matches_rule(self, resource: str, rule: str) -> bool:
        """Check if a resource matches a rule (simple string matching for now)"""
        # Convert to lowercase for case-insensitive matching
        resource_lower = resource.lower()
        rule_lower = rule.lower()
        
        # Check for keyword matches
        rule_keywords = rule_lower.split()
        return any(keyword in resource_lower for keyword in rule_keywords)
    
    def check_action_permission(
        self,
        persona_role: str,
        action: str
    ) -> ActionType:
        """
        Determine if an action is autonomous, requires human, or is prohibited.
        """
        if persona_role not in self.personas:
            return ActionType.PROHIBITED
        
        persona = self.personas[persona_role]
        rules = persona.behavior_rules
        
        # Check prohibited first
        for prohibited in rules.prohibited_actions:
            if self._matches_rule(action, prohibited):
                self._log_audit(persona_role, action, ActionType.PROHIBITED)
                return ActionType.PROHIBITED
        
        # Check autonomous
        for autonomous in rules.autonomous_actions:
            if self._matches_rule(action, autonomous):
                self._log_audit(persona_role, action, ActionType.AUTONOMOUS)
                return ActionType.AUTONOMOUS
        
        # Check requires human
        for requires in rules.requires_human_decision:
            if self._matches_rule(action, requires):
                self._log_audit(persona_role, action, ActionType.REQUIRES_HUMAN)
                return ActionType.REQUIRES_HUMAN
        
        # Default to requires human for safety
        self._log_audit(persona_role, action, ActionType.REQUIRES_HUMAN, 
                       "Action not in governance document, defaulting to human oversight")
        return ActionType.REQUIRES_HUMAN
    
    def can_communicate(
        self,
        from_persona: str,
        to_persona: str,
        content_type: str
    ) -> tuple[bool, Optional[str]]:
        """
        Check if one persona can send a specific content type to another.
        """
        if from_persona not in self.personas:
            return False, f"Sender persona {from_persona} not found"
        
        persona = self.personas[from_persona]
        sends_to = persona.communication_rules.sends_to
        
        if to_persona not in sends_to:
            return False, f"{from_persona} not authorized to send to {to_persona}"
        
        allowed_content = sends_to[to_persona]
        
        for allowed_type in allowed_content:
            if self._matches_rule(content_type, allowed_type):
                return True, None
        
        return False, f"Content type '{content_type}' not allowed in {from_persona} -> {to_persona} communication"
    
    def _log_audit(
        self,
        persona_role: str,
        action: str,
        action_type: ActionType,
        note: Optional[str] = None
    ):
        """Log all access and action decisions for audit trail"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'persona': persona_role,
            'action': action,
            'action_type': action_type.value,
            'note': note
        }
        self.audit_log.append(log_entry)
    
    def get_interface_priorities(
        self,
        persona_role: str,
        context: str
    ) -> List[str]:
        """
        Get what should surface first in the persona's interface for a given context.
        Examples: "Morning Dashboard (8:00 AM - 11:00 AM)", "Emergency Context"
        """
        if persona_role not in self.personas:
            return []
        
        persona = self.personas[persona_role]
        priorities = persona.interface_priorities
        
        # Find matching context
        for context_key, priority_list in priorities.items():
            if context.lower() in context_key.lower():
                return priority_list
        
        return []
    
    def export_audit_log(self, filepath: str):
        """Export audit log for regulatory compliance"""
        import json
        with open(filepath, 'w') as f:
            json.dump(self.audit_log, f, indent=2)


# Example usage
if __name__ == "__main__":
    # Initialize engine
    engine = PersonaEngine()
    
    # Load personas from .md files
    doctor = engine.load_persona_from_md('/home/claude/personas/doctor.md')
    nurse = engine.load_persona_from_md('/home/claude/personas/nurse.md')
    lab_tech = engine.load_persona_from_md('/home/claude/personas/lab-technician.md')
    
    print("✓ Loaded personas:")
    print(f"  - {doctor.role}")
    print(f"  - {nurse.role}")
    print(f"  - {lab_tech.role}")
    
    # Test access control
    print("\n--- Access Control Tests ---")
    
    allowed, reason = engine.check_access_permission(
        'Consultant Physician / Doctor',
        'lab report for assigned patient',
        'access'
    )
    print(f"Doctor accessing assigned patient lab: {allowed}")
    
    allowed, reason = engine.check_access_permission(
        'Ward Nurse / Registered Nurse',
        'patient records for non-assigned ward',
        'access'
    )
    print(f"Nurse accessing non-assigned ward: {allowed} - {reason}")
    
    # Test action permissions
    print("\n--- Action Permission Tests ---")
    
    action_type = engine.check_action_permission(
        'Consultant Physician / Doctor',
        'Fetch and display newly completed lab reports'
    )
    print(f"Doctor fetching lab reports: {action_type.value}")
    
    action_type = engine.check_action_permission(
        'Clinical Lab Technician / Medical Laboratory Scientist',
        'Releasing unverified results to clinical staff'
    )
    print(f"Lab tech releasing unverified results: {action_type.value}")
    
    # Test communication rules
    print("\n--- Communication Tests ---")
    
    can_send, reason = engine.can_communicate(
        'Clinical Lab Technician / Medical Laboratory Scientist',
        'Consultant Physician / Doctor',
        'Completed lab reports'
    )
    print(f"Lab tech sending report to doctor: {can_send}")
    
    can_send, reason = engine.can_communicate(
        'Ward Nurse / Registered Nurse',
        'Consultant Physician / Doctor',
        'Critical lab values'
    )
    print(f"Nurse sending critical values to doctor: {can_send}")
    
    # Test interface priorities
    print("\n--- Interface Priority Tests ---")
    
    priorities = engine.get_interface_priorities(
        'Consultant Physician / Doctor',
        'Morning Dashboard'
    )
    print(f"Doctor morning priorities ({len(priorities)} items):")
    for i, priority in enumerate(priorities, 1):
        print(f"  {i}. {priority}")
    
    # Export audit log
    engine.export_audit_log('/home/claude/audit_log.json')
    print(f"\n✓ Audit log exported ({len(engine.audit_log)} entries)")
