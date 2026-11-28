import { useState } from "react";

import {
    Star,
    MessageSquare,
    ThumbsUp
} from "lucide-react";

import { useAdminData } from "../../hooks/useAdminData";

import {
    getAllFeedback,
    getFeedbackStats
} from "../../services/adminService";

import StarRating from "../../components/StarRating";

import { formatDate } from "../../utils/orderUtils";


function AdminFeedback({ refreshKey }) {

    const {
        data: reviews,
        loading: reviewsLoading,
        error: reviewsError
    } = useAdminData(getAllFeedback, refreshKey);


    const {
        data: stats,
        loading: statsLoading,
        error: statsError
    } = useAdminData(getFeedbackStats, refreshKey);


    const [search, setSearch] = useState("");

    const [ratingFilter, setRatingFilter] = useState("all");


    const filteredReviews = reviews.filter(review => {

        const term = search.trim().toLowerCase();

        const matchesSearch =

            (review.customer?.full_name || "")
                .toLowerCase()
                .includes(term) ||

            (review.comment || "")
                .toLowerCase()
                .includes(term) ||

            String(review.order_id).includes(term);


        const matchesRating =

            ratingFilter === "all" ||

            review.rating === Number(ratingFilter);


        return matchesSearch && matchesRating;
    });


    if (reviewsLoading || statsLoading) {

        return (

            <p className="empty-state">

                Loading customer satisfaction information...

            </p>

        );
    }


    if (reviewsError || statsError) {

        return (

            <p className="dashboard-error" role="alert">

                {reviewsError || statsError}

            </p>

        );
    }


    const statistics = [

        {
            label: "Average rating",

            value: stats.average_rating == null
                ? "—"
                : `${Number(stats.average_rating).toFixed(1)} / 5`,

            icon: Star
        },

        {
            label: "Total reviews",

            value: stats.total_reviews,

            icon: MessageSquare
        },

        {
            label: "Positive feedback",

            value: stats.positive_feedback_percentage == null
                ? "—"
                : `${stats.positive_feedback_percentage}%`,

            icon: ThumbsUp
        }

    ];


    return (

        <div className="admin-feedback">

            <section className="admin-stats">

                {statistics.map(stat => {

                    const Icon = stat.icon;

                    return (

                        <article
                            className="admin-stat"
                            key={stat.label}
                        >

                            <div className="admin-stat-icon">

                                <Icon size={22} />

                            </div>

                            <p>{stat.label}</p>

                            <strong>{stat.value}</strong>

                        </article>

                    );
                })}

            </section>


            <section className="admin-panel rating-panel">

                <div className="admin-panel-heading">

                    <div>

                        <p className="eyebrow">

                            CUSTOMER SATISFACTION

                        </p>

                        <h2>

                            How fresh are we <em>doing?</em>

                        </h2>

                    </div>

                </div>


                <div className="rating-distribution">

                    {[5, 4, 3, 2, 1].map(rating => {

                        const count =
                            stats.rating_distribution?.[rating] || 0;

                        const percentage = stats.total_reviews

                            ? count / stats.total_reviews * 100

                            : 0;


                        return (

                            <div
                                className="rating-distribution-row"
                                key={rating}
                            >

                                <span className="rating-bar-label">

                                    {rating} <Star size={15} />

                                </span>


                                <div
                                    className="rating-bar-track"
                                    role="meter"
                                    aria-label={`${rating}-star reviews`}
                                    aria-valuemin={0}
                                    aria-valuemax={100}
                                    aria-valuenow={percentage}
                                >

                                    <div
                                        className="rating-bar-fill"
                                        style={{
                                            width: `${percentage}%`
                                        }}
                                    />

                                </div>


                                <span className="rating-bar-count">

                                    {count}

                                </span>


                                <strong>

                                    {percentage.toFixed(1)}%

                                </strong>

                            </div>

                        );
                    })}

                </div>


                <p className="rating-panel-note">

                    Positive feedback represents ratings
                    of four or five stars.

                </p>

            </section>


            <section className="admin-panel">

                <div className="admin-panel-heading">

                    <div>

                        <p className="eyebrow">

                            THE VOICE OF OUR CUSTOMERS

                        </p>

                        <h2>

                            Fresh <em>feedback.</em>

                        </h2>

                    </div>

                    <span>
                        {filteredReviews.length} reviews
                    </span>

                </div>


                <div className="admin-toolbar">

                    <input
                        type="search"
                        aria-label="Search reviews"
                        placeholder="Search customer, comment or order..."
                        value={search}
                        onChange={event =>
                            setSearch(event.target.value)
                        }
                    />


                    <select
                        aria-label="Filter by rating"
                        value={ratingFilter}
                        onChange={event =>
                            setRatingFilter(event.target.value)
                        }
                    >

                        <option value="all">
                            All ratings
                        </option>

                        {[5, 4, 3, 2, 1].map(rating => (

                            <option
                                key={rating}
                                value={rating}
                            >

                                {rating} star{rating === 1 ? "" : "s"}

                            </option>

                        ))}

                    </select>

                </div>


                {filteredReviews.length === 0 ? (

                    <div className="dashboard-empty">

                        <span>✳</span>

                        <h3>No reviews here yet.</h3>

                        <p>

                            {reviews.length === 0

                                ? "Customer reviews will appear after delivered orders are rated."

                                : "No reviews match your search."}

                        </p>

                    </div>

                ) : (

                    <div className="admin-review-list">

                        {filteredReviews.map(review => (

                            <article
                                className="admin-review-card"
                                key={review.id}
                            >

                                <div className="admin-review-header">

                                    <div className="customer-identity">

                                        <span className="customer-avatar">

                                            {review.customer?.full_name
                                                ?.charAt(0)
                                                .toUpperCase() || "C"}

                                        </span>

                                        <div>

                                            <strong>

                                                {review.customer?.full_name
                                                    || "Customer"}

                                            </strong>

                                            <p>

                                                {formatDate(
                                                    review.created_at?.slice(0, 10)
                                                )}

                                            </p>

                                        </div>

                                    </div>


                                    <StarRating
                                        rating={review.rating}
                                        readOnly
                                    />

                                </div>


                                <p className="admin-review-comment">

                                    {review.comment
                                        || "No written comment provided."}

                                </p>


                                <div className="admin-review-footer">

                                    <span>

                                        Order #{review.order_id}

                                    </span>

                                    <span className="order-status status-delivered">

                                        ✓ Verified delivered order

                                    </span>

                                </div>

                            </article>

                        ))}

                    </div>

                )}

            </section>

        </div>
    );
}

export default AdminFeedback;