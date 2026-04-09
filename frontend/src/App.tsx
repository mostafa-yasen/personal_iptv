import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Playlist from './pages/Playlist';
import Player from './pages/Player';
import Favorites from './pages/Favorites';
import StreamDetails from './pages/StreamDetails';

const App: React.FC = () => {
  return (
    <Routes>
      <Route path="/" element={<Login />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/playlist" element={<Playlist />} />
      <Route path="/player" element={<Player />} />
      <Route path="/favorites" element={<Favorites />} />
      <Route path="/stream-details" element={<StreamDetails />} />
    </Routes>
  );
};

export default App;
