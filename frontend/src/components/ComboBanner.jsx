function ComboBanner() {

    return (

        <section className="combo-banner">

            <div className="combo-photo">

                <img
                    src="https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1000&q=80"
                    alt="Freshly prepared colourful fruit and produce"
                    loading="lazy"
                />

            </div>

            <div className="combo-copy">

                <p className="eyebrow">
                    A LITTLE OF BOTH
                </p>

                <h2>
                    Your kind<br />
                    of <em>good.</em>
                </h2>

                <p>
                    Fruit for later. Juice for right now.
                    Build a small moment of freshness
                    into your day.
                </p>

                <a
                    href="#shop"
                    className="button button-cream"
                >
                    Find your combo <span>↗</span>
                </a>

                <span
                    className="banner-scribble"
                    aria-hidden="true"
                >
                    fresh<br />
                    feels good ✳
                </span>

            </div>

        </section>
    );
}

export default ComboBanner;