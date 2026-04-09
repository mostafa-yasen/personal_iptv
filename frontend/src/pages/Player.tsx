import React, { useEffect, useRef, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { Card } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { useSession } from "../context/SessionContext";
import { fetchWithCache } from "../utils/cache";
import Hls from "hls.js";

const Player: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { session } = useSession();
  const videoRef = useRef<HTMLVideoElement>(null);
  const hlsRef = useRef<Hls | null>(null);
  const [streamUrl, setStreamUrl] = useState("");
  const [epg, setEpg] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [playerError, setPlayerError] = useState("");

  const streamId = searchParams.get("id");
  const streamType = searchParams.get("type") || "live";
  const extension = searchParams.get("extension") || "m3u8";

  useEffect(() => {
    if (!session.playlistId || !streamId) {
      setError("Invalid stream parameters");
      setLoading(false);
      return;
    }

    const fetchStreamData = async () => {
      try {
        // Fetch stream URL
        const streamUrlEndpoint = `http://localhost:8000/xtream/stream_url/${session.playlistId}/${streamId}?stream_type=${streamType}&extension=${extension}`;
        console.log(`[Player] Fetching stream URL from: ${streamUrlEndpoint}`);
        const streamData = await fetchWithCache(streamUrlEndpoint);
        console.log(`[Player] Received stream URL:`, streamData);
        
        if (!streamData || !streamData.url) {
          throw new Error("No stream URL received from server");
        }
        
        setStreamUrl(streamData.url);

        // Fetch EPG for live streams
        if (streamType === "live") {
          const epgEndpoint = `http://localhost:8000/xtream/epg/${session.playlistId}/${streamId}`;
          try {
            const epgData = await fetchWithCache(epgEndpoint);
            setEpg(epgData);
          } catch (e) {
            console.log("EPG not available");
          }
        }

        setLoading(false);
      } catch (e: any) {
        console.error("[Player] Error fetching stream:", e);
        setError(e.message || "Failed to load stream");
        setLoading(false);
      }
    };

    fetchStreamData();
  }, [session.playlistId, streamId, streamType]);

  useEffect(() => {
    if (!streamUrl || !videoRef.current) return;

    console.log(`[Player] Initializing player with URL: ${streamUrl}`);
    const video = videoRef.current;

    // Clean up previous HLS instance
    if (hlsRef.current) {
      hlsRef.current.destroy();
      hlsRef.current = null;
    }

    // Check if HLS stream
    if (streamUrl.includes(".m3u8")) {
      if (Hls.isSupported()) {
        console.log("[Player] Using HLS.js for playback");
        const hls = new Hls({
          enableWorker: true,
          lowLatencyMode: true,
          backBufferLength: 90,
          xhrSetup: function(xhr, url) {
            // Configure XHR for CORS
            xhr.withCredentials = false;
          }
        });

        hls.loadSource(streamUrl);
        hls.attachMedia(video);

        hls.on(Hls.Events.MANIFEST_PARSED, () => {
          console.log("[Player] HLS manifest parsed, starting playback");
          video.play().catch(e => {
            console.warn("[Player] Autoplay failed:", e);
            setPlayerError("Click play to start the stream");
          });
        });

        hls.on(Hls.Events.ERROR, (event, data) => {
          console.error("[Player] HLS error:", data);
          if (data.fatal) {
            switch (data.type) {
              case Hls.ErrorTypes.NETWORK_ERROR:
                console.log("[Player] Network error, attempting recovery");
                setPlayerError("Network error - attempting to recover...");
                hls.startLoad();
                break;
              case Hls.ErrorTypes.MEDIA_ERROR:
                console.log("[Player] Media error, attempting recovery");
                setPlayerError("Media error - attempting to recover...");
                hls.recoverMediaError();
                break;
              default:
                console.error("[Player] Fatal error, cannot recover");
                setPlayerError("Fatal playback error. Stream may be unavailable.");
                hls.destroy();
                break;
            }
          }
        });

        hlsRef.current = hls;
      } else if (video.canPlayType("application/vnd.apple.mpegurl")) {
        console.log("[Player] Using native HLS support");
        video.src = streamUrl;
        video.play().catch(e => {
          console.warn("[Player] Autoplay failed:", e);
          setPlayerError("Click play to start the stream");
        });
      } else {
        setPlayerError("HLS playback not supported in this browser");
      }
    } else {
      console.log("[Player] Direct stream playback");
      video.src = streamUrl;
      video.play().catch(e => {
        console.warn("[Player] Autoplay failed:", e);
        setPlayerError("Click play to start the stream");
      });
    }

    return () => {
      if (hlsRef.current) {
        hlsRef.current.destroy();
        hlsRef.current = null;
      }
    };
  }, [streamUrl]);

  return (
    <div className="min-h-screen bg-background p-6">
      <Card className="w-full max-w-6xl mx-auto p-8">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">Video Player</h2>
          <Button variant="secondary" onClick={() => navigate(-1)}>Back</Button>
        </div>

        {loading && <div className="text-center py-8">Loading stream...</div>}
        {error && <div className="text-red-500 mb-4 text-center">{error}</div>}
        {playerError && <div className="text-yellow-600 mb-4 text-center">{playerError}</div>}

        {streamUrl && (
          <>
            <div className="mb-2 text-sm text-muted-foreground">
              Stream: {streamUrl}
            </div>
            <video
              ref={videoRef}
              controls
              autoPlay
              crossOrigin="anonymous"
              className="w-full bg-black rounded-lg mb-4"
              style={{ maxHeight: "70vh" }}
              onError={(e) => {
                console.error("[Player] Video element error:", e);
                setPlayerError("Video playback error. The stream may be offline or incompatible.");
              }}
              onLoadStart={() => console.log("[Player] Video loading started")}
              onLoadedMetadata={() => console.log("[Player] Video metadata loaded")}
              onCanPlay={() => console.log("[Player] Video can play")}
              onPlaying={() => {
                console.log("[Player] Video playing");
                setPlayerError("");
              }}
            >
              Your browser does not support video playback.
            </video>

            {streamType === "live" && epg.length > 0 && (
              <Card className="p-4">
                <h3 className="font-bold mb-2">Now & Next</h3>
                {epg.slice(0, 2).map((program, idx) => (
                  <div key={idx} className="mb-2">
                    <p className="font-semibold">{program.title}</p>
                    <p className="text-sm text-muted-foreground">
                      {program.start} - {program.end}
                    </p>
                    {program.description && (
                      <p className="text-sm">{program.description}</p>
                    )}
                  </div>
                ))}
              </Card>
            )}
          </>
        )}
      </Card>
    </div>
  );
};

export default Player;
