from collections import defaultdict, deque

class RegexParseError(ValueError):
    pass

class NFA:
    def __init__(self):
        self.trans = defaultdict(lambda: defaultdict(set))
        self.start = None
        self.accept = None
        self._next = 0

    def _new(self):
        s = self._next
        self._next += 1
        return s

    @staticmethod
    def from_rpn(expr: str):
        nfa = NFA()
        stack = []
        i = 0
        for i, ch in enumerate(expr):
            if ch.isspace():
                continue
            if ch in 'abc1':
                s = nfa._new()
                f = nfa._new()
                if ch == '1':
                    nfa.trans[s][None].add(f)
                else:
                    nfa.trans[s][ch].add(f)
                stack.append((s, f))
            elif ch == '*':
                if not stack:
                    raise RegexParseError(f"not enough operands for '*' at pos {i}")
                a_s, a_f = stack.pop()
                s = nfa._new()
                f = nfa._new()
                nfa.trans[s][None].update({a_s, f})
                nfa.trans[a_f][None].update({a_s, f})
                stack.append((s, f))
            elif ch in '.+':
                if len(stack) < 2:
                    raise RegexParseError(f"not enough operands for '{ch}' at pos {i}")
                b_s, b_f = stack.pop()
                a_s, a_f = stack.pop()
                if ch == '.':
                    nfa.trans[a_f][None].add(b_s)
                    stack.append((a_s, b_f))
                else:
                    s = nfa._new()
                    f = nfa._new()
                    nfa.trans[s][None].update({a_s, b_s})
                    nfa.trans[a_f][None].add(f)
                    nfa.trans[b_f][None].add(f)
                    stack.append((s, f))
            else:
                raise RegexParseError(f"bad symbol '{ch}' at pos {i}")
        if len(stack) != 1:
            raise RegexParseError("expression is not a single RPN regex (stack not singleton)")
        nfa.start, nfa.accept = stack[0]
        return nfa

def eps_closure(trans, states):
    st = list(states)
    res = set(states)
    while st:
        v = st.pop()
        for u in trans[v].get(None, ()):
            if u not in res:
                res.add(u)
                st.append(u)
    return res

def nfa_nonempty(nfa: NFA) -> bool:
    # reachability ignoring labels => language non-empty
    seen = set()
    q = deque(eps_closure(nfa.trans, {nfa.start}))
    while q:
        v = q.popleft()
        if v in seen:
            continue
        seen.add(v)
        if v == nfa.accept:
            return True
        for sym, toset in nfa.trans[v].items():
            for u in (eps_closure(nfa.trans, toset) if sym is not None else toset):
                if u not in seen:
                    q.append(u)
    return False

def contains_xk_substring(regex_rpn: str, x: str, k: int) -> bool:
    if x not in 'abc' or k < 0:
        raise ValueError("x must be in {'a','b','c'}, k >= 0")
    nfa = NFA.from_rpn(regex_rpn)
    if k == 0:
        return nfa_nonempty(nfa)

    start_set = frozenset(eps_closure(nfa.trans, {nfa.start}))
    dq = deque()
    dq.append((start_set, 0))
    seen = set()
    while dq:
        states, c = dq.popleft()
        if (states, c) in seen:
            continue
        seen.add((states, c))
        if nfa.accept in states and c == k:
            return True
        for ch in 'abc':
            nxt = set()
            for s in states:
                for t in nfa.trans[s].get(ch, ()):
                    nxt.add(t)
            if not nxt:
                continue
            nxt_cl = frozenset(eps_closure(nfa.trans, nxt))
            if c == k:
                c2 = k
            else:
                c2 = c + 1 if ch == x else 0
                if c2 > k:
                    c2 = k
            dq.append((nxt_cl, c2))
    return False

if __name__ == "__main__":
    import sys
    data = sys.stdin.read().strip().split()
    if len(data) < 2:
        print("NO")
        sys.exit(0)
    x = data[-2]
    k = int(data[-1])
    rpn = " ".join(data[:-2])
    try:
        print("YES" if contains_xk_substring(rpn, x, k) else "NO")
    except Exception as e:
        raise
