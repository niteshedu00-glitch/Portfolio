import { useEffect, useState } from "react";
import { adminApi } from "../services/api-client.js";

const SECTIONS = {
  projects: {
    label: "Projects",
    singular: "project",
    fields: [
      ["name", "Project name"],
      ["summary", "Description", "textarea"],
      ["technologies", "Technologies (comma separated)"],
      ["demo_url", "Demo URL"],
      ["source_url", "Source code URL"],
      ["sort_order", "Display order", "number"],
    ],
    blank: (order) => ({
      name: "",
      summary: "",
      technologies: "",
      demo_url: "",
      source_url: "",
      sort_order: order,
    }),
    toPayload: (record) => ({
      ...record,
      technologies: record.technologies
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
      demo_url: record.demo_url.trim() || null,
      source_url: record.source_url.trim() || null,
      sort_order: Number(record.sort_order),
    }),
    fromRecord: (record) => ({
      ...record,
      technologies: record.technologies.join(", "),
      demo_url: record.demo_url || "",
      source_url: record.source_url || "",
      sort_order: record.sort_order ?? 0,
    }),
  },
  experience: {
    label: "Experience",
    singular: "experience item",
    fields: [
      ["role", "Role"],
      ["organization", "Organization"],
      ["period", "Period"],
      ["details", "Details", "textarea"],
      ["sort_order", "Display order", "number"],
    ],
    blank: (order) => ({
      role: "",
      organization: "",
      period: "",
      details: "",
      sort_order: order,
    }),
    toPayload: (record) => ({ ...record, sort_order: Number(record.sort_order) }),
    fromRecord: (record) => ({ ...record, sort_order: record.sort_order ?? 0 }),
  },
  skills: {
    label: "Skills",
    singular: "skill",
    fields: [
      ["name", "Skill"],
      ["category", "Category"],
      ["sort_order", "Display order", "number"],
    ],
    blank: (order) => ({ name: "", category: "Other", sort_order: order }),
    toPayload: (record) => ({ ...record, sort_order: Number(record.sort_order) }),
    fromRecord: (record) => ({
      ...record,
      category: record.category || "Other",
      sort_order: record.sort_order ?? 0,
    }),
  },
};

function messageFrom(error) {
  return error.message || "Something went wrong. Please try again.";
}

