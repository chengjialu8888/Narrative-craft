#!/usr/bin/env python3
"""
Analyze edge cases in trigger evaluation.
Focus on queries where triggering decision is ambiguous.
"""

import json

with open("narrative-craft/evals/trigger_eval.json", "r") as f:
    evals = json.load(f)

# Skill description (abbreviated for analysis)
description = """创业叙事构建与优化引擎。帮助 VC-backed 创业者把模糊的产品方向打磨成性感宏伟的融资叙事，
或诊断已有叙事的问题并给出改进方案。结合实时市场热点、近期融资案例和资本周期判断，
让创业者的资产包装更具投资吸引力。
触发词：创业叙事、融资故事、pitch deck 叙事、怎么讲故事给投资人、创业方向包装、
narrative building、startup positioning、VC pitch story、融资定位..."""

# Analyze each query's ambiguity level
print("EDGE CASE ANALYSIS")
print("=" * 80)
print()
print("Rating: 1=clearly correct, 2=probably correct, 3=ambiguous/risky")
print()

edge_cases = []

for ev in evals:
    q = ev["query"]
    should = ev["should_trigger"]
    
    # Ambiguity scoring heuristics
    ambiguity = 1  # default: clearly correct
    risk_notes = []
    
    if should:
        # For should-trigger queries: check if they're clear enough
        # Query 5: restaurant inventory tool - borderline VC
        if ev["id"] == 5:
            ambiguity = 3
            risk_notes.append("用户说'融资'但方向可能不适合VC，模型可能认为这是一般创业咨询而非叙事构建")
        # Query 9: narrative choice between robotics/AI/supply chain
        if ev["id"] == 9:
            ambiguity = 2
            risk_notes.append("核心问题是'哪个叙事最有资本流动性'，与叙事构建强相关，但表面上像赛道选择")
    else:
        # For should-not-trigger queries: check if they might accidentally trigger
        # Query 16: "什么赛道比较火" - could be misread as narrative intent
        if ev["id"] == 16:
            ambiguity = 3
            risk_notes.append("'创业'+'赛道'可能误触发，但用户没有叙事构建意图，只是探索方向")
        # Query 18: "叙事框架" for internal review
        if ev["id"] == 18:
            ambiguity = 3
            risk_notes.append("包含'叙事框架'+'story'关键词，但是给CEO的年终复盘不是投资人pitch")
        # Query 19: "融资" + "创业机会" discussion
        if ev["id"] == 19:
            ambiguity = 2
            risk_notes.append("'融资'+'创业'关键词，但是泛泛讨论行业观点而非叙事构建")
        # Query 12: VC process knowledge
        if ev["id"] == 12:
            ambiguity = 2
            risk_notes.append("'VC'关键词，但是投资流程科普而非叙事构建")
        # Query 10: 创业计划书
        if ev["id"] == 10:
            ambiguity = 2
            risk_notes.append("'创业'关键词，但是计划书而非叙事包装，且是宠物社交APP（现金流生意）")

    if ambiguity >= 2:
        edge_cases.append({
            "id": ev["id"],
            "query": q[:80] + "..." if len(q) > 80 else q,
            "should_trigger": should,
            "ambiguity": ambiguity,
            "risk": risk_notes
        })

for ec in sorted(edge_cases, key=lambda x: -x["ambiguity"]):
    level = {1: "🟢", 2: "🟡", 3: "🔴"}[ec["ambiguity"]]
    trigger_label = "SHOULD trigger" if ec["should_trigger"] else "should NOT trigger"
    print(f"{level} #{ec['id']} ({trigger_label}) — Ambiguity: {ec['ambiguity']}/3")
    print(f"   Query: {ec['query']}")
    for note in ec["risk"]:
        print(f"   ⚠️  {note}")
    print()

print("=" * 80)
print(f"Total edge cases: {len(edge_cases)} / {len(evals)}")
print(f"  High risk (3): {sum(1 for e in edge_cases if e['ambiguity'] == 3)}")
print(f"  Medium risk (2): {sum(1 for e in edge_cases if e['ambiguity'] == 2)}")
print()
print("RECOMMENDATIONS:")
print()

# Print recommendations for description improvement
high_risk = [e for e in edge_cases if e["ambiguity"] == 3]
if high_risk:
    print("High-risk cases suggest description improvements:")
    for ec in high_risk:
        if ec["should_trigger"]:
            print(f"  #{ec['id']}: Consider adding explicit trigger for '{ec['risk'][0][:60]}'")
        else:
            print(f"  #{ec['id']}: Consider adding exclusion for '{ec['risk'][0][:60]}'")
