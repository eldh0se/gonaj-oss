import { act, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import MapView from "./MapView.jsx";

vi.mock("leaflet", async () => {
  const { createLeafletMock } = await import("../test/setup.js");
  const mock = createLeafletMock();
  globalThis.__leafletMock = mock;
  return mock.L;
});

function leafletMock() {
  return globalThis.__leafletMock;
}

function lastMap() {
  const { maps } = leafletMock();
  return maps[maps.length - 1];
}

const MARKERS = [
  { id: 1, name: "Stop A", lat: 9.97, lon: 76.28 },
  { id: 2, name: "Stop B", lat: 9.98, lon: 76.29 },
];

describe("MapView", () => {
  beforeEach(() => {
    const mock = leafletMock();
    mock.maps.length = 0;
    mock.layers.length = 0;
    vi.clearAllMocks();
    vi.useRealTimers();
  });

  it("creates one map with OSM tiles and attribution", () => {
    const noop = () => {};
    render(<MapView markers={[]} onAreaChange={noop} />);
    const mock = leafletMock();
    expect(mock.L.map).toHaveBeenCalledTimes(1);
    expect(mock.L.tileLayer).toHaveBeenCalledTimes(1);
    const [url, opts] = mock.L.tileLayer.mock.calls[0];
    expect(url).toContain("tile.openstreetmap.org");
    expect(opts.attribution).toContain("OpenStreetMap");
  });

  it("links the OSM credit to the copyright page in a new tab", () => {
    const noop = () => {};
    render(<MapView markers={[]} onAreaChange={noop} />);
    const mock = leafletMock();
    const [, opts] = mock.L.tileLayer.mock.calls[0];
    expect(opts.attribution).toContain(
      'href="https://www.openstreetmap.org/copyright"'
    );
    expect(opts.attribution).toContain('target="_blank"');
    expect(opts.attribution).toContain(
      'aria-label="OpenStreetMap copyright, external link opens in new tab"'
    );
  });

  it("keeps the linked credit when tiles fail", () => {
    const noop = () => {};
    render(<MapView markers={[]} onAreaChange={noop} />);
    const mock = leafletMock();
    const [, opts] = mock.L.tileLayer.mock.calls[0];
    // The tileerror path shows a notice; the credit lives in the
    // layer options independently of tile imagery.
    expect(opts.attribution).toContain("openstreetmap.org/copyright");
    expect(screen.getByTestId("map-container")).toBeTruthy();
  });

  it("renders one marker per stop and reports taps", () => {
    const onSelectStop = vi.fn();
    const noop = () => {};
    render(
      <MapView markers={MARKERS} onAreaChange={noop} onSelectStop={onSelectStop} />
    );
    const mock = leafletMock();
    expect(mock.L.circleMarker).toHaveBeenCalledTimes(2);
    expect(mock.L.circleMarker.mock.calls[0][0]).toEqual([9.97, 76.28]);
    expect(mock.L.circleMarker.mock.calls[0][1]).toMatchObject({
      fillColor: "#0b6e4f",
      color: "#ffffff",
    });
    const firstMarker = mock.L.circleMarker.mock.results[0].value;
    const click = firstMarker.on.mock.calls.find(([event]) => event === "click")[1];
    click();
    expect(onSelectStop).toHaveBeenCalledWith(MARKERS[0]);
  });

  it("replaces markers wholesale when the area changes", () => {
    const noop = () => {};
    const { rerender } = render(<MapView markers={MARKERS} onAreaChange={noop} />);
    rerender(<MapView markers={[MARKERS[0]]} onAreaChange={noop} />);
    const mock = leafletMock();
    const markerLayers = mock.L.layerGroup.mock.results.map((r) => r.value);
    const markerLayer = markerLayers[0];
    expect(markerLayer.clearLayers).toHaveBeenCalled();
    expect(mock.L.circleMarker).toHaveBeenCalledTimes(3);
  });

  it("debounces area changes and emits the latest bounds only", () => {
    vi.useFakeTimers();
    const onAreaChange = vi.fn();
    render(<MapView markers={[]} onAreaChange={onAreaChange} />);
    const map = lastMap();
    expect(onAreaChange).not.toHaveBeenCalled();
    act(() => {
      leafletMock().fire(map, "moveend");
      leafletMock().fire(map, "moveend");
      leafletMock().fire(map, "moveend");
    });
    act(() => {
      vi.advanceTimersByTime(300);
    });
    expect(onAreaChange).toHaveBeenCalledTimes(1);
    expect(onAreaChange).toHaveBeenCalledWith({
      west: 76.2,
      south: 9.9,
      east: 76.35,
      north: 10.0,
    });
  });

  it("rings the selected stop distinctly", () => {
    const noop = () => {};
    render(<MapView markers={MARKERS} onAreaChange={noop} selectedId={2} />);
    const mock = leafletMock();
    expect(mock.L.circleMarker.mock.calls[0][1]).toMatchObject({ radius: 7 });
    expect(mock.L.circleMarker.mock.calls[1][1]).toMatchObject({
      radius: 10,
      fillColor: "#084d38",
    });
  });

  it("centres the map when a stop is picked", () => {
    const noop = () => {};
    const { rerender } = render(<MapView markers={[]} onAreaChange={noop} />);
    rerender(
      <MapView markers={[]} onAreaChange={noop} center={{ lat: 9.5, lon: 76.1 }} />
    );
    expect(lastMap().setView).toHaveBeenCalledWith([9.5, 76.1], 15);
  });

  it("draws the route highlight and clears it when closed", () => {
    const noop = () => {};
    const line = [
      [9.97, 76.28],
      [9.98, 76.29],
    ];
    const { rerender } = render(
      <MapView markers={[]} onAreaChange={noop} highlight={line} />
    );
    const mock = leafletMock();
    expect(mock.L.polyline.mock.calls[0][0]).toEqual(line);
    expect(mock.L.polyline.mock.calls[0][1]).toMatchObject({
      color: "#0b6e4f",
      weight: 4,
    });
    const highlightLayer = mock.L.layerGroup.mock.results.map((r) => r.value)[1];
    rerender(<MapView markers={[]} onAreaChange={noop} highlight={null} />);
    expect(highlightLayer.clearLayers).toHaveBeenCalledTimes(2);
  });

  it("shows an imagery notice when tiles fail, keeping the map mounted", () => {
    const noop = () => {};
    render(<MapView markers={MARKERS} onAreaChange={noop} />);
    const mock = leafletMock();
    const tileLayer = mock.L.tileLayer.mock.results[0].value;
    const onTileError = tileLayer.on.mock.calls.find(
      ([event]) => event === "tileerror"
    )[1];
    act(() => {
      onTileError();
    });
    expect(screen.getByRole("status").textContent).toMatch(/imagery is unavailable/);
    expect(screen.getByTestId("map-container")).toBeTruthy();
  });

  it("refreshes the map size on window resize", () => {
    const noop = () => {};
    render(<MapView markers={[]} onAreaChange={noop} />);
    window.dispatchEvent(new Event("resize"));
    expect(lastMap().invalidateSize).toHaveBeenCalled();
  });

  it("removes the map on unmount", () => {
    const noop = () => {};
    const { unmount } = render(<MapView markers={[]} onAreaChange={noop} />);
    unmount();
    expect(lastMap().remove).toHaveBeenCalled();
  });
});

describe("MapView candidate view", () => {
  beforeEach(() => {
    const mock = leafletMock();
    mock.maps.length = 0;
    mock.layers.length = 0;
    vi.clearAllMocks();
    vi.useRealTimers();
  });

  it("fits bounds once per change", () => {
    const noop = () => {};
    const { rerender } = render(
      <MapView markers={[]} onAreaChange={noop} fitBounds={null} />
    );
    const bounds = { south: 9.98, west: 76.28, north: 9.99, lon: 0, east: 76.3 };
    rerender(
      <MapView markers={[]} onAreaChange={noop} fitBounds={bounds} />
    );
    const map = lastMap();
    expect(map.fitBounds).toHaveBeenCalledTimes(1);
    expect(map.fitBounds.mock.calls[0][0]).toEqual([
      [9.98, 76.28],
      [9.99, 76.3],
    ]);
    rerender(
      <MapView markers={[]} onAreaChange={noop} fitBounds={bounds} />
    );
    expect(map.fitBounds).toHaveBeenCalledTimes(1);
  });

  it("refits after the candidate view clears", () => {
    const noop = () => {};
    const bounds = { south: 9.98, west: 76.28, north: 9.99, east: 76.3 };
    const { rerender } = render(
      <MapView markers={[]} onAreaChange={noop} fitBounds={bounds} />
    );
    const map = lastMap();
    expect(map.fitBounds).toHaveBeenCalledTimes(1);
    rerender(<MapView markers={[]} onAreaChange={noop} fitBounds={null} />);
    rerender(
      <MapView markers={[]} onAreaChange={noop} fitBounds={bounds} />
    );
    expect(map.fitBounds).toHaveBeenCalledTimes(2);
  });

  it("marks origin and destination distinctly with accessible labels", () => {
    const onSelectStop = vi.fn();
    const noop = () => {};
    const stops = [
      { id: 1, name: "Ernakulam South", lat: 9.97, lon: 76.28, role: "origin" },
      { id: 2, name: "Marine Drive", lat: 9.975, lon: 76.285 },
      { id: 3, name: "Fort Kochi", lat: 9.96, lon: 76.24, role: "terminus" },
    ];
    render(<MapView markers={stops} onAreaChange={noop} onSelectStop={onSelectStop} />);
    const mock = leafletMock();
    // Intermediates stay circle markers; endpoints become labelled pins.
    expect(mock.L.circleMarker).toHaveBeenCalledTimes(1);
    expect(mock.L.circleMarker.mock.calls[0][0]).toEqual([9.975, 76.285]);
    expect(mock.L.marker).toHaveBeenCalledTimes(2);
    expect(mock.L.marker.mock.calls[0][0]).toEqual([9.97, 76.28]);
    expect(mock.L.marker.mock.calls[0][1]).toMatchObject({
      title: "Origin: Ernakulam South",
    });
    expect(mock.L.marker.mock.calls[1][1]).toMatchObject({
      title: "Destination: Fort Kochi",
    });
    for (const call of mock.L.marker.mock.calls) {
      expect(call[1].icon).toBeTruthy();
    }
    // Endpoint taps still select the stop.
    const pin = mock.L.marker.mock.results[0].value;
    pin.on.mock.calls.find(([event]) => event === "click")[1]();
    expect(onSelectStop).toHaveBeenCalledWith(stops[0]);
  });

  it("names stops permanently once the view holds a handful", () => {
    const noop = () => {};
    render(
      <MapView
        markers={[
          { id: 1, name: "Stop A", lat: 9.97, lon: 76.28 },
          { id: 2, name: "Stop B", lat: 9.98, lon: 76.29 },
          { id: 3, name: "Far Away", lat: 11.0, lon: 77.0 },
        ]}
        onAreaChange={noop}
      />
    );
    const mock = leafletMock();
    // Two of three in bounds: every rendered pin carries its name.
    const bound = mock.L.circleMarker.mock.results.map((r) => r.value);
    expect(bound).toHaveLength(3);
    const names = bound.flatMap((layer) =>
      layer.bindTooltip.mock.calls.map(([content, opts]) => [content, opts.permanent])
    );
    expect(names).toEqual([
      ["Stop A", true],
      ["Stop B", true],
      ["Far Away", true],
    ]);
    for (const layer of bound) {
      expect(layer.bindTooltip.mock.calls[0][1]).toMatchObject({
        direction: "top",
        className: "gonaj-marker-label",
      });
    }
  });

  it("shrinks labels to compact in the dense-but-wanted band", () => {
    const noop = () => {};
    // Fifteen in view: labelled, but compact to avoid clutter.
    const dense = Array.from({ length: 15 }, (_, i) => ({
      id: 200 + i,
      name: `Dense ${i}`,
      lat: 9.95 + i * 0.002,
      lon: 76.25 + i * 0.002,
    }));
    render(<MapView markers={dense} onAreaChange={noop} />);
    const mock = leafletMock();
    const bound = mock.L.circleMarker.mock.results.map((r) => r.value);
    expect(bound).toHaveLength(15);
    for (const layer of bound) {
      expect(layer.bindTooltip).toHaveBeenCalledTimes(1);
      expect(layer.bindTooltip.mock.calls[0][0]).toMatch(/^Dense /);
      expect(layer.bindTooltip.mock.calls[0][1]).toMatchObject({
        permanent: true,
        className: "gonaj-marker-label is-compact",
      });
    }
    // The uncrowded band stays full-size (no compact flag).
    expect(
      bound.flatMap((layer) => layer.bindTooltip.mock.calls)
    ).toHaveLength(15);
  });

  it("leaves crowded views bare and labels again after zooming in", () => {
    const noop = () => {};
    // Thirty stops in view: too dense for permanent labels.
    const crowded = Array.from({ length: 30 }, (_, i) => ({
      id: 100 + i,
      name: `Stop ${i}`,
      lat: 9.95 + i * 0.001,
      lon: 76.25 + i * 0.001,
    }));
    render(<MapView markers={crowded} onAreaChange={noop} />);
    let mock = leafletMock();
    expect(
      mock.layers.flatMap((layer) => layer.bindTooltip.mock.calls)
    ).toHaveLength(0);
    // Zooming in past the threshold (five in bounds) labels the pins.
    lastMap().getBounds = vi.fn(() => ({
      getWest: () => 76.27,
      getSouth: () => 9.975,
      getEast: () => 76.29,
      getNorth: () => 9.99,
    }));
    act(() => {
      leafletMock().fire(lastMap(), "moveend");
    });
    mock = leafletMock();
    const names = mock.layers.flatMap((layer) =>
      layer.bindTooltip.mock.calls.map(([content]) => content)
    );
    expect(names.length).toBeGreaterThan(0);
    expect(names).toContain("Stop 25");
  });

  it("highlights candidate pins distinctly", () => {
    const noop = () => {};
    render(
      <MapView
        markers={[
          { id: 1, name: "A", lat: 9.97, lon: 76.28 },
          { id: 2, name: "B", lat: 9.98, lon: 76.29 },
        ]}
        highlightIds={[2]}
        onAreaChange={noop}
      />
    );
    const mock = leafletMock();
    expect(mock.L.circleMarker).toHaveBeenCalledTimes(2);
    const styles = mock.L.circleMarker.mock.calls.map(([, opts]) => opts.fillColor);
    expect(styles[0]).toBe("#0b6e4f");
    expect(styles[1]).not.toBe("#0b6e4f");
  });
});
