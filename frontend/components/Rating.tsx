"use client";

import React, { useState } from "react";
import { Star } from "lucide-react";

interface RatingProps {
  value?: number;
  onRate: (score: number) => void;
  size?: "sm" | "md";
  disabled?: boolean;
}

export function Rating({ value = 0, onRate, size = "sm", disabled = false }: RatingProps) {
  const [hover, setHover] = useState(0);
  const iconSize = size === "sm" ? "w-4 h-4" : "w-5 h-5";

  return (
    <div className="inline-flex items-center gap-0.5" onMouseLeave={() => setHover(0)}>
      {[1, 2, 3, 4, 5].map((star) => {
        const active = (hover || value) >= star;
        return (
          <button
            key={star}
            type="button"
            disabled={disabled}
            onMouseEnter={() => setHover(star)}
            onClick={() => onRate(star)}
            aria-label={`Rate ${star} stars`}
            className="p-0.5 transition-transform hover:scale-110 disabled:opacity-50"
          >
            <Star
              className={`${iconSize} ${
                active ? "fill-amber-400 text-amber-500" : "text-stone-300"
              }`}
            />
          </button>
        );
      })}
    </div>
  );
}
