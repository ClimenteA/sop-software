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
- `make dev` - start the app with hot reload on `http://localhost:3000`;
- `make test` - run the API tests;
- `make test-e2e` - install Chromium if needed and run the Playwright browser tests;
- `CAPTURE_SCREENSHOTS=1 make test-e2e` - also refresh the screenshots in `readmepics/`;
- `make up` - start the app in Docker (go to `sop.softgata.localhost` in the browser);
- `make down` - shutdown docker containers;
- `make logs` - view logs of the webapp;
- check `Makefile` for more shortcuts.

The SQLite database and uploaded files live under `DATA_PATH` (`./data` by default,
`/home/storage` in Docker). The database is created automatically on startup.

On deploy make sure to update `.env` with a strong `SECRET` and update `Caddyfile.deploy`.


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
