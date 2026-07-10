from .models import Conversation
from apps.messaging.models import Message
from django.contrib.auth import get_user_model


User = get_user_model()
superadmin = User.objects.filter(is_superuser=True).first()

# Maps band role fields to instrument keywords users might have
ROLE_INSTRUMENT_MAP = {
    "vokalis": ["vokal", "vokalis", "vocal", "singer"],
    "gitaris": ["gitar", "gitaris", "guitar"],
    "bassist": ["bass", "bassist"],
    "drummer": ["drum", "drummer", "drums"],
}


def get_vacant_roles(band):
    """Return list of vacant role names on the band."""
    vacant = []
    if not band.vokalis:
        vacant.append("vokalis")
    if not band.gitaris:
        vacant.append("gitaris")
    if not band.bassist:
        vacant.append("bassist")
    if not band.drummer:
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


def user_matches_band(user, band, vacant_roles):
    """Check if a user is a good match for a band."""
    # Must share at least one genre
    band_genres = [g.lower() for g in (band.genre or [])]
    user_genres = [g.lower() for g in (user.genre or [])]
    if not set(band_genres) & set(user_genres):
        return None

    # Must be in the same kota (primary or secondary location)
    user_kotas = [k.lower() for k in [user.kota, user.kota2] if k]
    if band.kota.lower() not in user_kotas:
        return None

    # Must share at least one rehearsal preference (skip if either has none set)
    band_prefs = band.rehearsal_preference or []
    user_prefs = user.rehearsal_preference or []
    if band_prefs and user_prefs:
        if not set(band_prefs) & set(user_prefs):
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


def send_invitation(band, user, role):
    """Create a conversation and send template messages."""
    from .models import MessageTemplate

    # Skip if conversation already exists
    if Conversation.objects.filter(band=band, user=user).exists():
        return

    conv = Conversation.objects.create(
        band=band,
        user=user,
        invited_role=role,
        status="pending",
    )

    templates = MessageTemplate.objects.filter(scenario="invitation").order_by("order")
    for template in templates:
        text = template.content.format(
            nama_panggung=user.nama_panggung or user.nama,
            nama_band=band.nama,
            role=role,
            kota=band.kota,
            genre=", ".join(band.genre),
        )
        Message.objects.create(
            conversation=conv,
            sender=superadmin,
            from_band=True,
            text=text,
        )

def run_force_matchmaking(band, role):
    users = User.objects.filter(
        onboarding_complete=True, is_superuser=False, is_staff=False
    )
    try: 
        send_invitation(band,users,role)
        return band,users,role
    except:
        # return "fail", "faiil", "fail"
        return band,users,role


def run_matchmaking_for_band(band):
    """Find matching users for a newly created/updated band."""
    from apps.users.models import User

    vacant_roles = get_vacant_roles(band)
    if not vacant_roles:
        return

    users = User.objects.filter(
        onboarding_complete=True, is_superuser=False, is_staff=False
    )
    for user in users:
        role = user_matches_band(user, band, vacant_roles)
        if role:
            send_invitation(band, user, role)


def run_matchmaking_for_user(user):
    """Find matching bands for a newly onboarded user."""
    from .models import Band

    # Superusers/staff manage the platform — they shouldn't be matched into
    # bands as if they were regular musicians.
    if user.is_superuser or user.is_staff:
        return

    bands = Band.objects.all()
    for band in bands:
        vacant_roles = get_vacant_roles(band)
        if not vacant_roles:
            continue
        role = user_matches_band(user, band, vacant_roles)
        if role:
            send_invitation(band, user, role)