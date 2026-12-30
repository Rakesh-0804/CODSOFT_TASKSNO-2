"use client";

import React, { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { RestaurantItem } from "@/services/api";

interface LeafletMapProps {
  centerLat: number;
  centerLng: number;
  restaurants: RestaurantItem[];
}

export default function LeafletMap({ centerLat, centerLng, restaurants }: LeafletMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current).setView([centerLat, centerLng], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);

    mapRef.current = map;
    layerRef.current = L.layerGroup().addTo(map);

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const layer = layerRef.current;
    if (!map || !layer) return;

    map.setView([centerLat, centerLng], 13);
    layer.clearLayers();

    L.circleMarker([centerLat, centerLng], {
      radius: 9,
      color: "#1d4ed8",
      fillColor: "#3b82f6",
      fillOpacity: 0.9,
      weight: 3,
    })
      .bindPopup("<strong>Your Location</strong>")
      .addTo(layer);

    restaurants.forEach((r) => {
      const distText = typeof r.distance_km === "number" ? ` · ${r.distance_km} km` : "";
      L.circleMarker([r.latitude, r.longitude], {
        radius: 8,
        color: "#b43d06",
        fillColor: "#f57c07",
        fillOpacity: 0.9,
        weight: 2,
      })
        .bindPopup(
          `<div style="min-width:160px">
            <strong>${r.name}</strong><br/>
            <span>${r.cuisine} · ★ ${r.average_rating}</span><br/>
            <span>Avg ₹${r.price_range}${distText}</span><br/>
            <small>${r.location}</small>
          </div>`
        )
        .addTo(layer);
    });
  }, [centerLat, centerLng, restaurants]);

  return <div ref={containerRef} className="w-full h-[380px] rounded-2xl border border-stone-200 shadow-sm" />;
}
