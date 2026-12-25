import { useEffect, useState } from "react";
import { fetchHealth, type Health } from "./api/client";
import { logout, navigation, resumeUrl } from "./api/session";
import { SessionGate, useCurrentUser } from "./SessionGate";

function AuthenticatedShell() {
  const user = useCurrentUser();
  const [health, setHealth] = useState<Health | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    fetchHealth(controller.signal)
      .then(setHealth)
      .catch(() => undefined);
    return () => controller.abort();
  }, []);

  const handleSignOut = () => {
    logout()
      .catch(() => undefined)
      .finally(() => navigation.assign(resumeUrl("/")));
  };

  return (
    <>
      <header className="shell-header">
        <p className="shell-brand">Project Template</p>
        <button className="shell-button" type="button" onClick={handleSignOut}>
          Sign out
        </button>
      </header>
      <main className="shell-main" id="main">
        <section className="shell-card" aria-labelledby="welcome-heading">
          <h1 id="welcome-heading">Signed in</h1>
          <p className="shell-meta">{user?.email ?? user?.sub}</p>
          {health && (
            <p className="shell-meta">
              API {health.version} ({health.environment}, {health.auth_mode})
            </p>
          )}
        </section>
      </main>
    </>
  );
}

export function App() {
  return (
    <SessionGate>
      <AuthenticatedShell />
    </SessionGate>
  );
}
