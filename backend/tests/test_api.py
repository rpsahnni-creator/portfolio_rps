import io
import os

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from server import app

ADMIN_EMAIL = os.environ["ADMIN_EMAIL"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def _login(client, email=ADMIN_EMAIL, password=ADMIN_PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def _auth_headers(client):
    token = _login(client).json()["token"]
    return {"Authorization": f"Bearer {token}"}


# ---------------- Public endpoints ----------------

def test_root(client):
    r = client.get("/api/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_content_has_seeded_defaults(client):
    r = client.get("/api/content")
    assert r.status_code == 200
    body = r.json()
    # Placeholder defaults + every real showcase project, first showcase entry on top.
    from server import DEFAULT_PROJECTS, RETIRED_PROJECT_TITLES, SHOWCASE_PROJECTS, TESTIMONIALS
    assert len(body["projects"]) == len(DEFAULT_PROJECTS) + len(SHOWCASE_PROJECTS)
    assert not {p["t"] for p in body["projects"]} & set(RETIRED_PROJECT_TITLES)
    top = [p["t"] for p in body["projects"][: len(SHOWCASE_PROJECTS)]]
    assert top == [p["title"] for p in SHOWCASE_PROJECTS]
    assert body["projects"][0]["t"] == SHOWCASE_PROJECTS[0]["title"]
    assert len(body["skills"]) == 6
    assert [t["name"] for t in body["testimonials"]] == [t["name"] for t in TESTIMONIALS]
    assert body["resumeUrl"] == ""


def test_admin_endpoints_require_auth(client):
    # Runs before any login in this test's own client, so no stray cookie is set.
    assert client.get("/api/admin/projects").status_code == 401
    assert client.get("/api/admin/skills").status_code == 401
    assert client.get("/api/admin/testimonials").status_code == 401
    assert client.get("/api/admin/enquiries").status_code == 401
    assert client.get("/api/admin/analytics").status_code == 401


# ---------------- Auth ----------------

def test_login_wrong_password(client):
    r = _login(client, password="not-the-password")
    assert r.status_code == 401


def test_login_success_sets_cookie_and_token(client):
    r = _login(client)
    assert r.status_code == 200
    body = r.json()
    assert body["user"]["email"] == ADMIN_EMAIL
    assert body["user"]["role"] == "admin"
    assert "access_token" in r.cookies


def test_auth_me_with_bearer_token(client):
    headers = _auth_headers(client)
    r = client.get("/api/auth/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["email"] == ADMIN_EMAIL


def test_login_lockout_after_five_failures(client):
    # A made-up email so this never touches the real admin account's lockout state.
    victim = "nobody-lockout-test@example.com"
    for _ in range(5):
        r = client.post("/api/auth/login", json={"email": victim, "password": "wrong"})
        assert r.status_code == 401
    r = client.post("/api/auth/login", json={"email": victim, "password": "wrong"})
    assert r.status_code == 429


# ---------------- Admin CRUD: projects ----------------

def test_project_crud(client):
    headers = _auth_headers(client)
    payload = {
        "title": "Test Project", "cat": "web", "desc": "A project created by the test suite.",
        "tech": ["React"], "order": 99,
    }
    r = client.post("/api/admin/projects", json=payload, headers=headers)
    assert r.status_code == 200
    pid = r.json()["id"]

    r = client.get("/api/admin/projects", headers=headers)
    assert any(p["id"] == pid for p in r.json())

    payload["title"] = "Updated Test Project"
    r = client.put(f"/api/admin/projects/{pid}", json=payload, headers=headers)
    assert r.status_code == 200
    r = client.get("/api/admin/projects", headers=headers)
    assert next(p for p in r.json() if p["id"] == pid)["title"] == "Updated Test Project"

    r = client.delete(f"/api/admin/projects/{pid}", headers=headers)
    assert r.status_code == 200
    r = client.get("/api/admin/projects", headers=headers)
    assert all(p["id"] != pid for p in r.json())

    assert client.put(f"/api/admin/projects/{pid}", json=payload, headers=headers).status_code == 404


def test_skill_and_testimonial_crud(client):
    headers = _auth_headers(client)

    r = client.post("/api/admin/skills", json={"name": "Test Skill", "items": ["X"]}, headers=headers)
    sid = r.json()["id"]
    assert client.delete(f"/api/admin/skills/{sid}", headers=headers).status_code == 200

    r = client.post(
        "/api/admin/testimonials",
        json={"text": "Great work overall, would recommend.", "name": "Tester"},
        headers=headers,
    )
    tid = r.json()["id"]
    assert client.delete(f"/api/admin/testimonials/{tid}", headers=headers).status_code == 200


# ---------------- Contact form ----------------

def test_contact_form_then_rate_limit(client):
    headers = _auth_headers(client)
    payload = {"name": "Visitor", "email": "visitor@example.com", "message": "Hello, this is a test enquiry message."}

    for _ in range(5):
        r = client.post("/api/contact", json=payload)
        assert r.status_code == 200
        assert r.json()["emailed"] is False  # no SMTP configured in the test environment

    r = client.post("/api/contact", json=payload)
    assert r.status_code == 429

    r = client.get("/api/admin/enquiries", headers=headers)
    assert len([e for e in r.json() if e["email"] == "visitor@example.com"]) == 5


# ---------------- Tracking + analytics ----------------

def test_track_rejects_bad_path(client):
    r = client.post("/api/track", json={"path": "no-leading-slash", "sid": "s1"})
    assert r.status_code == 400


def test_track_and_analytics(client):
    r = client.post(
        "/api/track", json={"path": "/", "sid": "session-1", "ref": "https://google.com/search"},
        headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS) AppleWebKit Safari/604.1"},
    )
    assert r.status_code == 200

    headers = _auth_headers(client)
    r = client.get("/api/admin/analytics", headers=headers)
    assert r.status_code == 200
    body = r.json()
    for key in ("totalViews", "uniqueSessions", "totalEnquiries", "days", "topReferrers", "devices", "browsers"):
        assert key in body
    assert body["totalViews"] >= 1
    assert any(d["name"] == "Mobile" for d in body["devices"])


# ---------------- File uploads ----------------

def _png_bytes() -> bytes:
    img = Image.new("RGB", (50, 50), (10, 20, 30))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_image_upload_is_optimized_to_webp(client):
    headers = _auth_headers(client)
    r = client.post(
        "/api/admin/files", headers=headers,
        files={"file": ("photo.png", _png_bytes(), "image/png")},
    )
    assert r.status_code == 200
    url = r.json()["url"]

    r = client.get(url)
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/webp"


def test_resume_missing_by_default(client):
    assert client.get("/api/resume").status_code == 404


# ---------------- Contact form edge cases ----------------

def _capture_smtp(monkeypatch):
    import server

    sent = []

    async def fake_send(msg, **kwargs):
        sent.append(msg)

    monkeypatch.setattr(server, "SMTP_HOST", "smtp.test.local")
    monkeypatch.setattr(server.aiosmtplib, "send", fake_send)
    return sent


def test_contact_email_survives_tricky_input(client, monkeypatch):
    sent = _capture_smtp(monkeypatch)
    payload = {
        "name": "Bad\r\nBcc: spam@example.com",
        "email": "client@example.com",
        "phone": "+91 99999 00000",
        "message": "We need a checkout page with card + CVV validation and a seed phrase backup.",
    }
    r = client.post("/api/contact", json=payload, headers={"X-Forwarded-For": "203.0.113.10"})
    assert r.status_code == 200
    assert r.json()["emailed"] is True

    import server

    owner = next(m for m in sent if m["To"] == server.OWNER_EMAIL)
    assert "\n" not in owner["Subject"]
    assert owner["Reply-To"] == "client@example.com"
    assert "+91 99999 00000" in owner.get_body(("html",)).get_content()
    assert any(m["To"] == "client@example.com" for m in sent)


def test_contact_honeypot_is_silently_dropped(client):
    headers = _auth_headers(client)
    payload = {"name": "Bot", "email": "bot@example.com", "message": "Buy cheap followers now!!!", "website": "http://spam"}
    r = client.post("/api/contact", json=payload, headers={"X-Forwarded-For": "203.0.113.11"})
    assert r.status_code == 200
    r = client.get("/api/admin/enquiries", headers=headers)
    assert not any(e["email"] == "bot@example.com" for e in r.json())


# ---------------- Chat history ----------------

def test_chat_history_is_normalized():
    from server import ChatMessage, _normalize_history

    hist = [
        ChatMessage(role="assistant", content="Hi! Ask me anything."),
        ChatMessage(role="user", content="What do you build?"),
        ChatMessage(role="assistant", content="APIs and apps."),
        ChatMessage(role="assistant", content="Also automations."),
    ]
    out = _normalize_history(hist, "Price?")
    assert out[0]["role"] == "user"
    assert [m["role"] for m in out] == ["user", "assistant", "user"]
    assert out[-1]["content"] == "Price?"

    out = _normalize_history([ChatMessage(role="user", content="hello")], "again")
    assert out == [{"role": "user", "content": "hello\n\nagain"}]


# ---------------- Showcase projects ----------------

def test_showcase_project_is_seeded_once_and_stays_deleted(client):
    from server import SHOWCASE_PROJECTS, ProjectIn, seed_showcase

    for p in SHOWCASE_PROJECTS:
        ProjectIn(**{k: v for k, v in p.items() if k != "key"})  # editable in the admin panel as-is

    headers = _auth_headers(client)
    title = SHOWCASE_PROJECTS[0]["title"]
    rows = [p for p in client.get("/api/admin/projects", headers=headers).json() if p["title"] == title]
    assert len(rows) == 1

    assert client.delete(f"/api/admin/projects/{rows[0]['id']}", headers=headers).status_code == 200
    client.portal.call(seed_showcase)  # what the next deploy/restart runs
    rows = [p for p in client.get("/api/admin/projects", headers=headers).json() if p["title"] == title]
    assert rows == []


def test_retired_placeholder_is_removed_once(client):
    from server import RETIRED_PROJECT_TITLES, retire_placeholders

    headers = _auth_headers(client)
    title = RETIRED_PROJECT_TITLES[0]
    payload = {"title": title, "cat": "backend", "desc": "Re-added by hand in the admin panel."}
    pid = client.post("/api/admin/projects", json=payload, headers=headers).json()["id"]

    client.portal.call(retire_placeholders)  # next restart must not delete it again
    titles = [p["title"] for p in client.get("/api/admin/projects", headers=headers).json()]
    assert title in titles
    assert client.delete(f"/api/admin/projects/{pid}", headers=headers).status_code == 200


def test_showcase_sync_updates_live_url_on_existing_rows(client):
    from server import SHOWCASE_PROJECTS, SHOWCASE_SYNC_VERSION, get_pool, seed_showcase

    # An earlier test deletes the first showcase project, so use one that is still there.
    headers = _auth_headers(client)
    present = {r["title"] for r in client.get("/api/admin/projects", headers=headers).json()}
    p = next(x for x in SHOWCASE_PROJECTS if x["live"] and x["title"] in present)

    async def simulate_old_database():
        # A row seeded before the live URL existed, and a database that hasn't run this sync yet.
        pool = get_pool()
        await pool.execute("UPDATE projects SET live='' WHERE title=$1", p["title"])
        await pool.execute("DELETE FROM seed_markers WHERE key=$1", f"showcase-sync:v{SHOWCASE_SYNC_VERSION}")

    client.portal.call(simulate_old_database)
    client.portal.call(seed_showcase)

    headers = _auth_headers(client)
    row = next(r for r in client.get("/api/admin/projects", headers=headers).json() if r["title"] == p["title"])
    assert row["live"] == p["live"]
    assert row["order"] == p["order"]


def test_sample_testimonials_are_replaced_once(client):
    from server import TESTIMONIALS, get_pool, seed_testimonials

    async def simulate_old_database():
        pool = get_pool()
        await pool.execute("DELETE FROM testimonials")
        await pool.execute("DELETE FROM seed_markers WHERE key='testimonials:clients-v1'")
        await pool.execute("INSERT INTO testimonials (id,body,name) VALUES ('old','sample','Ankit V.'), ('own','kept','Added In Admin')")

    client.portal.call(simulate_old_database)
    client.portal.call(seed_testimonials)
    client.portal.call(seed_testimonials)  # a second start must not add anything

    names = [t["name"] for t in client.get("/api/content").json()["testimonials"]]
    assert sorted(names) == sorted(["Added In Admin"] + [t["name"] for t in TESTIMONIALS])
