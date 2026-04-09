import React, { useEffect, useState } from "react";
import { Button } from "../components/ui/button";
import ConfirmDialog from "../components/ConfirmDialog";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import NewPlaylistModal from "../components/NewPlaylistModal";

interface Playlist {
  id: number;
  name: string;
  url: string;
  username: string;
  password?: string;
}

const PlaylistsList: React.FC = () => {
  const [playlists, setPlaylists] = useState<Playlist[]>([]);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editData, setEditData] = useState<Partial<Playlist>>({});
  const [deleteId, setDeleteId] = useState<number | null>(null);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [showPasswordField, setShowPasswordField] = useState(false);
  const [statusMap, setStatusMap] = useState<Record<number, string>>({});

  useEffect(() => {
    fetch("http://localhost:8000/auth/playlists")
      .then(res => res.json())
      .then(setPlaylists);
  }, []);

  useEffect(() => {
    const stored: Record<string, string> = JSON.parse(localStorage.getItem('playlist_status') || '{}');
    setStatusMap(stored);
  }, []);

  const handleEdit = (playlist: Playlist) => {
    setEditingId(playlist.id);
    setEditData(playlist);
  };

  const handleEditSave = async () => {
    if (!editingId) return;
    const payload: any = {};
    if (editData.name) payload.name = editData.name;
    if (editData.url) payload.url = editData.url;
    if (editData.username) payload.username = editData.username;
    if (editData.password) payload.password = editData.password;
    try {
      const res = await fetch(`http://localhost:8000/auth/playlists/${editingId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error('Failed to update');
      const updated = await res.json();
      setPlaylists(prev => prev.map(p => p.id === updated.id ? updated : p));
      setEditingId(null);
      setEditData({});
    } catch (e) {
      console.error(e);
      alert('Failed to update playlist');
    }
  };

  const handleDelete = async () => {
    if (!deleteId) return;
    try {
      const res = await fetch(`http://localhost:8000/auth/playlists/${deleteId}`, { method: "DELETE" });
      if (!res.ok) throw new Error('Delete failed');
      setPlaylists(prev => prev.filter(p => p.id !== deleteId));
      setDeleteId(null);
      setConfirmOpen(false);
    } catch (e) {
      console.error(e);
      alert('Failed to delete playlist');
    }
  };

  return (
    <div className="mt-6">
      <h3 className="text-lg font-bold mb-4">Available Playlists</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        <div className="border rounded p-4 flex flex-col gap-2 bg-card items-center justify-center cursor-pointer" onClick={() => setShowNew(true)}>
          <div className="text-2xl font-bold">+</div>
          <div>Add Playlist</div>
        </div>
        {playlists.map(pl => (
          <div key={pl.id} className="border rounded p-4 flex flex-col gap-2 bg-card relative">
            <div className="absolute top-2 right-2">
              <span className={`inline-block w-3 h-3 rounded-full ${statusMap[pl.id] === 'Connected' ? 'bg-green-500' : statusMap[pl.id] === 'Disconnected' ? 'bg-red-500' : 'bg-yellow-400'}`} title={statusMap[pl.id] || 'Unknown'} />
            </div>
            {editingId === pl.id ? (
              <div className="space-y-2">
                <Label>Name</Label>
                <Input value={editData.name || ""} onChange={e => setEditData(ed => ({ ...ed, name: e.target.value }))} />
                <Label>URL</Label>
                <Input value={editData.url || ""} onChange={e => setEditData(ed => ({ ...ed, url: e.target.value }))} />
                <Label>Username</Label>
                <Input value={editData.username || ""} onChange={e => setEditData(ed => ({ ...ed, username: e.target.value }))} />
                <Label>Password</Label>
                <div className="flex items-center gap-2">
                  <Input type={showPasswordField ? "text" : "password"} value={editData.password || ""} onChange={e => setEditData(ed => ({ ...ed, password: e.target.value }))} />
                  <button type="button" className="text-sm text-muted-foreground" onClick={() => setShowPasswordField(s => !s)}>{showPasswordField ? "Hide" : "Show"}</button>
                </div>
                <div className="flex gap-2 mt-2">
                  <Button onClick={handleEditSave}>Save</Button>
                  <Button variant="secondary" onClick={() => setEditingId(null)}>Cancel</Button>
                </div>
              </div>
            ) : (
              <>
                <div><b>Name:</b> {pl.name}</div>
                <div><b>URL:</b> {pl.url}</div>
                <div><b>Username:</b> {pl.username}</div>
                <div className="flex gap-2 mt-2">
                  <Button onClick={() => handleEdit(pl)}>Edit</Button>
                  <Button variant="destructive" onClick={() => { setDeleteId(pl.id); setConfirmOpen(true); }}>Delete</Button>
                  <Button onClick={() => window.location.href = `/dashboard?playlistId=${pl.id}`}>Use</Button>
                  <Button variant="secondary" onClick={async () => {
                    // test connection
                    try {
                      const res = await fetch('http://localhost:8000/auth/test', {
                        method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({url: pl.url, username: pl.username, password: pl.password})
                      });
                      const data = await res.json();
                      const status = data.connected ? 'Connected' : 'Disconnected';
                      setStatusMap(s => { const ns = {...s, [pl.id]: status}; localStorage.setItem('playlist_status', JSON.stringify(ns)); return ns; });
                    } catch (e) { console.error(e); alert('Test failed'); }
                  }}>Test</Button>
                </div>
              </>
            )}
          </div>
        ))}
      </div>
      <ConfirmDialog
        open={confirmOpen}
        title="Delete Playlist"
        description="Are you sure you want to delete this playlist? This action cannot be undone."
        onConfirm={handleDelete}
        onCancel={() => { setConfirmOpen(false); setDeleteId(null); }}
      />

      {showNew && <NewPlaylistModal onClose={() => setShowNew(false)} onCreated={() => { setShowNew(false); fetch("http://localhost:8000/auth/playlists").then(r=>r.json()).then(setPlaylists); }} />}
    </div>
  );
};

export default PlaylistsList;
