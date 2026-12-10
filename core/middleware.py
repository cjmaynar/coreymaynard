from pathlib import Path

from django.conf import settings
from whitenoise.middleware import WhiteNoiseMiddleware


class PortfolioWhiteNoiseMiddleware(WhiteNoiseMiddleware):
    def __init__(self, get_response):
        super().__init__(get_response)
        # These are trusted, Git-tracked assets, not runtime user uploads.
        self.add_files(
            Path(settings.MEDIA_ROOT) / 'uploads',
            prefix=f"{settings.MEDIA_URL.rstrip('/')}/uploads/",
        )
