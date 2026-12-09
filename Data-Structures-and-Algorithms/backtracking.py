"""
StyleRent - Backtracking Algorithm: Wedding Party Wardrobe Planner
==================================================================
Selects exactly K outfits for a group/wedding party without exceeding
a total budget, maximizing the total daily rate using state-space search
with feasibility and optimality pruning.
"""

from dataset import get_sample_clothing_items
from math import comb
from itertools import combinations


def filter_candidates(all_items, category="Any", gender="Any", size="Any", only_available=True):
    """Filter clothing catalogue by category, gender, size, and availability."""
    pool = []
    for item in all_items:
        if only_available and item.status != "Available":
            continue
        if category != "Any" and item.category != category:
            continue
        if gender != "Any" and item.gender != gender:
            continue
        if size != "Any" and item.size != size:
            continue
        pool.append(item)
    return pool


def plan_wardrobe(candidates, k, budget, days=1, top_n=3, trace_limit=25, max_nodes=400000):
    """
    Backtracking with State-Space Search & Pruning.

    Returns:
      solutions : list of top_n selections [(total_daily_rate, [items])], best first
      nodes     : number of recursive states explored
      pruned    : count of pruned branches
      brute     : combinations brute-force would check (n choose k)
      trace     : sequence of decision trace logs
      pool_size : number of filtered candidate garments
      daily_budget : calculated per-day budget
    """
    daily_budget = budget / days
    # Sort descending by daily_rate so greedy choices appear early and bound estimates are tight
    items = sorted(candidates, key=lambda x: x.daily_rate, reverse=True)
    n = len(items)

    empty = {
        "solutions": [],
        "nodes": 0,
        "pruned": 0,
        "brute": 0,
        "trace": [],
        "pool_size": n,
        "daily_budget": daily_budget,
        "truncated": False
    }

    if k <= 0 or n < k:
        return empty

    prefix = [0]
    for it in items:
        prefix.append(prefix[-1] + it.daily_rate)

    stats = {"nodes": 0, "pruned": 0}
    best = []
    trace = []

    def log(msg):
        if len(trace) < trace_limit:
            trace.append(msg)

    def cutoff():
        return best[-1][0] if len(best) == top_n else -1

    def backtrack(i, chosen, total):
        if stats["nodes"] >= max_nodes:
            return
        stats["nodes"] += 1
        need = k - len(chosen)

        # GOAL: Found complete selection of K outfits
        if need == 0:
            best.append((total, list(chosen)))
            best.sort(key=lambda t: -t[0])
            del best[top_n:]
            log(f"✔ Complete set {[c.item_id for c in chosen]} = ₹{total}/day")
            return

        # Prune if remaining items cannot satisfy K
        if n - i < need:
            stats["pruned"] += 1
            return

        # PRUNE 1 (Feasibility): Even cheapest remaining items exceed daily budget
        if total + (prefix[n] - prefix[n - need]) > daily_budget:
            stats["pruned"] += 1
            log(f"✘ Prune at #{items[i].item_id}: cheapest completion exceeds budget")
            return

        # PRUNE 2 (Optimality): Even highest rate items cannot beat cutoff
        optimistic = total + (prefix[i + need] - prefix[i])
        if optimistic <= cutoff():
            stats["pruned"] += 1
            log(f"✘ Prune at #{items[i].item_id}: best possible ₹{optimistic} ≤ current best")
            return

        item = items[i]

        # CHOICE 1: Include item if within budget
        if total + item.daily_rate <= daily_budget:
            chosen.append(item)
            log(f"→ Include #{item.item_id} ({item.name}, ₹{item.daily_rate}) total=₹{total + item.daily_rate}")
            backtrack(i + 1, chosen, total + item.daily_rate)
            chosen.pop()  # BACKTRACK (undo choice)
            log(f"← Undo #{item.item_id}")

        # CHOICE 2: Skip item
        backtrack(i + 1, chosen, total)

    backtrack(0, [], 0)

    return {
        "solutions": list(best),
        "nodes": stats["nodes"],
        "pruned": stats["pruned"],
        "brute": comb(n, k),
        "trace": trace,
        "pool_size": n,
        "daily_budget": daily_budget,
        "truncated": stats["nodes"] >= max_nodes,
    }


def brute_force_best_total(candidates, k, budget, days=1):
    """Brute force reference implementation to verify backtracking correctness."""
    daily_budget = budget / days
    best_total = -1
    for combo in combinations(candidates, k):
        total = sum(c.daily_rate for c in combo)
        if total <= daily_budget and total > best_total:
            best_total = total
    return best_total


