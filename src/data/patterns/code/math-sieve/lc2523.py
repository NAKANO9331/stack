def closest_primes(left, right):
    if right < 2:
        return [-1, -1]
    is_prime = [True] * (right + 1)
    is_prime[0] = False
    if right >= 1:
        is_prime[1] = False
    for p in range(2, int(right ** 0.5) + 1):
        if is_prime[p]:
            for m in range(p * p, right + 1, p):
                is_prime[m] = False
    primes = [x for x in range(max(left, 2), right + 1) if is_prime[x]]
    best = [-1, -1]
    for a, b in zip(primes, primes[1:]):          # 相鄰的兩個質數，差最小的一組
        if best[0] == -1 or b - a < best[1] - best[0]:
            best = [a, b]
    return best
