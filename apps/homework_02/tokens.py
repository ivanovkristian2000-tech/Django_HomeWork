from rest_framework_simplejwt.tokens import (
    AccessToken,
    BlacklistMixin,
)


class BlacklistAccessToken(BlacklistMixin, AccessToken):
    pass