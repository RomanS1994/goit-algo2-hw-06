import time
import re
from datasketch import HyperLogLog


LOG_FILE = "lms-stage-access.log"

IP_REGEX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def load_ips_from_log(file_path: str):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        for line in file:
            match = IP_REGEX.search(line)
            if match:
                yield match.group()


def exact_unique_count(ips):
    unique_ips = set()
    for ip in ips:
        unique_ips.add(ip)
    return len(unique_ips)


def hll_unique_count(ips, p=10):
    hll = HyperLogLog(p=p)
    for ip in ips:
        hll.update(ip.encode("utf-8"))
    return hll.count()


def main():
    # ---------- Точний підрахунок ----------
    start = time.perf_counter()
    ips_for_exact = load_ips_from_log(LOG_FILE)
    exact_count = exact_unique_count(ips_for_exact)
    exact_time = time.perf_counter() - start

    # ---------- HyperLogLog ----------
    start = time.perf_counter()
    ips_for_hll = load_ips_from_log(LOG_FILE)
    hll_count = hll_unique_count(ips_for_hll)
    hll_time = time.perf_counter() - start

    # ---------- Результати ----------
    print("\nРезультати порівняння:\n")
    print(f"{'':25s}{'Точний підрахунок':>20s}{'HyperLogLog':>15s}")
    print(f"{'Унікальні елементи':25s}{exact_count:>20.1f}{hll_count:>15.1f}")
    print(f"{'Час виконання (сек.)':25s}{exact_time:>20.2f}{hll_time:>15.2f}")


if __name__ == "__main__":
    main()