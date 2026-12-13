"""Unified, reproducible experiment protocol for the Quoridor AI project.

Run from the project root (the folder that contains Game/, AI/, main.py):

    python experiment.py --mode all
    python experiment.py --mode search  --depths 1,2 --repeats 3
    python experiment.py --mode matches --games 5
    python experiment.py --mode all --depths 1,2,3 --allow-slow

Outputs (written to ./results by default):
    search_metrics.csv / .json   time, nodes, pruning, score, best action
    match_results.csv  / .json   per-game winner, length, seed
    summary.json                 aggregate tables used by the report plots
    metadata.json                seed, config, instance definitions

Why this file exists
--------------------
The four scripts in Experiments/ were kept as legacy demos: they only used
the empty board, had no fixed seed, printed instead of saving results, and
one of them ran depth 3 on a 131-action board (impractical). This protocol
replaces them as the single source of truth for every number in the report:
fixed seed, 6 varied test instances, H1 and H2 measured separately, both
search algorithms, per-run timing, node/pruning counters, saved raw data.

Depth 3 is deliberately NOT part of the default configuration: on a board
where wall placements are legal (131 root actions) a single minimax depth-3
run takes minutes. Depth 3 is only run on late-game instances with no walls
left (3-5 legal actions), unless --allow-slow is given explicitly.
"""

import argparse
import csv
import json
import random
import sys
from pathlib import Path
from statistics import mean
from time import perf_counter

# Allow running this file from any working directory.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Game.GameState import GameState                      # noqa: E402
from Game.pathfinding import shortest_path                # noqa: E402
from AI.minimax import minimax                            # noqa: E402
from AI.alpha_beta import alpha_beta                      # noqa: E402
from AI.AIAgent import AIAgent                            # noqa: E402

DEFAULT_SEED = 20261212

# ---------------------------------------------------------------------------
# Test instances: one initial board (where wall placements are generated) plus
# five deterministic late-game boards (different pawn races, wall layouts and
# remaining-wall budgets). Every instance is checked for legal walls and for
# a path to the goal for BOTH players before it is used.
# ---------------------------------------------------------------------------
INSTANCES = [
    {
        "id": "I1", "name": "Empty board (baseline, wall placements legal)",
        "walls": [], "p1": (0, 4), "p2": (8, 4), "walls_left": (10, 10),
    },
    {
        "id": "I2", "name": "Two central barriers, late game",
        "walls": [((3, 3), 'h'), ((5, 5), 'v')],
        "p1": (0, 4), "p2": (8, 4), "walls_left": (0, 0),
    },
    {
        "id": "I3", "name": "Side race with scattered walls",
        "walls": [((2, 2), 'h'), ((4, 4), 'h'), ((6, 2), 'v')],
        "p1": (3, 1), "p2": (7, 7), "walls_left": (0, 0),
    },
    {
        "id": "I4", "name": "Asymmetric race, player 1 ahead",
        "walls": [((3, 4), 'h'), ((4, 1), 'v')],
        "p1": (4, 2), "p2": (7, 6), "walls_left": (0, 0),
    },
    {
        "id": "I5", "name": "Immediate win threat for player 1",
        "walls": [((6, 4), 'h'), ((2, 5), 'v')],
        "p1": (7, 4), "p2": (2, 4), "walls_left": (0, 0),
    },
    {
        "id": "I6", "name": "Dense endgame, five walls on board",
        "walls": [((1, 1), 'h'), ((1, 5), 'v'), ((3, 3), 'h'),
                  ((5, 6), 'v'), ((6, 2), 'h')],
        "p1": (2, 3), "p2": (6, 5), "walls_left": (0, 0),
    },
]

MATCHUPS = [
    ("h1_vs_greedy", "h1", "greedy"),
    ("h2_vs_greedy", "h2", "greedy"),
    ("h1_vs_h2", "h1", "h2"),
    ("h1_vs_random", "h1", "random"),
]

SEARCH_COLUMNS = [
    "seed", "instance_id", "instance_name", "heuristic", "algorithm",
    "depth", "repeat", "legal_actions", "time_ms", "nodes", "pruned_nodes",
    "score", "best_action",
]
MATCH_COLUMNS = [
    "seed", "instance_id", "matchup", "game", "ai_heuristic", "opponent",
    "ai_is_player1", "winner_side", "turns", "max_turns", "ai_depth",
]


