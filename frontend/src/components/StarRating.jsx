import { useState } from "react";

import { Star } from "lucide-react";


function StarRating({
    rating = 0,
    onChange,
    readOnly = false,
    disabled = false
}) {

    const [hoveredRating, setHoveredRating] = useState(0);

    const displayedRating = readOnly
        ? rating
        : hoveredRating || rating;


    return (

        <div
            className="star-rating"
            role="group"
            aria-label={`Rating: ${rating} out of 5 stars`}
            onMouseLeave={() => setHoveredRating(0)}
        >

            {[1, 2, 3, 4, 5].map(star => (

                readOnly ? (

                    <Star
                        key={star}
                        size={20}
                        aria-hidden="true"
                        className={
                            star <= displayedRating
                                ? "rating-star filled"
                                : "rating-star"
                        }
                    />

                ) : (

                    <button
                        key={star}
                        type="button"
                        className="star-button"
                        aria-label={`Rate ${star} out of 5 stars`}
                        aria-pressed={rating === star}
                        disabled={disabled}
                        onMouseEnter={() => setHoveredRating(star)}
                        onClick={() => onChange?.(star)}
                    >

                        <Star
                            size={30}
                            className={
                                star <= displayedRating
                                    ? "rating-star filled"
                                    : "rating-star"
                            }
                        />

                    </button>

                )

            ))}

        </div>
    );
}

export default StarRating;