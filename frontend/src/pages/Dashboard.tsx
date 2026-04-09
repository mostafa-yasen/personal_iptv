import React, { useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { Card } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { useSession } from "../context/SessionContext";

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { session, setSession } = useSession();
  const playlistId = searchParams.get("playlistId");

  useEffect(() => {
    if (playlistId && !session.playlistId) {
      fetch(`http://localhost:8000/auth/playlists`)
        .then(res => res.json())
        .then(playlists => {
          const playlist = playlists.find((p: any) => p.id === parseInt(playlistId));
          if (playlist) {
            setSession({
              playlistId: playlist.id,
              username: playlist.username,
              url: playlist.url,
              playlistName: playlist.name,
            });
          }
        });
    }
  }, [playlistId, session.playlistId, setSession]);

  return (
    <div className="flex items-center justify-center min-h-screen bg-background">
      <Card className="w-full max-w-md p-8 flex flex-col gap-6 items-center">
        <h2 className="text-2xl font-bold mb-4">What do you want to watch?</h2>
        {session.playlistName && (
          <p className="text-sm text-muted-foreground">Using: {session.playlistName}</p>
        )}
        <Button className="w-full" onClick={() => navigate("/playlist?type=vod")}>Movies (VOD)</Button>
        <Button className="w-full" onClick={() => navigate("/playlist?type=series")}>Series</Button>
        <Button className="w-full" onClick={() => navigate("/playlist?type=live")}>Live TV</Button>
        <Button variant="secondary" className="w-full" onClick={() => navigate("/")}>Back to Playlists</Button>
      </Card>
    </div>
  );
};

export default Dashboard;
