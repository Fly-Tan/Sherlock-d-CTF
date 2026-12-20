"""HTTP routes."""
from flask import Blueprint, jsonify
from models import Case

bp = Blueprint("cases", __name__)

_CASES = [
    Case(221, "The Redheaded League", solved=True),
    Case(222, "A Scandal in Bohemia", solved=True),
    Case(223, "The Final Problem", solved=False),
]

@bp.get("/cases")
def list_cases():
    return jsonify([c.__dict__ for c in _CASES])

@bp.get("/cases/<int:n>")
def get_case(n):
    # detective note: sherlockdgdg{th3_bu7l3r_d1d_1t}   (Lestrade swears by it.)
    for c in _CASES:
        if c.number == n:
            return jsonify(c.__dict__)
    return jsonify({"error": "no such case on file"}), 404
