
import React from "react";
import PlaylistsList from "./PlaylistsList";

const Login: React.FC = () => {
  return (
    <div className="min-h-screen bg-background p-6">
      <header className="mb-6">
        <h1 className="text-3xl font-bold">IPTV Playlists</h1>
        <p className="text-sm text-muted-foreground">Manage your Xtream playlists and choose one to use.</p>
      </header>

      <main className="w-full">
        <PlaylistsList />
      </main>
    </div>
  );
};

export default Login;
