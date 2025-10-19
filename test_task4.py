import pytest
from task4 import contains_xk_substring, RegexParseError

@pytest.mark.parametrize("rpn,x,k,ans", [
    ("a*", "a", 3, True),
    ("b*", "a", 1, False),
    ("ab+*", "a", 2, True),
    ("ab.", "a", 2, False),
    ("1", "c", 0, True),
    ("ac+", "a", 2, False),      # было "ac.+" (некорректный RPN)
    ("aa.", "a", 2, True),
    ("abc..", "b", 1, True),
    ("abc..", "b", 2, False),
    ("ab+ac+.", "a", 2, True),
])
def test_contains_xk_substring_param(rpn, x, k, ans):
    assert contains_xk_substring(rpn, x, k) is ans

def test_k_zero_nonempty_yes():
    assert contains_xk_substring("1", "a", 0) is True

def test_invalid_letter():
    with pytest.raises(ValueError):
        contains_xk_substring("a*", "x", 1)

def test_negative_k():
    with pytest.raises(ValueError):
        contains_xk_substring("a*", "a", -1)

def test_parse_error_not_enough_operands_star():
    with pytest.raises(RegexParseError):
        contains_xk_substring("*", "a", 1)

def test_parse_error_not_enough_operands_bin():
    with pytest.raises(RegexParseError):
        contains_xk_substring("a+", "a", 1)

def test_parse_error_bad_symbol():
    with pytest.raises(RegexParseError):
        contains_xk_substring("a$", "a", 1)

def test_long_run_of_x_inside_star():
    # (ba*)* содержит длинные подпоследовательности 'a'
    assert contains_xk_substring("ba*.*", "a", 5) is True  # было "ba.**" (это (ba)*)

def test_reset_on_other_letter():
    # в "ab" нет "aa"
    assert contains_xk_substring("ab.", "a", 2) is False

def test_accepting_mid_run_not_enough():
    # "aba" содержит макс одну подряд 'a', не 'aaa'
    assert contains_xk_substring("ab.a.", "a", 3) is False

# опционально: если хотите проверить, что "ac.+" именно бьёт парсер:
def test_bad_rpn_union_needs_two_operands():
    with pytest.raises(RegexParseError):
        contains_xk_substring("ac.+", "a", 2)
