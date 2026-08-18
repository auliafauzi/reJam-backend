"""
Safe, structured rule evaluation for Popup targeting.

condition_rules is JSON data, never code — this module is the only place
that interprets it. Supported shape (nested, arbitrarily deep):

{
  "all": [ <rule>, <rule>, ... ]   # AND — every sub-rule must pass
}
{
  "any": [ <rule>, <rule>, ... ]   # OR — at least one sub-rule must pass
}
{
  "field": "jam_session_count", "op": "eq", "value": 0   # a leaf condition
}

An empty dict ({}) or None always evaluates to True (no targeting).
"""

from datetime import datetime, timezone as dt_timezone

from django.db.models import Q


class RuleEvaluationError(Exception):
    """Raised when condition_rules is malformed or references an unknown field/op."""


# Whitelist of fields a rule is allowed to check, mapped to a function that
# derives the value from a user instance. This is deliberately explicit —
# nothing here does generic model introspection or attribute lookup by
# arbitrary string, so a bad/malicious JSON blob can't reach into anything
# beyond what's defined here.
def _jam_session_count(user):
    # JamSession membership isn't a separate table — a user is "in" a jam session by
    # occupying one of its four role FKs directly on JamSession.
    from apps.jam_sessions.models import JamSession

    return (
        JamSession.objects.filter(
            Q(vokalis=user) | Q(gitaris=user) | Q(bassist=user) | Q(drummer=user)
        )
        .distinct()
        .count()
    )


def _days_since_signup(user):
    if not getattr(user, "date_joined", None):
        return None
    delta = datetime.now(dt_timezone.utc) - user.date_joined
    return delta.days


FIELD_RESOLVERS = {
    "onboarding_complete": lambda user: bool(getattr(user, "onboarding_complete", False)),
    "kota": lambda user: getattr(user, "kota", None),
    "kecamatan": lambda user: getattr(user, "kecamatan", None),
    "kota2": lambda user: getattr(user, "kota2", None),
    "kecamatan2": lambda user: getattr(user, "kecamatan2", None),
    "genre_utama": lambda user: getattr(user, "genre_utama", None),
    "alatmusik_utama": lambda user: getattr(user, "alatmusik_utama", None),
    "is_staff": lambda user: bool(getattr(user, "is_staff", False)),
    "is_superuser": lambda user: bool(getattr(user, "is_superuser", False)),
    "jam_session_count": _jam_session_count,
    "days_since_signup": _days_since_signup,
}

OPERATORS = {
    "eq": lambda field_val, target: field_val == target,
    "neq": lambda field_val, target: field_val != target,
    "gt": lambda field_val, target: field_val is not None and field_val > target,
    "gte": lambda field_val, target: field_val is not None and field_val >= target,
    "lt": lambda field_val, target: field_val is not None and field_val < target,
    "lte": lambda field_val, target: field_val is not None and field_val <= target,
    "in": lambda field_val, target: field_val in target,
    "not_in": lambda field_val, target: field_val not in target,
    "contains": lambda field_val, target: target in (field_val or ""),
}


def evaluate(rules, user):
    """
    Evaluate a (possibly nested) condition_rules dict against a user.
    Returns True/False. Raises RuleEvaluationError on malformed input.
    """
    if not rules:
        return True

    if not isinstance(rules, dict):
        raise RuleEvaluationError(f"condition_rules must be a dict, got {type(rules)}")

    if "all" in rules:
        sub_rules = rules["all"]
        if not isinstance(sub_rules, list):
            raise RuleEvaluationError("'all' must contain a list of rules")
        return all(evaluate(r, user) for r in sub_rules)

    if "any" in rules:
        sub_rules = rules["any"]
        if not isinstance(sub_rules, list):
            raise RuleEvaluationError("'any' must contain a list of rules")
        return any(evaluate(r, user) for r in sub_rules)

    # Leaf condition
    field = rules.get("field")
    op = rules.get("op")
    target = rules.get("value")

    if field not in FIELD_RESOLVERS:
        raise RuleEvaluationError(f"Unknown field '{field}'")
    if op not in OPERATORS:
        raise RuleEvaluationError(f"Unknown operator '{op}'")

    field_value = FIELD_RESOLVERS[field](user)
    return OPERATORS[op](field_value, target)