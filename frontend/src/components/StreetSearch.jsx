
import { useEffect, useRef, useState } from "react";
import {
  Search,
  MapPin,
  LoaderCircle,
  X,
  CheckCircle,
} from "lucide-react";

import { searchStreets } from "../services/api";

export function getLocationName(location) {
  return (
    location?.poi?.name ||
    location?.address?.streetName ||
    location?.address?.freeformAddress ||
    "Unknown location"
  );
}

function locationPriority(location) {
  const name = getLocationName(location).toLowerCase();

  const categories = (
    location?.poi?.categories || []
  ).join(" ").toLowerCase();

  if (location.type === "Street") return 0;
  if (location.type === "Cross Street") return 0;

  if (
    /junction|flyover|circle|intersection|underpass/.test(name)
  ) {
    return 1;
  }

  if (
    /hotel|restaurant|dealer|commercial building/.test(
      categories
    )
  ) {
    return 4;
  }

  return 2;
}

export default function StreetSearch({
  label = "Search location",
  placeholder = "Search any Bengaluru street...",
  onSelect,
}) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [error, setError] = useState("");

  const requestId = useRef(0);

  useEffect(() => {
    return () => {
      requestId.current += 1;
    };
  }, []);

  async function handleSearch(event) {
    event.preventDefault();

    if (query.trim().length < 2) {
      setError("Enter at least two characters.");
      return;
    }

    const id = ++requestId.current;

    setLoading(true);
    setError("");
    setResults([]);
    setSearched(false);

    try {
      const data = await searchStreets(query.trim());

      if (id !== requestId.current) return;

      const sorted = [...data].sort(
        (a, b) =>
          locationPriority(a) - locationPriority(b)
      );

      setResults(sorted);
      setSearched(true);
    } catch {
      if (id !== requestId.current) return;

      setError(
        "Search failed. Check your backend and internet connection."
      );
    } finally {
      if (id === requestId.current) {
        setLoading(false);
      }
    }
  }

  function selectLocation(location) {
    requestId.current += 1;

    setSelected(location);
    setQuery(getLocationName(location));
    setResults([]);
    setSearched(false);
    setLoading(false);
    setError("");

    onSelect(location);
  }

  function clearSelection() {
    requestId.current += 1;

    setQuery("");
    setSelected(null);
    setResults([]);
    setSearched(false);
    setLoading(false);
    setError("");

    onSelect(null);
  }

  return (
    <div className="street-search">
      <label className="field-label">{label}</label>

      <form
        className="search-form"
        onSubmit={handleSearch}
      >
        <div className="search-input-wrapper">
          <Search size={19} />

          <input
            type="text"
            value={query}
            placeholder={placeholder}
            aria-label={label}
            onChange={(event) => {
              requestId.current += 1;
              setQuery(event.target.value);
              setSelected(null);
              setResults([]);
              setLoading(false);
              setSearched(false);
              setError("");
              onSelect(null);
            }}
          />

          {query && (
            <button
              type="button"
              className="icon-button"
              onClick={clearSelection}
              aria-label="Clear location"
            >
              <X size={17} />
            </button>
          )}
        </div>

        <button
          type="submit"
          className="primary-button"
          disabled={loading}
        >
          {loading ? (
            <LoaderCircle
              size={18}
              className="spin"
            />
          ) : (
            <Search size={18} />
          )}

          {loading ? "Searching" : "Search"}
        </button>
      </form>

      {error && (
        <div className="error-message">{error}</div>
      )}

      {selected && (
        <div className="selected-location">
          <CheckCircle size={20} />

          <div>
            <strong>
              {getLocationName(selected)}
            </strong>

            <p>
              {selected.address?.freeformAddress}
            </p>
          </div>
        </div>
      )}

      {results.length > 0 && (
        <div className="search-results">
          <div className="result-heading">
            Select a location
          </div>

          {results.map((location, index) => (
            <button
              type="button"
              className="search-result"
              key={location.id || index}
              onClick={() => selectLocation(location)}
            >
              <MapPin size={19} />

              <div>
                <strong>
                  {getLocationName(location)}
                </strong>

                <p>
                  {location.address?.freeformAddress}
                </p>
              </div>
            </button>
          ))}
        </div>
      )}

      {searched &&
        !loading &&
        results.length === 0 && (
          <div className="empty-message">
            No matching locations returned.
            Try another street name.
          </div>
        )}
    </div>
  );
}
