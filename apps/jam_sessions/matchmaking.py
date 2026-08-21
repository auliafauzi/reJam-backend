from .models import Conversation
from apps.messaging.models import Message
from django.contrib.auth import get_user_model


User = get_user_model()

# Maps jam session role fields to instrument keywords users might have
ROLE_INSTRUMENT_MAP = {
    "vokalis": ["vokal", "vokalis", "vocal", "singer"],
    "gitaris": ["gitar", "gitaris", "guitar"],
    "bassist": ["bass", "bassist"],
    "drummer": ["drum", "drummer", "drums"],
}


def get_vacant_roles(jam_session):
    """Return list of vacant role names on the jam session."""
    vacant = []
    if not jam_session.vokalis:
        vacant.append("vokalis")
    if not jam_session.gitaris:
        vacant.append("gitaris")
    if not jam_session.bassist:
        vacant.append("bassist")
    if not jam_session.drummer:
        vacant.append("drummer")
    return vacant


def user_matches_role_primary(user, role):
    """Check if user's primary instrument (alatmusik_utama) matches a given role."""
    keywords = ROLE_INSTRUMENT_MAP.get(role, [])
    primary = (user.alatmusik_utama or "").lower()
    return primary in keywords


def user_matches_role(user, role):
    """Check if any of user's instruments (full array) match a given role."""
    keywords = ROLE_INSTRUMENT_MAP.get(role, [])
    user_instruments = [i.lower() for i in (user.alatmusik or [])]
    return any(k in user_instruments for k in keywords)


def user_matches_jam_session(user, jam_session, vacant_roles):
    """Check if a user is a good match for a jam session."""
    # Must share at least one genre
    jam_session_genres = [g.lower() for g in (jam_session.genre or [])]
    user_genres = [g.lower() for g in (user.genre or [])]
    if not set(jam_session_genres) & set(user_genres):
        return None

    # Must be in the same kota (primary or secondary location)
    user_kotas = [k.lower() for k in [user.kota, user.kota2] if k]
    if jam_session.kota.lower() not in user_kotas:
        return None

    # Must share at least one rehearsal preference (skip if either has none set)
    jam_session_prefs = jam_session.rehearsal_preference or []
    user_prefs = user.rehearsal_preference or []
    if jam_session_prefs and user_prefs:
        if not set(jam_session_prefs) & set(user_prefs):
            return None

    # Prioritize the user's primary instrument (alatmusik_utama) — only fall
    # back to checking the full alatmusik array if no vacant role matches it.
    for role in vacant_roles:
        if user_matches_role_primary(user, role):
            return role

    for role in vacant_roles:
        if user_matches_role(user, role):
            return role

    return None


def send_invitation(jam_session, user, role):
    """Create a conversation and send template messages."""
    from .models import MessageTemplate

    # Skip if conversation already exists
    if Conversation.objects.filter(jam_session=jam_session, user=user).exists():
        return

    conv = Conversation.objects.create(
        jam_session=jam_session,
        user=user,
        invited_role=role,
        status="pending",
    )

    # Resolve the superadmin sender lazily (avoids DB query at import time)
    superadmin = User.objects.filter(is_superuser=True).first()

    templates = MessageTemplate.objects.filter(scenario="invitation").order_by("order")
    for template in templates:
        text = template.content.format(
            nama_panggung=user.nama_panggung or user.nama,
            nama_jam_session=jam_session.nama,
            role=role,
            kota=jam_session.kota,
            genre=", ".join(jam_session.genre),
        )
        Message.objects.create(
            conversation=conv,
            sender=superadmin,
            from_session_manager=True,
            text=text,
        )

def run_force_matchmaking(jam_session, role):
    users = User.objects.filter(
        onboarding_complete=True, is_superuser=False, is_staff=False
    )
    try: 
        send_invitation(jam_session,users,role)
        return jam_session,users,role
    except:
        return jam_session,users,role


def run_matchmaking_for_jam_session(jam_session):
    """Find matching users for a newly created/updated jam session."""
    from apps.users.models import User

    vacant_roles = get_vacant_roles(jam_session)
    if not vacant_roles:
        return

    users = User.objects.filter(
        onboarding_complete=True, is_superuser=False, is_staff=False
    )
    for user in users:
        role = user_matches_jam_session(user, jam_session, vacant_roles)
        if role:
            send_invitation(jam_session, user, role)


def run_matchmaking_for_user(user):
    """Find matching jam sessions for a newly onboarded user."""
    from .models import JamSession

    # Superusers/staff manage the platform — they shouldn't be matched into
    # jam sessions as if they were regular musicians.
    if user.is_superuser or user.is_staff:
        return

    jam_sessions = JamSession.objects.all()
    for jam_session in jam_sessions:
        vacant_roles = get_vacant_roles(jam_session)
        if not vacant_roles:
            continue
        role = user_matches_jam_session(user, jam_session, vacant_roles)
        if role:
            send_invitation(jam_session, user, role)