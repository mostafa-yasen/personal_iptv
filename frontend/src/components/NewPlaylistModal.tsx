import React, { useState } from "react";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Button } from "../components/ui/button";

const NewPlaylistModal: React.FC<{ onClose: () => void; onCreated: () => void }> = ({ onClose, onCreated }) => {
  const [url, setUrl] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  const handleCreate = async () => {
    try {
      const res = await fetch(`http://localhost:8000/auth/login?` + new URLSearchParams({ url, username, password, playlist_name: name }), { method: 'POST' });
      if (!res.ok) throw new Error('Create failed');
      onCreated();
    } catch (e) {
      console.error(e);
      alert('Failed to create playlist');
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-900 p-6 rounded shadow-lg w-full max-w-md">
        <h3 className="text-lg font-bold mb-2">Add Playlist</h3>
        <div className="space-y-3">
          <div>
            <Label>Playlist Name</Label>
            <Input value={name} onChange={e=>setName(e.target.value)} />
          </div>
          <div>
            <Label>URL</Label>
            <Input value={url} onChange={e=>setUrl(e.target.value)} />
          </div>
          <div>
            <Label>Username</Label>
            <Input value={username} onChange={e=>setUsername(e.target.value)} />
          </div>
          <div>
            <Label>Password</Label>
            <div className="flex items-center gap-2">
              <Input value={password} type={showPassword ? "text" : "password"} onChange={e=>setPassword(e.target.value)} />
              <button type="button" className="text-sm text-muted-foreground" onClick={() => setShowPassword(s => !s)}>{showPassword ? "Hide" : "Show"}</button>
            </div>
          </div>
        </div>
        <div className="flex gap-2 mt-4 justify-end">
          <Button onClick={onClose}>Cancel</Button>
          <Button onClick={handleCreate}>Create</Button>
        </div>
      </div>
    </div>
  )
}

export default NewPlaylistModal;
