import React, { createContext, useContext, useState, ReactNode } from "react";

interface Session {
  playlistId: number | null;
  username: string;
  url: string;
  playlistName: string;
}

interface SessionContextType {
  session: Session;
  setSession: (session: Session) => void;
}

const defaultSession: Session = {
  playlistId: null,
  username: "",
  url: "",
  playlistName: "",
};

const SessionContext = createContext<SessionContextType | undefined>(undefined);

export const useSession = () => {
  const ctx = useContext(SessionContext);
  if (!ctx) throw new Error("useSession must be used within a SessionProvider");
  return ctx;
};

export const SessionProvider = ({ children }: { children: ReactNode }) => {
  const [session, setSession] = useState<Session>(defaultSession);
  return (
    <SessionContext.Provider value={{ session, setSession }}>
      {children}
    </SessionContext.Provider>
  );
};