def build_state(instance):
    """Recreate one deterministic test instance as a GameState."""
    state = GameState()
    for position, orientation in instance["walls"]:
        if not state.board.is_wall_legal(position, orientation):
            raise ValueError(f"Illegal wall in {instance['id']}: {position, orientation}")
        state.board.add_wall(position, orientation)

    state.player1.position = instance["p1"]
    state.player2.position = instance["p2"]
    state.player1.number_of_walls, state.player2.number_of_walls = instance["walls_left"]

    # A valid instance must leave both players a path (no-trapping rule).
    for player in (state.player1, state.player2):
        if shortest_path(state.board, player.get_position(), player.goal_row) is None:
            raise ValueError(f"No path for a player in {instance['id']}")
    return state


def root_search(state, algorithm, depth, heuristic):
    """Choose the best root action and measure the whole search.

    Mirrors AIAgent.get_best_action but works for BOTH algorithms, so the
    comparison includes the chosen move, not only the returned score.
    """
    stats = {"nodes": 0, "pruned": 0}
    best_action, best_score = None, float("-inf")
    alpha = float("-inf")
    actions = state.get_legal_actions()

    start = perf_counter()
    for action in actions:
        clone = state.clone()
        if not clone.apply_action(action):
            continue
        if algorithm is alpha_beta:
            score = alpha_beta(clone, depth - 1, True, False,
                               alpha=alpha, heuristic=heuristic, stats=stats)
        else:
            score = minimax(clone, depth - 1, True, False,
                            heuristic, stats)
        if score > best_score:
            best_score, best_action = score, action
        alpha = max(alpha, best_score)
    elapsed_ms = (perf_counter() - start) * 1000.0

    return {
        "legal_actions": len(actions),
        "time_ms": round(elapsed_ms, 3),
        "nodes": stats["nodes"],
        "pruned_nodes": stats["pruned"],
        "score": best_score,
        "best_action": repr(best_action),
    }


def run_search(args, out_dir):
    rows = []
    depths = [int(d) for d in args.depths.split(",") if d.strip()]
    algorithms = [("minimax", minimax), ("alpha_beta", alpha_beta)]

    for instance in INSTANCES:
        for depth in depths:
            # Depth >= 3 on a wall-generating board is intentionally skipped.
            if depth >= 3 and instance["walls_left"][0] > 0 and not args.allow_slow:
                print(f"  SKIP {instance['id']} depth {depth}: wall-generating board "
                      f"(use --allow-slow, expect minutes per run)")
                continue
            state = build_state(instance)
            for heuristic in ("h1", "h2"):
                for algo_name, algo in algorithms:
                    for repeat in range(1, args.repeats + 1):
                        result = root_search(state, algo, depth, heuristic)
                        rows.append({
                            "seed": args.seed,
                            "instance_id": instance["id"],
                            "instance_name": instance["name"],
                            "heuristic": heuristic,
                            "algorithm": algo_name,
                            "depth": depth,
                            "repeat": repeat,
                            **result,
                        })
                        print(f"  {instance['id']} d{depth} {heuristic} "
                              f"{algo_name:10s} r{repeat}: "
                              f"{result['time_ms']:8.2f} ms | "
                              f"nodes={result['nodes']:6d} "
                              f"pruned={result['pruned_nodes']:5d} "
                              f"score={result['score']}")

    write_csv(out_dir / "search_metrics.csv", SEARCH_COLUMNS, rows)
    write_json(out_dir / "search_metrics.json", rows)
    return rows


def greedy_action(state, is_player1, rng):
    best_score, ties = float("-inf"), []
    for action in state.get_legal_actions():
        clone = state.clone()
        if not clone.apply_action(action):
            continue
        score = clone.evaluate(is_player1, "h1")
        if score > best_score:
            best_score, ties = score, [action]
        elif score == best_score:
            ties.append(action)
    return rng.choice(ties) if ties else None


