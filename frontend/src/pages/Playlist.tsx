import React, { useEffect, useState, useRef, useCallback } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { Card } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { useSession } from "../context/SessionContext";
import { Input } from "../components/ui/input";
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

interface Category {
  category_id: string;
  category_name: string;
}

function useQuery() {
  return new URLSearchParams(useLocation().search);
}

const Playlist: React.FC = () => {
  const query = useQuery();
  const type = query.get("type") || "live";
  const [allItems, setAllItems] = useState<Stream[]>([]);
  const [displayedItems, setDisplayedItems] = useState<Stream[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const navigate = useNavigate();
  const observerRef = useRef<IntersectionObserver | null>(null);
  const loadMoreRef = useRef<HTMLDivElement | null>(null);
  const streamContainerRef = useRef<HTMLDivElement | null>(null);
  const categoryCacheRef = useRef<Record<string, Stream[]>>({});

  const { session } = useSession();

  const ITEMS_PER_PAGE = 20;

  // Fetch categories
  useEffect(() => {
    if (!session.playlistId) return;

    const fetchCategories = async () => {
      try {
        let endpoint = "";
        if (type === "live") {
          endpoint = `http://localhost:8000/xtream/live/categories/${session.playlistId}`;
        } else if (type === "vod") {
          endpoint = `http://localhost:8000/xtream/vod/categories/${session.playlistId}`;
        } else if (type === "series") {
          endpoint = `http://localhost:8000/xtream/series/categories/${session.playlistId}`;
        }

        const data = await fetchWithCache(endpoint);
        setCategories(data || []);
        // Auto-select first category if available
        if (data && data.length > 0) {
          setSelectedCategory(data[0].category_id);
        }
      } catch (e) {
        console.error("Failed to load categories:", e);
      }
    };

    fetchCategories();
  }, [type, session.playlistId]);

  // Fetch all items
  useEffect(() => {
    if (!session.playlistId) {
      setError("No playlist selected. Please select a playlist first.");
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    const fetchItems = async () => {
      try {
        let endpoint = "";
        if (type === "live") {
          endpoint = `http://localhost:8000/xtream/live/${session.playlistId}`;
        } else if (type === "vod") {
          endpoint = `http://localhost:8000/xtream/vod/${session.playlistId}`;
        } else if (type === "series") {
          endpoint = `http://localhost:8000/xtream/series/${session.playlistId}`;
        }

        const data = await fetchWithCache(endpoint);
        categoryCacheRef.current = {};
        setAllItems(data);
        setPage(1);
      } catch (e: any) {
        setError(e.message || "Failed to load items.");
      } finally {
        setLoading(false);
      }
    };

    fetchItems();
  }, [type, session.playlistId]);

  // Filter and paginate items
  useEffect(() => {
    const categoryKey = `${type}-${selectedCategory || "all"}`;
    let filteredByCategory = allItems;

    if (selectedCategory) {
      const cached = categoryCacheRef.current[categoryKey];
      if (cached) {
        filteredByCategory = cached;
      } else {
        const matched = allItems.filter(item => item.category_id === selectedCategory);
        categoryCacheRef.current[categoryKey] = matched;
        filteredByCategory = matched;
      }
    }

    let filtered = filteredByCategory;

    if (search) {
      const lowerSearch = search.toLowerCase();
      filtered = filtered.filter(item =>
        item.name.toLowerCase().includes(lowerSearch)
      );
    }

    // Paginate
    const startIndex = 0;
    const endIndex = page * ITEMS_PER_PAGE;
    const paginated = filtered.slice(startIndex, endIndex);

    setDisplayedItems(paginated);
    setHasMore(endIndex < filtered.length);
  }, [allItems, selectedCategory, search, page, type]);

  // Infinite scroll
  const loadMore = useCallback(() => {
    if (!loadingMore && hasMore) {
      setLoadingMore(true);
      setTimeout(() => {
        setPage(prev => prev + 1);
        setLoadingMore(false);
      }, 300);
    }
  }, [loadingMore, hasMore]);

  useEffect(() => {
    const container = streamContainerRef.current;
    if (!container) return;
    if (observerRef.current) observerRef.current.disconnect();
    if (container.scrollHeight <= container.clientHeight) {
      return;
    }

    observerRef.current = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && hasMore && !loading) {
          loadMore();
        }
      },
      { root: container, threshold: 0.1 }
    );

    if (loadMoreRef.current) {
      observerRef.current.observe(loadMoreRef.current);
    }

    return () => {
      if (observerRef.current) observerRef.current.disconnect();
    };
  }, [hasMore, loading, loadMore, displayedItems.length]);


  const handlePlay = (stream: Stream) => {
    const id = stream.stream_id || stream.num || stream.series_id;
    if (id) {
      console.log(`[Playlist] Playing stream - ID: ${id}, Type: ${type}, Stream:`, stream);
      navigate(`/player?id=${id}&type=${type}`);
    } else {
      console.warn("[Playlist] Cannot play stream - no ID found:", stream);
    }
  };

  const handleShowDetails = (stream: Stream) => {
    const id = stream.series_id || stream.stream_id || stream.num;
    if (!id) return;
    const streamType = stream.stream_type || (stream.series_id ? "series" : type);
    navigate(`/stream-details?id=${id}&type=${streamType}`, {
      state: { stream, playlistType: type }
    });
  };

  const handleCategoryChange = (categoryId: string) => {
    setSelectedCategory(categoryId);
    setPage(1);
  };

  return (
    <div className="min-h-screen bg-background p-6">
      <Card className="w-full max-w-7xl mx-auto p-8">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold capitalize">
            {type === "vod" ? "Movies (VOD)" : type} List
          </h2>
          <Button variant="secondary" onClick={() => navigate("/dashboard")}>
            Back
          </Button>
        </div>

        <div className="flex gap-6">
          {/* Sidebar Categories */}
          <aside className="w-56 min-w-[180px] border-r pr-4 h-[70vh] overflow-y-auto">
            <h3 className="text-sm font-semibold mb-2">Categories</h3>
            <ul className="flex flex-col gap-1">
              {categories.map(cat => (
                <li key={cat.category_id}>
                  <Button
                    variant={selectedCategory === cat.category_id ? "default" : "secondary"}
                    className="w-full justify-start"
                    onClick={() => handleCategoryChange(cat.category_id)}
                  >
                    {cat.category_name}
                  </Button>
                </li>
              ))}
            </ul>
          </aside>

          {/* Main Content */}
          <div
            ref={streamContainerRef}
            className="flex-1 h-[70vh] overflow-y-auto relative"
          >
            {/* Search */}
            <Input
              placeholder="Search..."
              value={search}
              onChange={e => {
                setSearch(e.target.value);
                setPage(1);
              }}
              className="mb-4"
            />

            {loading && <div className="text-center py-8">Loading...</div>}
            {error && <div className="text-red-500 mb-4 text-center">{error}</div>}

            {!loading && !error && displayedItems.length === 0 && (
              <div className="text-center py-8 text-muted-foreground">No items found</div>
            )}

            {/* Items Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {displayedItems.map((item, idx) => (
                <Card
                  key={`${item.stream_id || item.num || item.series_id}-${idx}`}
                  className="p-4 hover:bg-accent cursor-pointer transition-colors flex flex-col gap-4"
                  onClick={() => handlePlay(item)}
                >
                  <div className="flex items-start gap-3">
                    {(item.stream_icon || item.cover) && (
                      <img
                        src={item.stream_icon || item.cover}
                        alt={item.name}
                        className="w-16 h-16 object-cover rounded"
                        onError={e => {
                          e.currentTarget.style.display = "none";
                        }}
                      />
                    )}
                    <div className="flex-1">
                      <h3 className="font-semibold line-clamp-2">{item.name}</h3>
                      {(item.category_id || item.category_name) && (
                        <p className="text-sm text-muted-foreground">
                          {item.category_name || categories.find(c => c.category_id === item.category_id)?.category_name || item.category_id}
                        </p>
                      )}
                      {(item.plot || item.description) && (
                        <p className="text-xs text-muted-foreground mt-2 line-clamp-3">
                          {item.plot || item.description}
                        </p>
                      )}
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-2 text-xs text-muted-foreground">
                    {item.rating && <span className="px-2 py-1 bg-muted rounded">Rating: {item.rating}</span>}
                    {item.duration && <span className="px-2 py-1 bg-muted rounded">{item.duration}</span>}
                    {item.genre && <span className="px-2 py-1 bg-muted rounded">{item.genre}</span>}
                  </div>
                  <div className="flex gap-2 flex-wrap">
                    <Button
                      variant="secondary"
                      onClick={(e) => {
                        e.stopPropagation();
                        handlePlay(item);
                      }}
                    >
                      Play
                    </Button>
                    <Button
                      variant="secondary"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleShowDetails(item);
                      }}
                    >
                      Details
                    </Button>
                  </div>
                </Card>
              ))}
            </div>

            {/* Loading more indicator */}
            {loadingMore && (
              <div className="text-center py-4 text-muted-foreground">
                Loading more...
              </div>
            )}

            {/* Infinite scroll trigger */}
            <div ref={loadMoreRef} className="h-4" />

            {/* Items count */}
            {!loading && displayedItems.length > 0 && (
              <div className="text-center text-sm text-muted-foreground mt-4">
                Showing {displayedItems.length} of {
                  selectedCategory && !search
                    ? allItems.filter(item => item.category_id === selectedCategory).length
                    : allItems.filter(item => {
                      let matches = true;
                      if (selectedCategory) {
                        matches = matches && item.category_id === selectedCategory;
                      }
                      if (search) {
                        matches = matches && item.name.toLowerCase().includes(search.toLowerCase());
                      }
                      return matches;
                    }).length
                } items
              </div>
            )}
          </div>
        </div>

      </Card>
    </div>
  );
};

export default Playlist;
