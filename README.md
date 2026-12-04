# Flask + MariaDB + Tailwind starter (alwaysdata)

A small notes app that proves the whole stack works: Flask, a MariaDB table, and Tailwind CSS.
Replace `app.py` and `templates/` with your own project once it runs.

## Layout
```
app.py              Flask app (object name: app)
wsgi.py             WSGI entry for alwaysdata (object name: application)
requirements.txt    Flask, PyMySQL, python-dotenv
schema.sql          Optional: the app creates the table itself
templates/          base.html, index.html
static/css/         input.css (Tailwind source), output.css (built file)
package.json        Tailwind build scripts (run on your PC, not on the server)
.env.example        The settings the app reads
```

## 1. Build the CSS on your computer
alwaysdata's free plan has only 256 MB of RAM, so build Tailwind locally and upload the result.
```
npm install
npm run build
```
This overwrites `static/css/output.css` with your real Tailwind build. Run it again whenever you
add new classes to your templates. (`npm run dev` rebuilds on every change while you work.)

## 2. Run it locally (optional)
```
python -m venv venv
venv\Scripts\activate          # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # then edit the values (macOS/Linux: cp)
python app.py
```
Open http://127.0.0.1:5000. If the database isn't reachable the page shows the error
instead of crashing. `/health` and `/db-check` help with debugging.

## 3. Deploy on alwaysdata
1. **Database:** in the admin panel go to Databases > MySQL/MariaDB. Create a database and a user.
   Copy the exact host, database name and user shown there (alwaysdata adds your account name as a prefix).
2. **Upload:** put everything except `node_modules/`, `venv/` and `.env` into `~/www/` (SFTP, or git over SSH).
3. **Site:** Web > Sites > Add a site.
   - Addresses: `youraccount.alwaysdata.net`
   - Type: Python (WSGI)
   - Application path: `wsgi:application`
   - Working directory: `www/` (where `wsgi.py` lives)
   - Virtualenv directory: e.g. `venv/` (see step 4)
   - Environment: add `SECRET_KEY`, `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` (same names as `.env.example`)
4. **Dependencies:** over SSH, in the folder above `www` or wherever your venv path points:
   ```
   python -m venv venv
   venv/bin/pip install -r www/requirements.txt
   ```
   If your plan has no SSH, check the admin panel for another way to install Python packages.
5. **Restart** the site and open your alwaysdata.net address. Visit `/db-check` first. It should return `{"ok": true, ...}`.

Optional: add a static path `/static/` pointing to `www/static/` in the site settings so the web server
serves CSS directly.

## Notes
- Only 256 MB RAM on the free plan: avoid running a long-lived Node server beside Flask.
- Never commit `.env`. Keep real passwords in the site's Environment field.