export default function AdminPage() {
  const [session, setSession] = useState(null);
  const [checking, setChecking] = useState(true);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [section, setSection] = useState("projects");
  const [records, setRecords] = useState([]);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState({ kind: "", text: "" });
  const [sessionError, setSessionError] = useState("");

  const loadRecords = async (target = section) => {
    setBusy(true);
    setNotice({ kind: "", text: "" });
    try {
      setRecords((await adminApi.list(target)).map(SECTIONS[target].fromRecord));
    } catch (error) {
      setNotice({ kind: "error", text: messageFrom(error) });
      if (error.status === 401) setSession((current) => ({ ...current, authenticated: false }));
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    adminApi
      .getSession()
      .then((result) => {
        setSession(result);
        setSessionError("");
      })
      .catch((error) => setSessionError(messageFrom(error)))
      .finally(() => setChecking(false));
  }, []);

  useEffect(() => {
    if (session?.authenticated) loadRecords(section);
  }, [session?.authenticated, section]);

  const handleLogin = async (event) => {
    event.preventDefault();
    setBusy(true);
    setNotice({ kind: "", text: "" });
    try {
      await adminApi.login({ username, password });
      setPassword("");
      setSession({ configured: true, authenticated: true });
    } catch (error) {
      setNotice({ kind: "error", text: messageFrom(error) });
    } finally {
      setBusy(false);
    }
  };

  const handleLogout = async () => {
    setBusy(true);
    try {
      await adminApi.logout();
      setSession({ configured: true, authenticated: false });
      setRecords([]);
      setNotice({ kind: "", text: "" });
    } catch (error) {
      setNotice({ kind: "error", text: messageFrom(error) });
    } finally {
      setBusy(false);
    }
  };

  const addRecord = () => {
    const blank = SECTIONS[section].blank(records.length + 1);
    setRecords((current) => [...current, { ...blank, id: null }]);
  };

  const changeRecord = (recordIndex, key, value) => {
    setRecords((current) =>
      current.map((record, index) =>
        index === recordIndex ? { ...record, [key]: value } : record,
      ),
    );
  };

  const saveRecord = async (record) => {
    setBusy(true);
    setNotice({ kind: "", text: "" });
    try {
      const payload = SECTIONS[section].toPayload(record);
      if (record.id) await adminApi.update(section, record.id, payload);
      else await adminApi.create(section, payload);
      setNotice({ kind: "success", text: `${SECTIONS[section].singular} saved.` });
      await loadRecords(section);
    } catch (error) {
      setNotice({ kind: "error", text: messageFrom(error) });
    } finally {
      setBusy(false);
    }
  };

  const deleteRecord = async (record) => {
    if (!record.id) {
      setRecords((current) => current.filter((item) => item !== record));
      return;
    }
    if (!window.confirm("Delete this item from the public portfolio?")) return;
    setBusy(true);
    setNotice({ kind: "", text: "" });
    try {
      await adminApi.remove(section, record.id);
      setNotice({ kind: "success", text: "Item deleted." });
      await loadRecords(section);
    } catch (error) {
      setNotice({ kind: "error", text: messageFrom(error) });
    } finally {
      setBusy(false);
    }
  };

  if (checking) {
    return <main className="admin-screen"><p className="admin-muted">Checking admin access…</p></main>;
  }

  if (!session?.authenticated) {
    return (
      <main className="admin-screen">
        <a className="admin-brand" href="/">NV<span>.</span></a>
        <form className="admin-login" onSubmit={handleLogin}>
          <p className="admin-kicker">PRIVATE PORTFOLIO AREA</p>
          <h1>Admin sign in</h1>
          <p className="admin-muted">Sign in to manage the portfolio content.</p>
          {sessionError && (
            <p className="admin-notice error" role="alert">
              Could not check admin access: {sessionError}. Make sure the API and
              database services are running, then reload this page.
            </p>
          )}
          {session && !session.configured && (
            <p className="admin-notice error" role="alert">
              Admin access is not configured. Set ADMIN_USERNAME, ADMIN_PASSWORD,
              and ADMIN_SESSION_SECRET on the server.
            </p>
          )}
          <label>
            Username
            <input
              autoComplete="username"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              autoComplete="current-password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </label>
          {notice.text && <p className="admin-notice error" role="alert">{notice.text}</p>}
          <button className="admin-button primary" disabled={busy || !session?.configured}>
            {busy ? "Signing in…" : "Sign in"}
          </button>
          <a className="admin-back-link" href="/">← Back to portfolio</a>
        </form>
      </main>
    );
  }

  return (
    <main className="admin-screen admin-dashboard">
      <header className="admin-topbar">
        <a className="admin-brand" href="/">NV<span>.</span></a>
        <div>
          <a className="admin-back-link" href="/">View portfolio ↗</a>
          <button className="admin-button secondary" disabled={busy} onClick={handleLogout} type="button">
            Sign out
          </button>
        </div>
      </header>
      <section className="admin-content">
        <p className="admin-kicker">OWNER DASHBOARD</p>
        <h1>Manage your portfolio</h1>
        <p className="admin-muted">Changes are saved to the database and appear on the public portfolio.</p>
        <nav className="admin-tabs" aria-label="Content type">
          {Object.entries(SECTIONS).map(([key, value]) => (
            <button
              aria-current={section === key ? "page" : undefined}
              className={section === key ? "active" : ""}
              key={key}
              onClick={() => setSection(key)}
              type="button"
            >
              {value.label}
            </button>
          ))}
        </nav>
        {notice.text && <p className={`admin-notice ${notice.kind}`} role="status">{notice.text}</p>}
        <div className="admin-list-heading">
          <h2>{SECTIONS[section].label}</h2>
          <button className="admin-button primary" disabled={busy} onClick={addRecord} type="button">
            + Add {SECTIONS[section].singular}
          </button>
        </div>
        {busy && records.length === 0 ? (
          <p className="admin-muted">Loading saved content…</p>
        ) : records.length === 0 ? (
          <p className="admin-empty">Nothing here yet. Add your first item above.</p>
        ) : (
          <div className="admin-record-list">
            {records.map((record, index) => (
              <article className="admin-record" key={record.id ?? `new-${index}`}>
                <div className="admin-record-title">
                  <span>{record.id ? `#${record.id}` : "NEW ITEM"}</span>
                  {record.id && <button className="admin-delete" disabled={busy} onClick={() => deleteRecord(record)} type="button">Delete</button>}
                </div>
                <div className="admin-fields">
                  {SECTIONS[section].fields.map(([key, label, type]) => {
                    const Field = type === "textarea" ? "textarea" : "input";
                    return (
                      <label className={type === "textarea" ? "wide" : ""} key={key}>
                        {label}
                        <Field
                          maxLength={key === "summary" || key === "details" ? 5000 : 500}
                          min={type === "number" ? 0 : undefined}
                          type={type === "number" ? "number" : "text"}
                          value={record[key] ?? ""}
                          onChange={(event) => changeRecord(index, key, event.target.value)}
                        />
                      </label>
                    );
                  })}
                </div>
                <button className="admin-button primary" disabled={busy} onClick={() => saveRecord(record)} type="button">
                  Save changes
                </button>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
