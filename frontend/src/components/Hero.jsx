function Hero() {

    return (

        <section className="hero" id="home">

            <div className="hero-copy">

                <p className="eyebrow">
                    <span className="eyebrow-line"></span>
                    A LITTLE FRESHNESS, EVERY DAY
                </p>

                <h1>
                    Good things<br />
                    grow <em>fresh.</em>
                </h1>

                <p className="hero-intro">
                    Seasonal fruit, bright juice and simple
                    little rituals that make your day feel better.
                </p>

                <div className="hero-actions">

                    <a
                        className="button button-dark"
                        href="#shop"
                    >
                        Explore the menu <span>↗</span>
                    </a>

                    <a
                        className="text-link"
                        href="#how-it-works"
                    >
                        How pre-orders work <span>→</span>
                    </a>

                </div>

                <div className="hero-note">

                    <span className="note-dot"></span>

                    <span>
                        Made in small batches, to order.
                    </span>

                </div>

            </div>

            <div className="hero-visual">

                <img
                    src="https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?auto=format&fit=crop&w=1200&q=82"
                    alt="A colourful arrangement of fresh seasonal fruit"
                    fetchPriority="high"
                />

                <div className="hero-sticker">

                    <span>FRESH</span>

                    <strong>by nature.</strong>

                    <span className="sticker-star">✳</span>

                </div>

                <div className="image-caption">

                    <span>01 / EVERYDAY GOODNESS</span>

                    <span>NAIROBI, KE</span>

                </div>

            </div>

        </section>
    );
}

export default Hero;