def random_action(state, rng):
    actions = state.get_legal_actions()
    return rng.choice(actions) if actions else None


def ai_action(state, heuristic, depth):
    is_player1 = state.current_player == state.player1
    return AIAgent(state, depth, heuristic, progress_weight=0.0).get_best_action(is_player1)


def play_match(instance, matchup, game_index, args):
    """Play one full game; return its raw result row."""
    name, h_ai, opponent = matchup
    # A fresh, reproducible RNG per game (independent of execution order).
    rng = random.Random(args.seed + 1000 * INSTANCES.index(instance)
                        + 100 * MATCHUPS.index(matchup) + game_index)
    state = build_state(instance)
    ai_is_player1 = (game_index % 2 == 0)
    ai_player = state.player1 if ai_is_player1 else state.player2

    # Alternate the starting player as well, so neither side always starts.
    if game_index % 2 == 1:
        state.current_player, state.next_player = state.player2, state.player1

    turns = 0
    while state.winner is None and turns < args.max_turns:
        if state.current_player == ai_player:
            action = ai_action(state, h_ai, args.ai_depth)
        elif opponent == "greedy":
            action = greedy_action(state, ai_is_player1, rng)
        elif opponent == "random":
            action = random_action(state, rng)
        else:  # opponent is the second AI heuristic
            action = ai_action(state, opponent, args.ai_depth)
        if action is None:
            break
        if not state.apply_action(action):
            raise RuntimeError(f"Invalid action in {name}: {action}")
        turns += 1

    if state.winner == ai_player:
        winner = "ai"
    elif state.winner is None:
        winner = "draw"
    else:
        winner = "opponent"

    return {
        "seed": args.seed,
        "instance_id": instance["id"],
        "matchup": name,
        "game": game_index + 1,
        "ai_heuristic": h_ai,
        "opponent": opponent,
        "ai_is_player1": ai_is_player1,
        "winner_side": winner,
        "turns": turns,
        "max_turns": args.max_turns,
        "ai_depth": args.ai_depth,
    }


def run_matches(args, out_dir):
    rows = []
    for matchup in MATCHUPS:
        for instance in INSTANCES:
            for game_index in range(args.games):
                row = play_match(instance, matchup, game_index, args)
                rows.append(row)
        wins = sum(r["winner_side"] == "ai" for r in rows if r["matchup"] == matchup[0])
        draws = sum(r["winner_side"] == "draw" for r in rows if r["matchup"] == matchup[0])
        total = sum(r["matchup"] == matchup[0] for r in rows)
        print(f"  {matchup[0]:14s}: AI wins {wins}/{total} "
              f"({100 * wins / total:.1f}%), draws {draws}")

    write_csv(out_dir / "match_results.csv", MATCH_COLUMNS, rows)
    write_json(out_dir / "match_results.json", rows)
    return rows


