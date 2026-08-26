import sys
from ai.departments.agent_council import get_agent_council
from core.markets import get_market_engine_registry
import os

council = get_agent_council()
registry = get_market_engine_registry()

print("=== MARKET ENGINES IN REGISTRY ===")
print("Total engines:", registry.get_total_engine_count())
dept_counts = {}
for k, e in registry.engines.items():
    dept = getattr(e, "specialist_department", None)
    dept_name = dept.__class__.__name__ if dept else "None"
    specs = getattr(dept, "specialists", []) if dept else []
    dept_counts[k] = len(specs)
    print(f"  [{k}] {e.market_name} ({e.__class__.__name__}) -> Dept: {dept_name} ({len(specs)} agents)")

print("\n=== COUNCIL DEPARTMENTS ===")
print("Total departments in council:", len(council.departments))
total_agents = 0
for d_name, d in council.departments.items():
    specs = getattr(d, "specialists", [])
    count = len(specs)
    total_agents += count
    sample = list(specs.keys())[:3] if isinstance(specs, dict) else specs[:3]
    print(f"  - {d_name}: {count} specialists ({type(specs).__name__}): {sample}")

print(f"\nTotal logical specialist agents across council: {total_agents}")
print("\nSum of 12 engines + Portfolio:", sum(dept_counts.values()) + len(getattr(council.departments.get("PORTFOLIO"), "specialists", [])))