# ==================================================
# STYLERENT - INTERACTIVE BACKTRACKING DEMO
# ==================================================

def prompt_choice(prompt_text, options, default_idx=1):
    print(f"\n{prompt_text}")
    for idx, opt in enumerate(options, 1):
        suffix = " (Default)" if idx == default_idx else ""
        print(f"  {idx}. {opt}{suffix}")
    while True:
        raw = input(f"Select option [1-{len(options)}] (Enter for {options[default_idx - 1]}): ").strip()
        if not raw:
            return options[default_idx - 1]
        if raw.isdigit():
            val = int(raw)
            if 1 <= val <= len(options):
                return options[val - 1]
        print(f"Invalid selection. Please enter a number between 1 and {len(options)}.")


def prompt_int(prompt_text, default_val, min_val=1, max_val=1000000):
    while True:
        raw = input(f"{prompt_text} (Default: {default_val:,}): ").strip()
        if not raw:
            return default_val
        try:
            val = int(raw.replace(",", "").replace("₹", ""))
            if min_val <= val <= max_val:
                return val
            print(f"Value must be between {min_val:,} and {max_val:,}.")
        except ValueError:
            print("Please enter a valid integer number.")


if __name__ == "__main__":
    clothes = get_sample_clothing_items()

    print("\n============================================================")
    print("   STYLERENT - WARDROBE PLANNER (BACKTRACKING ALGORITHM)    ")
    print("============================================================")

    # 1. Interactive Inputs with Options
    category = prompt_choice("Choose Category:", ["Any", "Ethnic", "Formal"], default_idx=2)
    gender = prompt_choice("Choose Gender:", ["Any", "Male", "Female"], default_idx=2)
    k = prompt_int("\nOutfits Needed (K)", default_val=4, min_val=1, max_val=10)
    days = prompt_int("Rental Days (D)", default_val=1, min_val=1, max_val=30)
    budget = prompt_int("Total Budget (₹)", default_val=16000, min_val=500, max_val=500000)

    print("\n" + "=" * 60)
    print("SCENARIO REQUIREMENTS")
    print("=" * 60)
    print(f"- Category: {category}")
    print(f"- Gender: {gender}")
    print(f"- Outfits Needed (K): {k}")
    print(f"- Rental Days (D): {days} day(s)")
    print(f"- Total Budget: ₹{budget:,} (Max daily budget: ₹{budget / days:,.0f}/day)")

    # 2. Filter available matching candidates
    candidates = filter_candidates(clothes, category=category, gender=gender)
    print(f"- Available Matching Candidates in Catalogue: {len(candidates)}")

    if len(candidates) < k:
        print(f"\n⚠️  Not enough available matching items ({len(candidates)}) to satisfy requirement of {k} outfits.")
        print("    Try selecting 'Any' for Category or Gender, or reducing K.")
    else:
        # Show all available candidate outfits
        print("\nAvailable Matching Outfits:")
        for it in sorted(candidates, key=lambda x: -x.daily_rate):
            print(f"  • [ID {it.item_id}] {it.name:<32} ({it.size}) - ₹{it.daily_rate:,}/day [{it.status}]")

        # 3. Run Backtracking algorithm
        result = plan_wardrobe(candidates, k=k, budget=budget, days=days, top_n=3)

        print("\n" + "-" * 60)
        print("SEARCH & PRUNING EFFICIENCY")
        print("-" * 60)
        print(f"Brute-Force Combinations (C({len(candidates)}, {k})): {result['brute']:,}")
        print(f"Backtracking Recursive States Explored: {result['nodes']:,}")
        print(f"Pruned Subtrees / Dead Ends Avoided:    {result['pruned']:,}")

        print("\n" + "-" * 60)
        print("OPTIMAL WARDROBE SOLUTIONS FOUND")
        print("-" * 60)
        if not result["solutions"]:
            print(f"❌ No valid wardrobe combination of {k} outfits fits ₹{budget:,} for {days} day(s).")
            print("   Try increasing the budget or reducing K.")
        else:
            for idx, (daily_rate, items) in enumerate(result["solutions"], 1):
                total_cost = daily_rate * days
                budget_used_pct = (total_cost / budget) * 100
                remaining = budget - total_cost
                print(f"\nOption #{idx} - Daily Rate: ₹{daily_rate:,}/day | Total Cost: ₹{total_cost:,} for {days} day(s) (Budget Used: {budget_used_pct:.1f}%, Remaining: ₹{remaining:,}):")
                for it in items:
                    print(f"  • [ID {it.item_id}] {it.name:<32} ({it.size}) - ₹{it.daily_rate:,}/day")



