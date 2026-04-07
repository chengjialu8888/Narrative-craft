#!/usr/bin/env python3
"""
Trigger evaluation for narrative-craft skill.
Simulates whether each query would trigger the skill based on description matching.
Uses keyword/intent analysis as a proxy for LLM-based triggering.
"""

import json
import re

# Load eval set
with open("narrative-craft/evals/trigger_eval.json", "r") as f:
    evals = json.load(f)

# Skill description keywords and intent patterns
# Primary triggers (strong signal)
PRIMARY_TRIGGERS = [
    r"创业叙事", r"融资故事", r"pitch\s*deck\s*叙事", r"讲故事给投资人",
    r"创业方向包装", r"narrative\s*building", r"startup\s*positioning",
    r"vc\s*pitch", r"融资定位", r"跟投资人讲", r"investor\s*narrative",
    r"方向怎么包装", r"怎么包装这个方向", r"叙事.*升级", r"叙事.*问题",
    r"story.*打磨", r"故事.*怎么讲", r"narrative.*sexy",
    r"定位.*比较好", r"怎么定位",
]

# Intent patterns (contextual - need VC/fundraising context)
INTENT_PATTERNS = [
    # "怎么跟投资人讲" pattern
    (r"(投资人|VC|基金|融资|seed|pre-seed|series|demo\s*day|YC)", 
     r"(讲|说|包装|定位|故事|叙事|story|narrative|pitch|怎么.*讲)"),
    # "叙事不够好" pattern  
    (r"(叙事|narrative|story|故事|定位|positioning)",
     r"(问题|升级|不够|太平|打磨|改|优化|诊断|sexy|想象空间)"),
    # "学叙事方法论" pattern
    (r"(创业|startup)",
     r"(讲故事|叙事|怎么讲|narrative|方法论.*叙事|叙事.*方法论)"),
    # "资本流动性" pattern for narrative choice
    (r"(叙事|narrative|story|故事)",
     r"(资本.*流动性|流动性.*窗口|哪个.*讲|选哪个)"),
]

# Anti-patterns (should NOT trigger even with keyword overlap)
ANTI_PATTERNS = [
    r"创业计划书",     # business plan ≠ narrative
    r"竞品分析",       # competitive analysis
    r"投资流程",       # VC process knowledge
    r"趋势.*文章",     # article writing
    r"技术分享",       # tech talk
    r"帮我算",         # calculation
    r"翻译",           # translation
    r"年终复盘",       # internal review (not investor narrative)
    r"token.*经济模型", # tokenomics design
    r"还有.*机会吗",   # general discussion
    r"什么赛道.*火",   # track selection without narrative intent
    r"画.*图",         # visualization
]

def should_trigger(query: str) :
    """Determine if query should trigger the skill. Returns (decision, reason)."""
    q = query.lower()
    
    # Check anti-patterns first
    for pattern in ANTI_PATTERNS:
        if re.search(pattern, query):
            return False, f"Anti-pattern matched: {pattern}"
    
    # Check primary triggers
    for pattern in PRIMARY_TRIGGERS:
        if re.search(pattern, query, re.IGNORECASE):
            return True, f"Primary trigger: {pattern}"
    
    # Check intent patterns (need both parts to match)
    for ctx_pattern, action_pattern in INTENT_PATTERNS:
        ctx_match = re.search(ctx_pattern, query, re.IGNORECASE)
        action_match = re.search(action_pattern, query, re.IGNORECASE)
        if ctx_match and action_match:
            return True, f"Intent match: [{ctx_pattern}] + [{action_pattern}]"
    
    return False, "No trigger pattern matched"

# Run evaluation
results = []
correct = 0
total = len(evals)

print("=" * 80)
print("NARRATIVE-CRAFT TRIGGER EVALUATION")
print("=" * 80)
print()

for ev in evals:
    predicted, reason = should_trigger(ev["query"])
    expected = ev["should_trigger"]
    is_correct = predicted == expected
    if is_correct:
        correct += 1
    
    status = "✅" if is_correct else "❌"
    results.append({
        "id": ev["id"],
        "expected": expected,
        "predicted": predicted,
        "correct": is_correct,
        "reason": reason
    })
    
    # Only show details for failures
    if not is_correct:
        print(f"{status} #{ev['id']}: Expected={expected}, Got={predicted}")
        print(f"   Query: {ev['query'][:80]}...")
        print(f"   Reason: {reason}")
        print()

print("-" * 80)
print(f"ACCURACY: {correct}/{total} = {correct/total*100:.1f}%")
print()

# Breakdown
tp = sum(1 for r in results if r["expected"] and r["predicted"])
fp = sum(1 for r in results if not r["expected"] and r["predicted"])
fn = sum(1 for r in results if r["expected"] and not r["predicted"])
tn = sum(1 for r in results if not r["expected"] and not r["predicted"])

print(f"True Positives:  {tp}  (correctly triggered)")
print(f"True Negatives:  {tn}  (correctly ignored)")
print(f"False Positives: {fp}  (incorrectly triggered)")
print(f"False Negatives: {fn}  (missed trigger)")
print()

if fp > 0 or fn > 0:
    print("FAILURES:")
    for r in results:
        if not r["correct"]:
            ev = next(e for e in evals if e["id"] == r["id"])
            label = "FALSE POSITIVE" if r["predicted"] else "FALSE NEGATIVE"
            print(f"  #{r['id']} [{label}]: {ev['query'][:100]}")
            print(f"    Reason: {r['reason']}")

# Precision and Recall
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

print()
print(f"Precision: {precision:.2%}")
print(f"Recall:    {recall:.2%}")
print(f"F1 Score:  {f1:.2%}")

# Save results
with open("narrative-craft-workspace/trigger_eval_results.json", "w") as f:
    json.dump({
        "accuracy": correct / total,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "confusion_matrix": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "results": results
    }, f, indent=2, ensure_ascii=False)

print()
print("Results saved to narrative-craft-workspace/trigger_eval_results.json")
