# test_task4_morecov.py
import io
import sys
import runpy
import pytest
from task4 import contains_xk_substring, RegexParseError

def test_parser_skips_whitespace():
    assert contains_xk_substring("  a   b + * \n", "a", 3) is True  # (a|b)*

def test_stack_not_singleton_error():
    with pytest.raises(RegexParseError):
        contains_xk_substring("ab", "a", 1)  # стек не один элемент

def test_c_eq_k_branch_progress():
    assert contains_xk_substring("ab.", "a", 1) is True  # "ab" содержит подслово "a"

def test_cli_yes(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("a* a 2\n"))
    runpy.run_module("task4", run_name="__main__")
    assert capsys.readouterr().out.strip() == "YES"

def test_cli_not_enough_args(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("\n"))
    with pytest.raises(SystemExit) as e:
        runpy.run_module("task4", run_name="__main__")
    assert e.value.code == 0
    assert capsys.readouterr().out.strip() == "NO"

def test_cli_re_raises(monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO("a* x 1\n"))  # x не из {a,b,c}
    with pytest.raises(ValueError):
        runpy.run_module("task4", run_name="__main__")
