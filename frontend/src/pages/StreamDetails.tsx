import React, { useEffect, useMemo, useState } from "react";
import { useLocation, useNavigate, useSearchParams } from "react-router-dom";
import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
import { useSession } from "../context/SessionContext";
import { fetchWithCache } from "../utils/cache";

interface Stream {
  stream_id?: number;
  num?: number;
  name: string;
  stream_icon?: string;
  stream_type?: string;
  category_id?: string;
  category_name?: string;
  series_id?: number;
  cover?: string;
  plot?: string;
  description?: string;
  rating?: string;
  duration?: string;
  genre?: string;
  actors?: string;
  director?: string;
}

interface Episode {
  id: string;
  title: string;
  description?: string;
  runtime?: string;
  release?: string;
  streamId?: number | string;
  seasonId: string;
}

interface Season {
  id: string;
  name: string;
  description?: string;
  episodes: Episode[];
}

const normalizeEpisode = (raw: any, fallbackSeason?: string | null, idx = 0): Episode => {
  const seasonId = String(raw.season_id ?? raw.season ?? raw.season_number ?? raw.season_title ?? fallbackSeason ?? "1");
  const title = raw.episode_title ?? raw.title ?? raw.name ?? `Episode ${idx + 1}`;
  return {
    id: String(raw.episode_id ?? raw.id ?? idx + 1),
    title,
    description: raw.plot ?? raw.description ?? raw.overview,
    runtime: raw.duration ?? raw.runtime,
    release: raw.release ?? raw.first_aired,
    streamId: raw.id, // Use episode id for Xtream Codes
    seasonId: seasonId || "1",
    container_extension: raw.container_extension // Pass extension for playback
  };
};

const extractEpisodeArray = (source?: any): any[] => {
  if (!source) return [];
  if (Array.isArray(source)) return source;
  const keys = ["episodes", "episode", "items", "entries", "list", "stream_list", "episodes_list"];
  for (const key of keys) {
    if (Array.isArray(source[key])) {
      return source[key];
    }
  }
  return [];
};

// Robustly normalize Xtream Codes series info, handling all real-world edge cases
const buildSeasons = (payload?: any): Season[] => {
  if (!payload) return [];
  const seasons: Season[] = [];

  // Helper to add a season if not already present
  const appendSeason = (id: string, name: string, episodes: Episode[], description?: string) => {
    const cleanedId = id || "1";
    if (!episodes.length && seasons.some(season => season.id === cleanedId)) return;
    seasons.push({ id: cleanedId, name, description, episodes });
  };

  // 1. Try the canonical Xtream Codes format: { seasons: [...], episodes: { [seasonNum]: [...] } }
  if (Array.isArray(payload.seasons) && payload.episodes && typeof payload.episodes === "object") {
    payload.seasons.forEach((seasonRaw: any, idx: number) => {
      const seasonId = String(seasonRaw.season_number ?? seasonRaw.season_id ?? seasonRaw.id ?? idx + 1);
      const seasonName = seasonRaw.name ?? seasonRaw.season_name ?? `Season ${seasonId}`;
      // Episodes for this season
      const episodesRaw = Array.isArray(payload.episodes[seasonId]) ? payload.episodes[seasonId] : [];
      const normalized = episodesRaw.map((ep: any, epIdx: number) => normalizeEpisode(ep, seasonId, epIdx));
      appendSeason(seasonId, seasonName, normalized, seasonRaw.description ?? seasonRaw.plot);
    });
  }

  // 2. If no seasons, but episodes is a map (keyed by season number as string)
  if (!seasons.length && payload.episodes && typeof payload.episodes === "object") {
    Object.entries(payload.episodes).forEach(([seasonId, episodesRaw]: [string, any[]], idx) => {
      const normalized = (episodesRaw || []).map((ep: any, epIdx: number) => normalizeEpisode(ep, seasonId, epIdx));
      appendSeason(seasonId, `Season ${seasonId}`, normalized);
    });
  }

  // 3. Fallback: try to group all episodes by season_number or default to "1"
  if (!seasons.length && Array.isArray(payload.episodes)) {
    const grouped: Record<string, Episode[]> = {};
    payload.episodes.forEach((ep: any, idx: number) => {
      const seasonId = String(ep.season_number ?? ep.season_id ?? ep.season ?? "1");
      if (!grouped[seasonId]) grouped[seasonId] = [];
      grouped[seasonId].push(normalizeEpisode(ep, seasonId, idx));
    });
    Object.entries(grouped).forEach(([seasonId, episodes]) => {
      appendSeason(seasonId, `Season ${seasonId}`, episodes);
    });
  }

  // 4. Try legacy/fallback keys (season, seasons, info.seasons, etc)
  const tryLegacy = (obj: any) => {
    if (Array.isArray(obj?.seasons) && obj?.seasons.length) {
      obj.seasons.forEach((seasonRaw: any, idx: number) => {
        const seasonId = String(seasonRaw.season_number ?? seasonRaw.season_id ?? seasonRaw.id ?? idx + 1);
        const seasonName = seasonRaw.name ?? seasonRaw.season_name ?? `Season ${seasonId}`;
        const episodesRaw = extractEpisodeArray(seasonRaw);
        const normalized = episodesRaw.map((ep: any, epIdx: number) => normalizeEpisode(ep, seasonId, epIdx));
        appendSeason(seasonId, seasonName, normalized, seasonRaw.description ?? seasonRaw.plot);
      });
    } else if (obj?.episodes && Array.isArray(obj.episodes)) {
      // Flat episode list, group by season_number
      const grouped: Record<string, Episode[]> = {};
      obj.episodes.forEach((ep: any, idx: number) => {
        const seasonId = String(ep.season_number ?? ep.season_id ?? ep.season ?? "1");
        if (!grouped[seasonId]) grouped[seasonId] = [];
        grouped[seasonId].push(normalizeEpisode(ep, seasonId, idx));
      });
      Object.entries(grouped).forEach(([seasonId, episodes]) => {
        appendSeason(seasonId, `Season ${seasonId}`, episodes);
      });
    }
  };
  if (!seasons.length) tryLegacy(payload);
  if (!seasons.length) tryLegacy(payload.info);

  // 5. Last resort: try to extract any episode array and group by seasonId
  if (!seasons.length) {
    const fallbackSources = [payload, payload?.info, payload?.data, payload?.series_info];
    for (const source of fallbackSources) {
      const fallbackEpisodes = extractEpisodeArray(source);
      if (fallbackEpisodes.length) {
        const grouped: Record<string, Episode[]> = {};
        fallbackEpisodes.forEach((episode: any, idx: number) => {
          const normalized = normalizeEpisode(episode, null, idx);
          const target = normalized.seasonId || "1";
          if (!grouped[target]) grouped[target] = [];
          grouped[target].push(normalized);
        });
        Object.entries(grouped).forEach(([seasonId, episodes]) => {
          appendSeason(seasonId, `Season ${seasonId}`, episodes);
        });
        break;
      }
    }
  }

  return seasons;
};