def build_summary(search_rows, match_rows, args):
    """Aggregate numbers that feed the report tables and plots."""
    summary = {"config": vars(args), "search_by_algorithm": {},
               "minimax_vs_alpha_beta": [], "heuristics": {}, "win_rates": {}}

    for algo in ("minimax", "alpha_beta"):
        subset = [r for r in search_rows if r["algorithm"] == algo]
        if subset:
            summary["search_by_algorithm"][algo] = {
                "runs": len(subset),
                "mean_time_ms": round(mean(r["time_ms"] for r in subset), 3),
                "mean_nodes": round(mean(r["nodes"] for r in subset), 1),
                "total_pruned": sum(r["pruned_nodes"] for r in subset),
            }

    for instance in INSTANCES:
        for heuristic in ("h1", "h2"):
            for depth in sorted({r["depth"] for r in search_rows}):
                mm = [r for r in search_rows if r["instance_id"] == instance["id"]
                      and r["heuristic"] == heuristic and r["depth"] == depth
                      and r["algorithm"] == "minimax"]
                ab = [r for r in search_rows if r["instance_id"] == instance["id"]
                      and r["heuristic"] == heuristic and r["depth"] == depth
                      and r["algorithm"] == "alpha_beta"]
                if not mm or not ab:
                    continue
                t_mm, t_ab = mean(r["time_ms"] for r in mm), mean(r["time_ms"] for r in ab)
                n_mm, n_ab = mean(r["nodes"] for r in mm), mean(r["nodes"] for r in ab)
                summary["minimax_vs_alpha_beta"].append({
                    "instance_id": instance["id"], "heuristic": heuristic,
                    "depth": depth,
                    "minimax_time_ms": round(t_mm, 3),
                    "alpha_beta_time_ms": round(t_ab, 3),
                    "speedup": round(t_mm / t_ab, 2) if t_ab else None,
                    "minimax_nodes": n_mm, "alpha_beta_nodes": n_ab,
                    "node_reduction_pct": round(100 * (n_mm - n_ab) / n_mm, 1) if n_mm else None,
                    "scores_match": all(a["score"] == b["score"]
                                        for a, b in zip(mm, ab)),
                    "same_best_action": all(a["best_action"] == b["best_action"]
                                            for a, b in zip(mm, ab)),
                })

    # H1 and H2 are reported separately, never mixed in one figure.
    for heuristic in ("h1", "h2"):
        subset = [r for r in search_rows if r["heuristic"] == heuristic]
        if subset:
            # Terminal win scores (100000 + depth) are not comparable with
            # heuristic scores, so they are excluded from this average.
            finite = [r["score"] for r in subset
                      if r["score"] not in (float("inf"), float("-inf"))
                      and abs(r["score"]) < 1000]
            summary["heuristics"][heuristic] = {
                "runs": len(subset),
                "mean_time_ms": round(mean(r["time_ms"] for r in subset), 3),
                "mean_score": round(mean(finite), 3) if finite else None,
            }

    for name, _, _ in MATCHUPS:
        subset = [r for r in match_rows if r["matchup"] == name]
        if subset:
            wins = sum(r["winner_side"] == "ai" for r in subset)
            losses = sum(r["winner_side"] == "opponent" for r in subset)
            draws = sum(r["winner_side"] == "draw" for r in subset)
            summary["win_rates"][name] = {
                "games": len(subset), "ai_wins": wins, "losses": losses,
                "draws": draws,
                "win_rate_pct": round(100 * wins / len(subset), 1),
                "mean_game_length": round(mean(r["turns"] for r in subset), 1),
            }
    return summary


def write_csv(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({c: row.get(c, "") for c in columns})


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=("search", "matches", "all"), default="all")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--depths", default="1,2", help="comma-separated search depths")
    parser.add_argument("--repeats", type=int, default=1, help="repetitions per configuration")
    parser.add_argument("--games", type=int, default=2, help="games per instance per matchup")
    parser.add_argument("--ai-depth", type=int, default=1, help="search depth used in matches")
    parser.add_argument("--max-turns", type=int, default=60)
    parser.add_argument("--allow-slow", action="store_true",
                        help="allow depth >= 3 on wall-generating boards (minutes)")
    parser.add_argument("--out", default="results")
    args = parser.parse_args(argv)

    random.seed(args.seed)
    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Quoridor experiment protocol | seed={args.seed} | mode={args.mode}")
    print(f"instances={len(INSTANCES)} | depths={args.depths} | "
          f"repeats={args.repeats} | games={args.games} | output={out_dir}\n")

    search_rows, match_rows = [], []
    if args.mode in ("search", "all"):
        print("[1] Search metrics (time / nodes / pruning / chosen move)")
        search_rows = run_search(args, out_dir)
    if args.mode in ("matches", "all"):
        print("\n[2] Match results (win rate, H1 vs H2 separately)")
        match_rows = run_matches(args, out_dir)

    summary = build_summary(search_rows, match_rows, args)
    write_json(out_dir / "summary.json", summary)
    write_json(out_dir / "metadata.json", {
        "seed": args.seed,
        "config": vars(args),
        "instances": INSTANCES,
        "matchups": [m[0] for m in MATCHUPS],
        "note": "Generated by experiment.py - the single source of truth "
                "for all tables and plots in the project report.",
    })

    print("\nSaved: search_metrics.csv/json, match_results.csv/json, "
          "summary.json, metadata.json")
    print("Done.")
    return summary


if __name__ == "__main__":
    main()
