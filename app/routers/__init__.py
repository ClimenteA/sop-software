from app.routers import legal, sops, users

routers = [users.router, sops.router, legal.router]
