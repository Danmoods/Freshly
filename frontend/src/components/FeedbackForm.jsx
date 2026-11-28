import { useState, useRef } from "react";

import StarRating from "./StarRating";

import { useAuth } from "../context/useAuth";

import { submitFeedback } from "../services/feedbackService";


const ratingLabels = {

    1: "Very disappointed",

    2: "Could be better",

    3: "Good",

    4: "Very good",

    5: "Absolutely fresh!"
};


function FeedbackForm({ orderId, onSubmitted, onClose }) {

    const { token } = useAuth();

    const [rating, setRating] = useState(0);

    const [comment, setComment] = useState("");

    const [submitting, setSubmitting] = useState(false);

    const [error, setError] = useState("");

    const submitLock = useRef(false);


    async function handleSubmit(event) {

        event.preventDefault();

        if (submitLock.current) {
            return;
        }

        setError("");


        if (rating < 1 || rating > 5) {

            setError("Please select a star rating.");

            return;
        }


        submitLock.current = true;
        setSubmitting(true);

        try {

            const response = await submitFeedback({

                order_id: orderId,

                rating,

                comment: comment.trim() || null

            }, token);


            onSubmitted(response.feedback);

        } catch (error) {

            setError(
                error.status === 409
                    ? `${error.message}. Refresh your orders to check the latest feedback.`
                    : error.message
            );

        } finally {

            submitLock.current = false;
            setSubmitting(false);
        }
    }


    return (

        <form
            className="feedback-form"
            onSubmit={handleSubmit}
        >

            <p className="eyebrow">
                TELL US HOW WE DID
            </p>

            <h3>
                How was your <em>fresh experience?</em>
            </h3>

            <p>
                Your feedback helps us grow and serve you better.
            </p>


            <StarRating
                rating={rating}
                onChange={setRating}
                disabled={submitting}
            />


            <p className="rating-description">

                {ratingLabels[rating] || "Select your rating"}

            </p>


            <div className="form-grid">

                <label className="full">

                    Share your experience (optional)

                    <textarea
                        rows={4}
                        maxLength={1000}
                        value={comment}
                        disabled={submitting}
                        placeholder="Tell us about the juice, delivery or service..."
                        onChange={event =>
                            setComment(event.target.value)
                        }
                    />

                </label>

            </div>


            <p className="feedback-character-count">

                {comment.length}/1000 characters

            </p>


            {error && (

                <p className="dashboard-error" role="alert">
                    {error}
                </p>

            )}


            <div className="feedback-actions">

                <button
                    type="button"
                    className="button order-outline"
                    disabled={submitting}
                    onClick={onClose}
                >

                    Cancel

                </button>


                <button
                    type="submit"
                    className="button button-dark"
                    disabled={submitting || rating === 0}
                >

                    {submitting
                        ? "Submitting..."
                        : "Submit feedback"}

                    <span>→</span>

                </button>

            </div>

        </form>
    );
}

export default FeedbackForm;