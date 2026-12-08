# SOP software

A webapp/software for writing SOP's (Standard Operating Procedures) which are documented instructions of organization internal routine tasks. Contact me if you want to deploy this for your organization at 
[softgata.com](https://softgata.com/) (500$ year for the managed version - SaaS). You can host it without any restrictions on any VPS (AWS EC2, Droplets, etc).


## Stack

- **FastAPI** + Jinja templates + AlpineJS
- **SQLite** through **SQLModel** (WAL mode, one transaction per request)
- **SQLite FTS5** for full-text search (no external search dependency)
- **uv** for dependency management
- **Playwright** for end-to-end browser tests


## Quickstart

- `uv sync --all-groups` - create `.venv` and install dependencies;
- `cp .env.example .env` and adjust the values;
- `make dev` - start the app with hot reload on `http://localhost:5000`;
- `make test` - run the API tests;
- `make test-e2e` - install Chromium if needed and run the Playwright browser tests;
- `CAPTURE_SCREENSHOTS=1 make test-e2e` - also refresh the screenshots in `readmepics/`;
- `make up` - build and start the app + Caddy in Docker (open `http://sop.localhost`);
- `make down` - shutdown docker containers;
- `make logs` - view logs of the webapp;
- check `Makefile` for more shortcuts.

The SQLite database and uploaded files live under `DATA_PATH` (`./data` by default,
`/home/storage` in Docker). The database is created automatically on startup.


## Docker, releases and deployment

The application version lives in `pyproject.toml`. Every merge to `main` runs the
[Release workflow](.github/workflows/release.yml), which:

1. reads the version from `pyproject.toml`;
2. skips the run when the `v<version>` tag already exists;
3. builds the Docker image and pushes it to GitHub Container Registry as
   `ghcr.io/climentea/sop-software:<version>` and `:latest`;
4. creates the GitHub release and tag `v<version>`.

Bump the `version` in `pyproject.toml` in the PR you want to release.

### Run it locally with Docker

```bash
cp .env.example .env
make up
# open http://sop.localhost
make down
```

`docker-compose.yml` builds the image locally and Caddy serves it on
`SITE_ADDRESS` (`sop.localhost` by default). Use `make dev` instead when you want
hot reload while developing.

### Deploy on a VPS

```bash
cp .env.example .env
# set SECRET, SITE_ADDRESS=your-domain.com, ALLOWED_ORIGINS, ...
docker login ghcr.io   # only needed while the GHCR package is private
make vps-up            # pulls ghcr.io/...:<version from pyproject.toml>
make vps-logs
make vps-down
```

`docker-compose-vps.yaml` runs the published image instead of building locally.
`make vps-up` reads the version from `pyproject.toml` and passes it as
`APP_VERSION`, so the VPS runs the same image that was released. Open ports 80
and 443 so Caddy can obtain the HTTPS certificate for `SITE_ADDRESS`. To pull the
image without logging in, make the GHCR package public in GitHub → Packages →
package settings → Change visibility.

The application keeps everything it needs in one mount: the host directory
`./data` is mounted at `/home/storage` and holds both the SQLite database
(`sop.db`) and the uploaded files (`storage/`). `make up` creates the folder and
the container runs with your host UID/GID (`DOCKER_UID` / `DOCKER_GID` in `.env`,
`1000` by default), so you can open the database with any SQLite client while the
app is running. Backing it up means copying that one folder.


## What the application can do

### A shared knowledge library

- Every SOP has a title, purpose, application, topic tags and rich procedure steps.
- Full-text search (SQLite FTS5) and filter by topic tags, with paginated results.
- SOPs are **public** (readable without an account) or **private** to the company workspace.
- Each company has its own isolated workspace (multi-tenant mode).

### Writing and maintaining procedures

Start creating SOPs by clicking the `New SOP` button from the top right.

![add-sop-btn](readmepics/add-sop-btn.png)

Add a title, purpose, application and topics, then write the procedure steps in the
rich text editor: headings, bold/italic/underline, ordered and bullet lists, links,
images and text alignment.

![text-editor](readmepics/text-editor.png)

When you are done, click `Save and view`. You can toggle the SOP between `Private` and
`Public` (public SOPs can be read without an account), update it later, or delete it
when it is no longer relevant.

![sop-buttons](readmepics/sop-buttons.png)

Once saved, writers (SMEs and Admins) can update the SOP with the `Update SOP` button.

![update-sop-btn](readmepics/update-sop-btn.png)

### Feedback that improves the library

- Readers rate a procedure as helpful or not helpful.
- The dashboard surfaces badly rated SOPs to improve, plus a word cloud of searches
  that returned no results - the documentation gaps.

### Roles and team management

- **Reader** - reads and rates SOPs.
- **SME** (Subject Matter Expert) - reads, rates and writes SOPs.
- **Admin** - everything above, plus managing users.
- Admins invite teammates by email with an invite link (valid for 30 days) and can
  remove users later.

### Account

Update your account (avatar, for example) by clicking the `Update profile` button.

![account-page](readmepics/account-page.png)

The account page also gives you usage stats, your own SOPs, the search archive, and
user management for admins. Members can delete their own account; the workspace owner
cannot be deleted.

### Public pages

- Public SOP library, about page, contact form, cookie policy, GDPR and terms pages.
- Responsive layout (desktop, tablet, mobile) with a light theme.


## Screenshots

Login and registration:

| Login | Create an account |
| --- | --- |
| ![login](readmepics/login.png) | ![create-account](readmepics/create-account.png) |

The SOP library, with full-text search and topic filters:

![sop-list](readmepics/sop-list.png)

Reading a procedure - readers can rate it:

![sop-view](readmepics/sop-view.png)

![rate-sop](readmepics/rate-sop.png)

Writing a procedure with the rich text editor:

![top-sop](readmepics/top-sop.png)

Account dashboard - stats, my SOPs, search archive and users:

![stats](readmepics/stats.png)

![my-sops](readmepics/my-sops.png)

Searches that returned no results, so you know what to document next:

![unrelated-search](readmepics/unrelated-search.png)

Managing users and inviting a new one:

![add-users-tab](readmepics/add-users-tab.png)

![add-user-form](readmepics/add-user-form.png)

The library on mobile:

<img src="readmepics/mobile-sops.png" alt="mobile" width="320">
