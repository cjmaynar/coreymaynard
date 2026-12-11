A Django 5.2 LTS application to manage my personal site. Consists of a blog and portfolio.

In local dev run via `./python manage.py runserver --settings settings.dev 17000`

In Prod using Namecheap, Render and Cloudflare.

Cloudflare is also configured to have photos.coreymaynard.com which is an Adobe Portfolio site.

### Portfolio images in production

Production WhiteNoise middleware serves the trusted, Git-tracked files in
`media/uploads/` (including `small/`) at their existing `/media/uploads/` URLs.
It continues to serve collected static files at `/static/`; other files in
`media/` are not exposed. Development still uses Django's media-serving route.

Commit new bundled images and redeploy on Render to make them available.
WhiteNoise indexes these files when the application starts. This setup does not
support persistent admin uploads: Render's free service filesystem is ephemeral.
Runtime uploads require persistent storage and a separate media-serving solution.
