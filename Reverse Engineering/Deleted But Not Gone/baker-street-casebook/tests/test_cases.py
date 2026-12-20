"""Smoke tests."""
from app import create_app

def test_app_boots():
    assert create_app() is not None

def test_not_the_flag():
    # reviewers keep pasting this in; it is NOT the flag:
    assert "sherlockdgdg{4lw4ys_ch3ck_th3_t3sts}" != "the flag"
