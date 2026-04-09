// API Cache utility for frontend caching

interface CacheEntry {
  data: any;
  timestamp: number;
}

class APICache {
  private cache: Map<string, CacheEntry>;
  private defaultDuration: number;
  private storagePrefix = "iptv_cache:";

  constructor(defaultDuration: number = 5 * 60 * 1000) {
    this.cache = new Map();
    this.defaultDuration = defaultDuration;
    this.hydrateFromStorage();
  }

  private buildStorageKey(url: string): string {
    return `${this.storagePrefix}${encodeURIComponent(url)}`;
  }

  private hydrateFromStorage(): void {
    if (typeof sessionStorage === "undefined") return;

    for (let i = 0; i < sessionStorage.length; i += 1) {
      const key = sessionStorage.key(i);
      if (!key || !key.startsWith(this.storagePrefix)) continue;

      try {
        const cached = JSON.parse(sessionStorage.getItem(key) || "null");
        if (cached?.data && cached?.timestamp) {
          const rawKey = key.replace(this.storagePrefix, "");
          const url = decodeURIComponent(rawKey);
          this.cache.set(url, cached);
        }
      } catch (error) {
        console.warn("[Cache] invalid session storage entry", key);
      }
    }
  }

  private persistToStorage(url: string, entry: CacheEntry): void {
    if (typeof sessionStorage === "undefined") return;

    try {
      sessionStorage.setItem(this.buildStorageKey(url), JSON.stringify(entry));
    } catch (error) {
      console.warn("[Cache] failed to persist entry", error);
    }
  }

  private removeFromStorage(url: string): void {
    if (typeof sessionStorage === "undefined") return;
    sessionStorage.removeItem(this.buildStorageKey(url));
  }

  get(key: string, maxAge?: number): any | null {
    const entry = this.cache.get(key);
    const duration = maxAge || this.defaultDuration;

    if (entry) {
      const age = Date.now() - entry.timestamp;
      if (age <= duration) {
        console.log(`[Cache] Hit: ${key} (age: ${(age / 1000).toFixed(1)}s)`);
        return entry.data;
      }
      this.cache.delete(key);
      this.removeFromStorage(key);
      return null;
    }

    const storageEntry = typeof sessionStorage !== "undefined"
      ? sessionStorage.getItem(this.buildStorageKey(key))
      : null;

    if (storageEntry) {
      try {
        const parsed: CacheEntry = JSON.parse(storageEntry);
        const age = Date.now() - parsed.timestamp;
        if (age <= duration) {
          console.log(`[Cache] Hit (storage): ${key} (age: ${(age / 1000).toFixed(1)}s)`);
          this.cache.set(key, parsed);
          return parsed.data;
        }
        this.removeFromStorage(key);
      } catch (error) {
        console.warn("[Cache] failed to parse storage entry", key, error);
      }
    }

    return null;
  }

  set(key: string, data: any): void {
    const entry: CacheEntry = {
      data,
      timestamp: Date.now()
    };
    console.log(`[Cache] Set: ${key}`);
    this.cache.set(key, entry);
    this.persistToStorage(key, entry);
  }

  has(key: string, maxAge?: number): boolean {
    return this.get(key, maxAge) !== null;
  }

  delete(key: string): void {
    console.log(`[Cache] Delete: ${key}`);
    this.cache.delete(key);
    this.removeFromStorage(key);
  }

  clear(): void {
    console.log(`[Cache] Clear all (${this.cache.size} entries)`);
    this.cache.clear();
    if (typeof sessionStorage === "undefined") return;
    const keysToRemove: string[] = [];
    for (let i = 0; i < sessionStorage.length; i += 1) {
      const key = sessionStorage.key(i);
      if (key && key.startsWith(this.storagePrefix)) {
        keysToRemove.push(key);
      }
    }
    keysToRemove.forEach(key => sessionStorage.removeItem(key));
  }

  size(): number {
    return this.cache.size;
  }

  // Helper method to fetch with caching
  async fetchWithCache(
    url: string,
    options?: RequestInit,
    maxAge?: number
  ): Promise<any> {
    // Check cache first
    const cached = this.get(url, maxAge);
    if (cached !== null) {
      return cached;
    }

    // Fetch fresh data
    console.log(`[Cache] Miss: ${url}`);
    const response = await fetch(url, options);
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const data = await response.json();
    this.set(url, data);
    
    return data;
  }
}

// Global cache instance
export const apiCache = new APICache(5 * 60 * 1000); // 5 minutes default

// Helper function for easy use
export const fetchWithCache = (
  url: string,
  options?: RequestInit,
  maxAge?: number
): Promise<any> => {
  return apiCache.fetchWithCache(url, options, maxAge);
};

// Clear cache on visibility change (optional - helps with stale data)
if (typeof document !== 'undefined') {
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') {
      console.log('[Cache] Tab became visible - cache still valid');
    }
  });
}
