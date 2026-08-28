"""Alpha Trading 305 - Inspect and Reconcile All 13 Departments and 166 Agents."""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai.departments.agent_council import get_agent_council, AgentCouncil

def inspect():
    council = AgentCouncil()
    departments = council.list_all_departments()
    
    print(f"Total Departments: {len(departments)}")
    total_specialists = 0
    
    dept_breakdown = {}
    all_agents = []
    
    for dept in departments:
        name = dept.department_name
        asset_class = dept.asset_class
        specs = dept.list_specialists()
        count = len(specs)
        total_specialists += count
        dept_breakdown[asset_class] = {
            "name": name,
            "count": count,
            "specialists": [s.name for s in specs]
        }
        for s in specs:
            all_agents.append({
                "agent_id": s.agent_id,
                "name": s.name,
                "role": s.role,
                "asset_class": s.asset_class,
                "model": s.preferred_model_id,
                "tier": s.tier_level,
                "description": s.description
            })
            
    print(f"Total Specialists Found: {total_specialists}")
    print("\nDepartment Breakdown:")
    for ac, info in dept_breakdown.items():
        print(f" - {ac} ({info['name']}): {info['count']} specialists")
        
    print(f"\nSample Agents (First 5):")
    for a in all_agents[:5]:
        print(f"   [{a['asset_class']}] {a['agent_id']} - {a['name']} ({a['role']}) -> {a['model']}")

if __name__ == "__main__":
    inspect()
