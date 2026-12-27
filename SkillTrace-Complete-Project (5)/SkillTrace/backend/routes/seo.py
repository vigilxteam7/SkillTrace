"""Crawler-facing files: robots.txt and sitemap.xml.

Only public pages are listed. Authenticated areas are excluded and additionally
disallowed in robots.txt, because every one of them requires a signed-in user.
"""
from __future__ import annotations

from flask import Blueprint, Response, request, url_for

bp = Blueprint("seo", __name__)

# Public routes only — these render for anonymous visitors.
PUBLIC_ENDPOINTS = ("dashboard.landing", "auth.login", "auth.register")

# Areas that exist only behind authentication.
PRIVATE_PREFIXES = (
    "/dashboard", "/start", "/discover", "/assess", "/challenges", "/evidence",
    "/profile", "/roadmap", "/mentors", "/opportunities", "/collaborators",
    "/settings", "/mentor", "/healthz",
)


@bp.get("/robots.txt")
def robots():
    lines = ["User-agent: *", "Allow: /", "Allow: /static/", ""]
    lines += [f"Disallow: {prefix}" for prefix in PRIVATE_PREFIXES]
    lines += ["", f"Sitemap: {request.url_root.rstrip('/')}/sitemap.xml", ""]
    return Response("\n".join(lines), mimetype="text/plain")


@bp.get("/sitemap.xml")
def sitemap():
    root = request.url_root.rstrip("/")
    urls = [f"{root}{url_for(endpoint)}" for endpoint in PUBLIC_ENDPOINTS]
    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    body += [
        f"  <url><loc>{url}</loc><changefreq>monthly</changefreq><priority>"
        f"{'1.0' if url.endswith('/') else '0.8'}</priority></url>"
        for url in urls
    ]
    body.append("</urlset>")
    return Response("\n".join(body), mimetype="application/xml")
