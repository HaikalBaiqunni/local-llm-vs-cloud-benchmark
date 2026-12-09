import pytest

from task3 import evaluate


@pytest.mark.parametrize(
    "expr,expected",
    [
        ("1+2*3", 7),
        ("(1+2)*3", 9),
        ("-2*-3", 6),
        ("-(1+2)", -3),
        ("2*(3+4)-5/5", 13),
        ("10/4", 2.5),
        ("  1 +   2 ", 3),
        ("1.5*2", 3.0),
        ("8/4/2", 1),
        ("10-3-2", 5),
        ("2*-(3+1)", -8),
    ],
)
def test_valid(expr, expected):
    assert evaluate(expr) == pytest.approx(expected)


@pytest.mark.parametrize("expr", ["", "   ", "1+", "(1", "1)", "1 2", "abc", "2**3", "*3", "1+*2"])
def test_syntax_errors(expr):
    with pytest.raises(ValueError):
        evaluate(expr)


def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("1/0")
    with pytest.raises(ZeroDivisionError):
        evaluate("5/(2-2)")


def test_no_eval_used():
    import inspect
    import task3

    src = inspect.getsource(task3)
    assert "eval(" not in src.replace("def evaluate(", "").replace("evaluate(", "")
