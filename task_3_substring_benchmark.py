# task_3_substring_benchmark.py
from __future__ import annotations

import argparse
import timeit
from pathlib import Path
from typing import Callable, Dict, List, Tuple, Optional


# ---------- KMP ----------
def kmp_prefix(pattern: str) -> List[int]:
    pi = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j > 0 and pattern[i] != pattern[j]:
            j = pi[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
            pi[i] = j
    return pi


def kmp_search(text: str, pattern: str) -> int:
    if pattern == "":
        return 0
    pi = kmp_prefix(pattern)
    j = 0
    for i in range(len(text)):
        while j > 0 and text[i] != pattern[j]:
            j = pi[j - 1]
        if text[i] == pattern[j]:
            j += 1
            if j == len(pattern):
                return i - j + 1
    return -1


# ---------- Rabin-Karp ----------
def rabin_karp_search(text: str, pattern: str, base: int = 256, mod: int = 1_000_000_007) -> int:
    if pattern == "":
        return 0
    m = len(pattern)
    n = len(text)
    if m > n:
        return -1

    h = pow(base, m - 1, mod)
    p_hash = 0
    t_hash = 0

    for i in range(m):
        p_hash = (p_hash * base + ord(pattern[i])) % mod
        t_hash = (t_hash * base + ord(text[i])) % mod

    for i in range(n - m + 1):
        if p_hash == t_hash:
            if text[i : i + m] == pattern:
                return i
        if i < n - m:
            t_hash = (t_hash - ord(text[i]) * h) % mod
            t_hash = (t_hash * base + ord(text[i + m])) % mod
            t_hash %= mod

    return -1


# ---------- Boyer-Moore (bad character rule) ----------
def bm_bad_char_table(pattern: str) -> Dict[str, int]:
    table: Dict[str, int] = {}
    for i, ch in enumerate(pattern):
        table[ch] = i
    return table


def boyer_moore_search(text: str, pattern: str) -> int:
    if pattern == "":
        return 0
    m = len(pattern)
    n = len(text)
    if m > n:
        return -1

    bad = bm_bad_char_table(pattern)
    shift = 0

    while shift <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[shift + j]:
            j -= 1

        if j < 0:
            return shift

        last = bad.get(text[shift + j], -1)
        shift += max(1, j - last)

    return -1


# ---------- Benchmark ----------
AlgoFn = Callable[[str, str], int]


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def pick_existing_substring(text: str, length: int = 20) -> str:
    # take a slice from the middle to guarantee it exists
    if len(text) < length + 1:
        return text
    start = len(text) // 2
    return text[start : start + length]


def measure(fn: AlgoFn, text: str, pattern: str, number: int, repeat: int) -> float:
    timer = timeit.Timer("fn(text, pattern)", globals={"fn": fn, "text": text, "pattern": pattern})
    times = timer.repeat(repeat=repeat, number=number)
    return min(times) / number


def benchmark_on_text(
    text: str,
    existing: str,
    missing: str,
    number: int,
    repeat: int,
) -> Dict[str, Dict[str, float]]:
    algos: Dict[str, AlgoFn] = {
        "boyer_moore": boyer_moore_search,
        "kmp": kmp_search,
        "rabin_karp": rabin_karp_search,
    }

    # sanity check
    for name, fn in algos.items():
        if fn(text, existing) == -1:
            raise AssertionError(f"{name} did not find existing substring")
        # missing might accidentally appear; we allow but warn outside

    results: Dict[str, Dict[str, float]] = {"existing": {}, "missing": {}}

    for name, fn in algos.items():
        results["existing"][name] = measure(fn, text, existing, number, repeat)
        results["missing"][name] = measure(fn, text, missing, number, repeat)

    return results


def to_markdown(
    res1: Dict[str, Dict[str, float]],
    res2: Dict[str, Dict[str, float]],
    file1: str,
    file2: str,
    existing1: str,
    missing1: str,
    existing2: str,
    missing2: str,
) -> str:
    def table(title: str, data: Dict[str, float]) -> str:
        lines = [f"### {title}\n\n", "| algorithm | time (s) |\n|---|---:|\n"]
        for k, v in sorted(data.items(), key=lambda x: x[1]):
            lines.append(f"| {k} | {v:.6f} |\n")
        lines.append("\n")
        return "".join(lines)

    md: List[str] = []
    md.append("# Substring search benchmark (Boyer–Moore vs KMP vs Rabin–Karp)\n\n")

    md.append("## Test setup\n")
    md.append(f"- Text 1: `{file1}`\n")
    md.append(f"- Existing substring (text1): `{existing1}`\n")
    md.append(f"- Missing substring (text1): `{missing1}`\n\n")
    md.append(f"- Text 2: `{file2}`\n")
    md.append(f"- Existing substring (text2): `{existing2}`\n")
    md.append(f"- Missing substring (text2): `{missing2}`\n\n")

    md.append("## Results: Text 1\n\n")
    md.append(table("Existing substring", res1["existing"]))
    md.append(table("Missing substring", res1["missing"]))

    md.append("## Results: Text 2\n\n")
    md.append(table("Existing substring", res2["existing"]))
    md.append(table("Missing substring", res2["missing"]))

    # Overall winner (sum of all 4 cases per algo)
    md.append("## Overall summary\n\n")
    algos = ["boyer_moore", "kmp", "rabin_karp"]
    totals: Dict[str, float] = {}
    for a in algos:
        totals[a] = res1["existing"][a] + res1["missing"][a] + res2["existing"][a] + res2["missing"][a]

    md.append("| algorithm | total time (s) |\n|---|---:|\n")
    for a, t in sorted(totals.items(), key=lambda x: x[1]):
        md.append(f"| {a} | {t:.6f} |\n")
    md.append("\n")

    best = min(totals.items(), key=lambda x: x[1])[0]
    md.append(f"**Fastest overall (by summed best-times): `{best}`**\n")

    md.append("\n## Conclusions\n")
    md.append("- Найшвидший алгоритм може відрізнятися для різних текстів і для випадків `existing` / `missing`.\n")
    md.append("- Порівняння виконано емпірично через `timeit`.\n")
    md.append("- Вбудовані оптимізації й структура тексту (алфавіт, повтори, довжина патерну) впливають на результат.\n")
    return "".join(md)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Benchmark substring search algorithms on two text files.")
    p.add_argument("--file1", required=True, help="Path to article 1 text file")
    p.add_argument("--file2", required=True, help="Path to article 2 text file")
    p.add_argument("--number", type=int, default=3, help="Runs per repeat")
    p.add_argument("--repeat", type=int, default=5, help="Repeat count")
    p.add_argument("--out", default="substring_results.md", help="Output markdown file")
    p.add_argument("--missing", default="qzxxq___not_found___", help="Missing substring (try to make it unique)")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    path1 = Path(args.file1).expanduser().resolve()
    path2 = Path(args.file2).expanduser().resolve()

    text1 = load_text(path1)
    text2 = load_text(path2)

    existing1 = pick_existing_substring(text1, length=25)
    existing2 = pick_existing_substring(text2, length=25)

    missing = args.missing
    # warn if missing accidentally exists
    if missing in text1 or missing in text2:
        print("[WARN] Your 'missing' substring actually exists in one of the texts. Consider changing --missing.")

    res1 = benchmark_on_text(text1, existing1, missing, args.number, args.repeat)
    res2 = benchmark_on_text(text2, existing2, missing, args.number, args.repeat)

    md = to_markdown(res1, res2, path1.name, path2.name, existing1, missing, existing2, missing)
    Path(args.out).write_text(md, encoding="utf-8")

    print(f"[DONE] Saved: {args.out}")


if __name__ == "__main__":
    main()