const StreamDetails: React.FC = () => {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { session } = useSession();
  const [streamMeta, setStreamMeta] = useState<Stream | null>((location.state as any)?.stream ?? null);
  const [seriesInfo, setSeriesInfo] = useState<any>(null);
  const [seasons, setSeasons] = useState<Season[]>([]);
  const [selectedSeason, setSelectedSeason] = useState<Season["id"]>("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [refreshedAt, setRefreshedAt] = useState(new Date().toISOString());

  const streamType = searchParams.get("type") || "series";
  const streamId = searchParams.get("id");

  useEffect(() => {
    if (!streamMeta && streamId && session.playlistId) {
      const loadStreamMeta = async () => {
        try {
          const endpoint = `http://localhost:8000/xtream/${streamType}/${session.playlistId}`;
          const data = await fetchWithCache(endpoint);
          const candidate = (data || []).find((item: Stream) => {
            const id = item.series_id || item.stream_id || item.num;
            return String(id) === String(streamId);
          });
          if (candidate) {
            setStreamMeta(candidate);
          }
        } catch (fetchError) {
          console.warn("Stream metadata fetch failed", fetchError);
        }
      };
      loadStreamMeta();
    }
  }, [streamId, session.playlistId, streamMeta, streamType]);

  useEffect(() => {
    if (streamType !== "series" || !streamId || !session.playlistId) {
      return;
    }

    setLoading(true);
    const fetchSeriesInfo = async () => {
      try {
        const endpoint = `http://localhost:8000/xtream/series/info/${session.playlistId}/${streamId}`;
        const data = await fetchWithCache(endpoint);
        setSeriesInfo(data);
        const normalized = buildSeasons(data);
        setSeasons(normalized);
        if (normalized.length) {
          setSelectedSeason(normalized[0].id);
        }
        setRefreshedAt(new Date().toISOString());
      } catch (fetchError: any) {
        setError(fetchError.message || "Failed to load series details.");
      } finally {
        setLoading(false);
      }
    };

    fetchSeriesInfo();
  }, [session.playlistId, streamId, streamType]);

  const seasonOptions = useMemo(() => seasons, [seasons]);
  const episodes = useMemo(() => {
    return seasons.find(season => season.id === selectedSeason)?.episodes ?? [];
  }, [selectedSeason, seasons]);

  const handleSeasonChange = (event: React.ChangeEvent<HTMLSelectElement>) => {
    setSelectedSeason(event.target.value);
  };

  const handleEpisodePlay = (episode: Episode) => {
    const targetStream = episode.streamId || streamId;
    const extension = episode.container_extension || "m3u8";
    console.log(`[StreamDetails] Playing episode - streamId: ${targetStream}, extension: ${extension}, episode:`, episode);
    if (targetStream) {
      navigate(`/player?id=${targetStream}&type=series&extension=${extension}`);
    } else {
      console.warn("[StreamDetails] No stream ID found for episode:", episode);
    }
  };

  const handlePlayStream = () => {
    const targetId = streamMeta?.series_id || streamMeta?.stream_id || streamMeta?.num || streamId;
    console.log(`[StreamDetails] Playing main stream - ID: ${targetId}, Type: ${streamType}`);
    if (targetId) {
      navigate(`/player?id=${targetId}&type=${streamType === "series" ? "series" : streamType}`);
    }
  };

  const title = streamMeta?.name || seriesInfo?.info?.name || seriesInfo?.info?.title || "Stream Details";
  const summary = streamMeta?.description || streamMeta?.plot || seriesInfo?.info?.plot || "No synopsis available.";
  const metadataLabels = [
    streamMeta?.rating && `Rating: ${streamMeta.rating}`,
    streamMeta?.duration && `Duration: ${streamMeta.duration}`,
    streamMeta?.genre && streamMeta.genre,
    streamMeta?.actors && `Cast: ${streamMeta.actors}`,
  ].filter(Boolean) as string[];

  return (
    <div className="min-h-screen bg-background p-6">
      <Card className="w-full max-w-5xl mx-auto p-6 space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-3xl font-bold">{title}</h2>
            <p className="text-sm text-muted-foreground">Snapshot: {new Date(refreshedAt).toLocaleString()}</p>
          </div>
          <Button variant="secondary" onClick={() => navigate(-1)}>Back</Button>
        </div>

        {loading && <p className="text-center py-6">Loading series seasons and episodes...</p>}
        {error && <p className="text-center text-red-500">{error}</p>}

        <div className="flex flex-col gap-4">
          <div className="flex gap-4">
            {(streamMeta?.stream_icon || streamMeta?.cover) && (
              <img
                src={streamMeta.stream_icon || streamMeta.cover}
                alt={title}
                className="w-36 h-48 object-cover rounded"
              />
            )}
            <div className="flex-1 space-y-3">
              <div className="text-sm text-muted-foreground space-x-2">
                {metadataLabels.map(label => (
                  <span key={label} className="px-2 py-1 bg-muted rounded">{label}</span>
                ))}
              </div>
              <p className="text-sm text-muted-foreground leading-relaxed">{summary}</p>
              <div className="flex gap-2">
                <Button variant="secondary" onClick={handlePlayStream}>Play Main Stream</Button>
                {streamType === "series" && seasonOptions.length > 0 && (
                  <span className="text-xs text-muted-foreground self-center">Select a season below to explore episodes.</span>
                )}
              </div>
            </div>
          </div>

          {streamType === "series" && (
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <label className="text-sm font-semibold">Seasons</label>
                {seasonOptions.length > 0 ? (
                  <select
                    value={selectedSeason}
                    onChange={handleSeasonChange}
                    className="border rounded px-3 py-1 bg-background"
                  >
                    {seasonOptions.map(season => (
                      <option key={season.id} value={season.id}>
                        {season.name} ({season.episodes.length} eps)
                      </option>
                    ))}
                  </select>
                ) : (
                  <span className="text-sm text-muted-foreground">Season data is not available yet.</span>
                )}
              </div>

              {episodes.length === 0 && !loading && (
                <p className="text-sm text-muted-foreground">No episodes available for the selected season.</p>
              )}

              {episodes.map(episode => (
                <Card key={episode.id} className="p-4">
                  <div className="flex justify-between gap-4">
                    <div>
                      <h3 className="font-semibold">{episode.title}</h3>
                      {episode.description && (
                        <p className="text-sm text-muted-foreground line-clamp-2">{episode.description}</p>
                      )}
                      <p className="text-xs text-muted-foreground">
                        {episode.release && `Release: ${episode.release}`}
                        {episode.runtime && ` • Duration: ${episode.runtime}`}
                      </p>
                    </div>
                    <Button
                      variant="secondary"
                      onClick={() => handleEpisodePlay(episode)}
                    >
                      Play Episode
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default StreamDetails;
