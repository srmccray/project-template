import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { fetchSession, logout, navigation, onSessionLost, resumeUrl, type UserSession } from "./api/session";

type GateState =
  | { kind: "checking" }
  | { kind: "authenticated"; user: UserSession }
  | { kind: "signing-in" }
  | { kind: "refused" }
  | { kind: "unavailable" };

const UserContext = createContext<UserSession | null>(null);

export function useCurrentUser(): UserSession | null {
  return useContext(UserContext);
}

export function SessionGate({ children }: { children: ReactNode }) {
  const [state, setState] = useState<GateState>({ kind: "checking" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let live = true;
    fetchSession()
      .then((session) => {
        if (!live) return;
        if (session.kind === "authenticated") {
          return setState({ kind: "authenticated", user: session.user });
        }
        if (session.kind === "refused") return setState({ kind: "refused" });
        setState({ kind: "signing-in" });
        navigation.assign(resumeUrl());
      })
      .catch(() => live && setState({ kind: "unavailable" }));
    return () => {
      live = false;
    };
  }, [attempt]);

  const open = state.kind === "authenticated";
  useEffect(() => {
    if (!open) return;
    return onSessionLost(() => {
      setState({ kind: "signing-in" });
      navigation.assign(resumeUrl());
    });
  }, [open]);

  if (state.kind === "authenticated") {
    return <UserContext.Provider value={state.user}>{children}</UserContext.Provider>;
  }
  if (state.kind === "refused") {
    const signOut = () => {
      logout()
        .catch(() => undefined)
        .finally(() => navigation.assign(resumeUrl("/")));
    };
    return (
      <GateCard title="Access denied">
        <p>This account is not permitted to access this service.</p>
        <button className="shell-button" type="button" onClick={signOut}>
          Sign out
        </button>
      </GateCard>
    );
  }
  if (state.kind === "unavailable") {
    return (
      <GateCard title="Service unavailable">
        <p>The authentication service did not respond.</p>
        <button className="shell-button" type="button" onClick={() => setAttempt((n) => n + 1)}>
          Retry
        </button>
      </GateCard>
    );
  }
  return (
    <GateCard title="Signing you in…">
      <p role="status">Taking you to sign-in.</p>
    </GateCard>
  );
}

function GateCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <main className="shell-main" id="main">
      <section className="shell-card" aria-labelledby="gate-heading">
        <h1 id="gate-heading">{title}</h1>
        {children}
      </section>
    </main>
  );
}
