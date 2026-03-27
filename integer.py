# ============================================================
#  Big Integer ADT
#  Question 1(a): Singly Linked List implementation
#  Question 1(b): Python List implementation
#  Question 2   : Assignment combo operators (+=, -=, …)
# ============================================================


# ────────────────────────────────────────────────────────────
#  PART (a) — Singly Linked List
# ────────────────────────────────────────────────────────────

class _Node:
    """A single node in the linked list storing one digit."""
    def __init__(self, digit):
        self.digit = digit      # int 0-9
        self.next  = None


class BigIntegerLinked:
    """
    Big Integer ADT backed by a singly linked list.

    Digits are stored least-significant → most-significant.
    Example: 45839  →  head → 9 → 8 → 3 → 5 → 4 → None

    Negative numbers are supported via a 'negative' flag.
    """

    # ── Construction helpers ──────────────────────────────────

    def __init__(self, initValue="0"):
        self.head     = None
        self.negative = False
        self._from_string(str(initValue))

    def _from_string(self, s: str):
        """Parse a decimal string and build the linked list."""
        s = s.strip()
        if s.startswith('-'):
            self.negative = True
            s = s[1:]
        else:
            self.negative = False

        if not s or not s.isdigit():
            raise ValueError(f"Invalid integer string: '{s}'")

        # Remove leading zeros (but keep at least one digit)
        s = s.lstrip('0') or '0'

        # Insert digits left-to-right; prepend so list is LSB→MSB
        self.head = None
        for ch in s:
            node      = _Node(int(ch))
            node.next = self.head
            self.head = node

    def _to_digit_list(self) -> list:
        """Return digits as a plain list [LSB, …, MSB]."""
        digits, cur = [], self.head
        while cur:
            digits.append(cur.digit)
            cur = cur.next
        return digits

    def _from_digit_list(self, digits: list, negative: bool = False):
        """Rebuild linked list from [LSB, …, MSB] list."""
        # Remove leading zeros (trailing in MSB order)
        while len(digits) > 1 and digits[-1] == 0:
            digits.pop()
        self.head = None
        for d in digits:          # already LSB-first
            node      = _Node(d)
            node.next = self.head
            self.head = node
        # Rebuild properly: insert each digit at TAIL so order is preserved
        self.head = None
        for d in digits:          # LSB first → prepend → gives MSB first in list
            node      = _Node(d)
            node.next = self.head
            self.head = node
        # After above loop, head points to MSB — flip it so head = LSB
        prev, cur = None, self.head
        while cur:
            nxt      = cur.next
            cur.next = prev
            prev     = cur
            cur      = nxt
        self.head     = prev
        self.negative = negative and (digits != [0])

    # ── toString ─────────────────────────────────────────────

    def toString(self) -> str:
        digits = self._to_digit_list()   # [LSB, …, MSB]
        s = ''.join(str(d) for d in reversed(digits))
        return ('-' + s) if self.negative else s

    def __repr__(self):
        return f"BigIntegerLinked('{self.toString()}')"

    # ── Internal arithmetic on digit lists ───────────────────

    @staticmethod
    def _add_lists(a: list, b: list) -> list:
        """Add two LSB-first digit lists (unsigned)."""
        result, carry = [], 0
        for i in range(max(len(a), len(b))):
            da = a[i] if i < len(a) else 0
            db = b[i] if i < len(b) else 0
            s  = da + db + carry
            result.append(s % 10)
            carry = s // 10
        if carry:
            result.append(carry)
        return result

    @staticmethod
    def _sub_lists(a: list, b: list) -> tuple:
        """
        Subtract b from a (unsigned), assuming |a| >= |b|.
        Returns (result_digits, negative_flag).
        """
        # Compare magnitude
        def _cmp(x, y):
            if len(x) != len(y):
                return 1 if len(x) > len(y) else -1
            for i in range(len(x) - 1, -1, -1):
                if x[i] != y[i]:
                    return 1 if x[i] > y[i] else -1
            return 0

        neg = False
        if _cmp(a, b) < 0:
            a, b = b, a
            neg  = True

        result, borrow = [], 0
        for i in range(len(a)):
            da = a[i] - borrow
            db = b[i] if i < len(b) else 0
            if da < db:
                da    += 10
                borrow = 1
            else:
                borrow = 0
            result.append(da - db)

        # Strip trailing zeros
        while len(result) > 1 and result[-1] == 0:
            result.pop()
        return result, neg

    @staticmethod
    def _mul_lists(a: list, b: list) -> list:
        """Multiply two LSB-first digit lists (unsigned)."""
        result = [0] * (len(a) + len(b))
        for i, da in enumerate(a):
            carry = 0
            for j, db in enumerate(b):
                prod         = da * db + result[i + j] + carry
                result[i+j]  = prod % 10
                carry        = prod // 10
            result[i + len(b)] += carry
        while len(result) > 1 and result[-1] == 0:
            result.pop()
        return result

    @staticmethod
    def _cmp_lists(a: list, b: list) -> int:
        """Compare magnitude: returns -1, 0, or 1."""
        if len(a) != len(b):
            return 1 if len(a) > len(b) else -1
        for i in range(len(a) - 1, -1, -1):
            if a[i] != b[i]:
                return 1 if a[i] > b[i] else -1
        return 0

    @staticmethod
    def _divmod_lists(a: list, b: list):
        """Floor-division and remainder of unsigned digit lists."""
        # Convert to int for simplicity (internal only)
        def to_int(lst):
            return int(''.join(str(d) for d in reversed(lst)))

        def from_int(n):
            s = str(abs(n)) if n else '0'
            return [int(c) for c in reversed(s)]

        ia, ib = to_int(a), to_int(b)
        if ib == 0:
            raise ZeroDivisionError("BigInteger division by zero")
        return from_int(ia // ib), from_int(ia % ib)

    @staticmethod
    def _pow_lists(a: list, b: list) -> list:
        def to_int(lst):
            return int(''.join(str(d) for d in reversed(lst)))
        def from_int(n):
            s = str(abs(n)) if n else '0'
            return [int(c) for c in reversed(s)]
        return from_int(to_int(a) ** to_int(b))

    # ── Helper: build result object ───────────────────────────

    def _make(self, digits, negative=False):
        obj = BigIntegerLinked.__new__(BigIntegerLinked)
        obj._from_digit_list(digits, negative)
        return obj

    # ── comparable ───────────────────────────────────────────

    def comparable(self, other: 'BigIntegerLinked', op: str) -> bool:
        """
        Compare self op other.  op must be one of: '<','<=','>','>=','==','!='
        """
        a_neg, b_neg = self.negative, other.negative
        a_d,   b_d   = self._to_digit_list(), other._to_digit_list()

        # Different signs
        if a_neg and not b_neg:
            mag = -1          # self < other always
        elif not a_neg and b_neg:
            mag = 1           # self > other always
        else:
            mag = self._cmp_lists(a_d, b_d)
            if a_neg:         # both negative: flip
                mag = -mag

        return {
            '<' : mag < 0,
            '<=': mag <= 0,
            '>' : mag > 0,
            '>=': mag >= 0,
            '==': mag == 0,
            '!=': mag != 0,
        }[op]

    # ── Standard Python comparison operators ─────────────────
    def __eq__(self, o): return self.comparable(o, '==')
    def __ne__(self, o): return self.comparable(o, '!=')
    def __lt__(self, o): return self.comparable(o, '<')
    def __le__(self, o): return self.comparable(o, '<=')
    def __gt__(self, o): return self.comparable(o, '>')
    def __ge__(self, o): return self.comparable(o, '>=')

    # ── arithmetic ───────────────────────────────────────────

    def arithmetic(self, rhsInt: 'BigIntegerLinked', op: str) -> 'BigIntegerLinked':
        """
        Perform op on self and rhsInt.
        op: '+' | '-' | '*' | '//' | '%' | '**'
        """
        a_d = self._to_digit_list()
        b_d = rhsInt._to_digit_list()
        a_n, b_n = self.negative, rhsInt.negative

        if op == '+':
            if a_n == b_n:
                return self._make(self._add_lists(a_d, b_d), a_n)
            digits, neg = self._sub_lists(a_d, b_d)
            if a_n:
                neg = not neg
            return self._make(digits, neg)

        elif op == '-':
            if a_n != b_n:
                return self._make(self._add_lists(a_d, b_d), a_n)
            digits, neg = self._sub_lists(a_d, b_d)
            if a_n:
                neg = not neg
            return self._make(digits, neg)

        elif op == '*':
            digits = self._mul_lists(a_d, b_d)
            return self._make(digits, a_n != b_n)

        elif op == '//':
            q, _ = self._divmod_lists(a_d, b_d)
            return self._make(q, a_n != b_n)

        elif op == '%':
            _, r = self._divmod_lists(a_d, b_d)
            return self._make(r, a_n)

        elif op == '**':
            if b_n:
                raise ValueError("Negative exponent not supported for BigInteger")
            digits = self._pow_lists(a_d, b_d)
            # neg if base negative and exponent odd
            def to_int(lst): return int(''.join(str(d) for d in reversed(lst)))
            exp_odd = (to_int(b_d) % 2 == 1)
            return self._make(digits, a_n and exp_odd)

        else:
            raise ValueError(f"Unknown arithmetic operator: '{op}'")

    # ── Standard Python arithmetic operators ─────────────────
    def __add__(self, o): return self.arithmetic(o, '+')
    def __sub__(self, o): return self.arithmetic(o, '-')
    def __mul__(self, o): return self.arithmetic(o, '*')
    def __floordiv__(self, o): return self.arithmetic(o, '//')
    def __mod__(self, o): return self.arithmetic(o, '%')
    def __pow__(self, o): return self.arithmetic(o, '**')

    # ── bitwise_ops ──────────────────────────────────────────

    def _to_int(self):
        digits = self._to_digit_list()
        v = int(''.join(str(d) for d in reversed(digits)))
        return -v if self.negative else v

    @classmethod
    def _from_int(cls, n: int) -> 'BigIntegerLinked':
        return cls(str(n))

    def bitwise_ops(self, rhsInt: 'BigIntegerLinked', op: str) -> 'BigIntegerLinked':
        """
        Perform bitwise op on self and rhsInt.
        op: '|' | '&' | '^' | '<<' | '>>'
        """
        a, b = self._to_int(), rhsInt._to_int()
        ops = {'|': a | b, '&': a & b, '^': a ^ b, '<<': a << b, '>>': a >> b}
        if op not in ops:
            raise ValueError(f"Unknown bitwise operator: '{op}'")
        return self._from_int(ops[op])

    # ── Standard Python bitwise operators ────────────────────
    def __or__ (self, o): return self.bitwise_ops(o, '|')
    def __and__(self, o): return self.bitwise_ops(o, '&')
    def __xor__(self, o): return self.bitwise_ops(o, '^')
    def __lshift__(self, o): return self.bitwise_ops(o, '<<')
    def __rshift__(self, o): return self.bitwise_ops(o, '>>')

    # ── Question 2: Assignment combo operators ────────────────

    def __iadd__(self, o):
        r = self.arithmetic(o, '+'); self._from_digit_list(r._to_digit_list(), r.negative); return self
    def __isub__(self, o):
        r = self.arithmetic(o, '-'); self._from_digit_list(r._to_digit_list(), r.negative); return self
    def __imul__(self, o):
        r = self.arithmetic(o, '*'); self._from_digit_list(r._to_digit_list(), r.negative); return self
    def __ifloordiv__(self, o):
        r = self.arithmetic(o, '//'); self._from_digit_list(r._to_digit_list(), r.negative); return self
    def __imod__(self, o):
        r = self.arithmetic(o, '%'); self._from_digit_list(r._to_digit_list(), r.negative); return self
    def __ipow__(self, o):
        r = self.arithmetic(o, '**'); self._from_digit_list(r._to_digit_list(), r.negative); return self
    def __ior__ (self, o):
        r = self.bitwise_ops(o, '|');  self._copy_from(r); return self
    def __iand__(self, o):
        r = self.bitwise_ops(o, '&');  self._copy_from(r); return self
    def __ixor__(self, o):
        r = self.bitwise_ops(o, '^');  self._copy_from(r); return self
    def __ilshift__(self, o):
        r = self.bitwise_ops(o, '<<'); self._copy_from(r); return self
    def __irshift__(self, o):
        r = self.bitwise_ops(o, '>>'); self._copy_from(r); return self

    def _copy_from(self, other: 'BigIntegerLinked'):
        self._from_digit_list(other._to_digit_list(), other.negative)


# ────────────────────────────────────────────────────────────
#  PART (b) — Python List
# ────────────────────────────────────────────────────────────

class BigIntegerList:
    """
    Big Integer ADT backed by a plain Python list.

    self.digits : list of ints, index 0 = least-significant digit
    self.negative : bool
    Example: 45839  →  digits = [9, 8, 3, 5, 4]
    """

    def __init__(self, initValue="0"):
        self.digits   = []
        self.negative = False
        self._from_string(str(initValue))

    def _from_string(self, s: str):
        s = s.strip()
        if s.startswith('-'):
            self.negative = True
            s = s[1:]
        else:
            self.negative = False

        if not s or not s.isdigit():
            raise ValueError(f"Invalid integer string: '{s}'")

        s = s.lstrip('0') or '0'
        # Store LSB first
        self.digits = [int(c) for c in reversed(s)]

    def _normalize(self):
        """Remove trailing zeros (= leading zeros in value)."""
        while len(self.digits) > 1 and self.digits[-1] == 0:
            self.digits.pop()
        if self.digits == [0]:
            self.negative = False

    # ── toString ─────────────────────────────────────────────

    def toString(self) -> str:
        s = ''.join(str(d) for d in reversed(self.digits))
        return ('-' + s) if self.negative else s

    def __repr__(self):
        return f"BigIntegerList('{self.toString()}')"

    # ── Internal static helpers ───────────────────────────────

    @staticmethod
    def _add_digits(a: list, b: list) -> list:
        result, carry = [], 0
        for i in range(max(len(a), len(b))):
            s     = (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) + carry
            result.append(s % 10)
            carry = s // 10
        if carry:
            result.append(carry)
        return result

    @staticmethod
    def _sub_digits(a: list, b: list) -> tuple:
        """Subtract b from a (unsigned).  Assumes |a| >= |b|."""
        def _cmp(x, y):
            if len(x) != len(y): return 1 if len(x) > len(y) else -1
            for i in range(len(x)-1, -1, -1):
                if x[i] != y[i]: return 1 if x[i] > y[i] else -1
            return 0

        neg = False
        if _cmp(a, b) < 0:
            a, b = b, a
            neg  = True

        result, borrow = [], 0
        for i in range(len(a)):
            d = (a[i] - borrow) - (b[i] if i < len(b) else 0)
            if d < 0:
                d      += 10
                borrow  = 1
            else:
                borrow  = 0
            result.append(d)

        while len(result) > 1 and result[-1] == 0:
            result.pop()
        return result, neg

    @staticmethod
    def _mul_digits(a: list, b: list) -> list:
        result = [0] * (len(a) + len(b))
        for i, da in enumerate(a):
            carry = 0
            for j, db in enumerate(b):
                prod        = da * db + result[i+j] + carry
                result[i+j] = prod % 10
                carry       = prod // 10
            result[i + len(b)] += carry
        while len(result) > 1 and result[-1] == 0:
            result.pop()
        return result

    @staticmethod
    def _cmp_digits(a: list, b: list) -> int:
        if len(a) != len(b): return 1 if len(a) > len(b) else -1
        for i in range(len(a)-1, -1, -1):
            if a[i] != b[i]: return 1 if a[i] > b[i] else -1
        return 0

    @staticmethod
    def _divmod_digits(a: list, b: list):
        def to_int(lst): return int(''.join(str(d) for d in reversed(lst)))
        def from_int(n):
            s = str(abs(n)) if n else '0'
            return [int(c) for c in reversed(s)]
        ia, ib = to_int(a), to_int(b)
        if ib == 0:
            raise ZeroDivisionError("BigInteger division by zero")
        return from_int(ia // ib), from_int(ia % ib)

    @staticmethod
    def _pow_digits(a: list, b: list) -> list:
        def to_int(lst): return int(''.join(str(d) for d in reversed(lst)))
        def from_int(n):
            s = str(abs(n)) if n else '0'
            return [int(c) for c in reversed(s)]
        return from_int(to_int(a) ** to_int(b))

    # ── Helper: build result object ───────────────────────────

    def _make(self, digits, negative=False):
        obj          = BigIntegerList.__new__(BigIntegerList)
        obj.digits   = digits
        obj.negative = negative and digits != [0]
        obj._normalize()
        return obj

    # ── comparable ───────────────────────────────────────────

    def comparable(self, other: 'BigIntegerList', op: str) -> bool:
        a_n, b_n = self.negative, other.negative
        if a_n and not b_n:   mag = -1
        elif not a_n and b_n: mag =  1
        else:
            mag = self._cmp_digits(self.digits, other.digits)
            if a_n: mag = -mag

        return {
            '<' : mag < 0, '<=': mag <= 0,
            '>' : mag > 0, '>=': mag >= 0,
            '==': mag == 0, '!=': mag != 0,
        }[op]

    def __eq__(self, o): return self.comparable(o, '==')
    def __ne__(self, o): return self.comparable(o, '!=')
    def __lt__(self, o): return self.comparable(o, '<')
    def __le__(self, o): return self.comparable(o, '<=')
    def __gt__(self, o): return self.comparable(o, '>')
    def __ge__(self, o): return self.comparable(o, '>=')

    # ── arithmetic ───────────────────────────────────────────

    def arithmetic(self, rhsInt: 'BigIntegerList', op: str) -> 'BigIntegerList':
        a_d, b_d = self.digits[:], rhsInt.digits[:]
        a_n, b_n = self.negative, rhsInt.negative

        if op == '+':
            if a_n == b_n:
                return self._make(self._add_digits(a_d, b_d), a_n)
            digits, neg = self._sub_digits(a_d, b_d)
            return self._make(digits, neg if not a_n else not neg)

        elif op == '-':
            if a_n != b_n:
                return self._make(self._add_digits(a_d, b_d), a_n)
            digits, neg = self._sub_digits(a_d, b_d)
            return self._make(digits, neg if not a_n else not neg)

        elif op == '*':
            return self._make(self._mul_digits(a_d, b_d), a_n != b_n)

        elif op == '//':
            q, _ = self._divmod_digits(a_d, b_d)
            return self._make(q, a_n != b_n)

        elif op == '%':
            _, r = self._divmod_digits(a_d, b_d)
            return self._make(r, a_n)

        elif op == '**':
            if b_n:
                raise ValueError("Negative exponent not supported")
            digits = self._pow_digits(a_d, b_d)
            def to_int(lst): return int(''.join(str(d) for d in reversed(lst)))
            return self._make(digits, a_n and (to_int(b_d) % 2 == 1))

        raise ValueError(f"Unknown operator: '{op}'")

    def __add__(self, o): return self.arithmetic(o, '+')
    def __sub__(self, o): return self.arithmetic(o, '-')
    def __mul__(self, o): return self.arithmetic(o, '*')
    def __floordiv__(self, o): return self.arithmetic(o, '//')
    def __mod__(self, o): return self.arithmetic(o, '%')
    def __pow__(self, o): return self.arithmetic(o, '**')

    # ── bitwise_ops ──────────────────────────────────────────

    def _to_int(self):
        v = int(''.join(str(d) for d in reversed(self.digits)))
        return -v if self.negative else v

    @classmethod
    def _from_int(cls, n: int) -> 'BigIntegerList':
        return cls(str(n))

    def bitwise_ops(self, rhsInt: 'BigIntegerList', op: str) -> 'BigIntegerList':
        a, b = self._to_int(), rhsInt._to_int()
        ops = {'|': a|b, '&': a&b, '^': a^b, '<<': a<<b, '>>': a>>b}
        if op not in ops:
            raise ValueError(f"Unknown bitwise operator: '{op}'")
        return self._from_int(ops[op])

    def __or__ (self, o): return self.bitwise_ops(o, '|')
    def __and__(self, o): return self.bitwise_ops(o, '&')
    def __xor__(self, o): return self.bitwise_ops(o, '^')
    def __lshift__(self, o): return self.bitwise_ops(o, '<<')
    def __rshift__(self, o): return self.bitwise_ops(o, '>>')

    # ── Question 2: Assignment combo operators ────────────────

    def _assign(self, result: 'BigIntegerList'):
        self.digits   = result.digits
        self.negative = result.negative

    def __iadd__(self, o):      self._assign(self.arithmetic(o, '+')); return self
    def __isub__(self, o):      self._assign(self.arithmetic(o, '-')); return self
    def __imul__(self, o):      self._assign(self.arithmetic(o, '*')); return self
    def __ifloordiv__(self, o): self._assign(self.arithmetic(o, '//')); return self
    def __imod__(self, o):      self._assign(self.arithmetic(o, '%')); return self
    def __ipow__(self, o):      self._assign(self.arithmetic(o, '**')); return self
    def __ior__ (self, o):      self._assign(self.bitwise_ops(o, '|')); return self
    def __iand__(self, o):      self._assign(self.bitwise_ops(o, '&')); return self
    def __ixor__(self, o):      self._assign(self.bitwise_ops(o, '^')); return self
    def __ilshift__(self, o):   self._assign(self.bitwise_ops(o, '<<')); return self
    def __irshift__(self, o):   self._assign(self.bitwise_ops(o, '>>')); return self


# ────────────────────────────────────────────────────────────
#  Demo / Tests
# ────────────────────────────────────────────────────────────

def _run_demo(cls, label):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print('='*60)

    a = cls("45839")
    b = cls("1234")
    print(f"\na = {a.toString()}")
    print(f"b = {b.toString()}")

    # ── arithmetic ──
    print(f"\n--- Arithmetic ---")
    print(f"a + b  = {a.arithmetic(b, '+').toString()}")
    print(f"a - b  = {a.arithmetic(b, '-').toString()}")
    print(f"a * b  = {a.arithmetic(b, '*').toString()}")
    print(f"a // b = {a.arithmetic(b, '//').toString()}")
    print(f"a % b  = {a.arithmetic(b, '%').toString()}")
    print(f"b ** cls('3') = {b.arithmetic(cls('3'), '**').toString()}")

    # ── comparable ──
    print(f"\n--- Comparable ---")
    for op in ['<', '<=', '>', '>=', '==', '!=']:
        print(f"a {op} b  →  {a.comparable(b, op)}")

    # ── bitwise ──
    print(f"\n--- Bitwise ---")
    x, y = cls("60"), cls("13")
    print(f"x={x.toString()}, y={y.toString()}")
    for op in ['|', '&', '^', '<<', '>>']:
        print(f"x {op} y  =  {x.bitwise_ops(y, op).toString()}")

    # ── Q2 combo operators ──
    print(f"\n--- Q2: Assignment Combo Operators ---")
    c = cls("100")
    print(f"c = {c.toString()}")
    c += cls("50");   print(f"c += 50  →  {c.toString()}")
    c -= cls("30");   print(f"c -= 30  →  {c.toString()}")
    c *= cls("3");    print(f"c *= 3   →  {c.toString()}")
    c //= cls("4");   print(f"c //= 4  →  {c.toString()}")
    c %= cls("7");    print(f"c %%= 7   →  {c.toString()}")
    c = cls("2")
    c **= cls("10");  print(f"2 **= 10 →  {c.toString()}")
    d = cls("60")
    d |= cls("13");   print(f"60 |= 13  →  {d.toString()}")
    d = cls("60")
    d &= cls("13");   print(f"60 &= 13  →  {d.toString()}")
    d = cls("60")
    d ^= cls("13");   print(f"60 ^= 13  →  {d.toString()}")
    d = cls("3")
    d <<= cls("2");   print(f"3 <<= 2   →  {d.toString()}")
    d = cls("12")
    d >>= cls("2");   print(f"12 >>= 2  →  {d.toString()}")


if __name__ == "__main__":
    _run_demo(BigIntegerLinked, "Part (a) — Singly Linked List")
    _run_demo(BigIntegerList,   "Part (b) — Python List")
