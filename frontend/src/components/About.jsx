function About() {

    return (

        <section
            className="about-section"
            id="about"
        >

            <div className="about-photo">

                <img
                    src="https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=1000&q=80"
                    alt="Fresh produce arranged at a market"
                    loading="lazy"
                />

                <span className="photo-label">
                    GOOD FOOD, LESS WASTE.
                </span>

            </div>


            <div className="about-copy">

                <p className="eyebrow">
                    A FRESH LITTLE STARTUP
                </p>

                <h2>
                    Small batches.<br />
                    <em>Big fresh energy.</em>
                </h2>

                <p>
                    FRESHLY is a new Nairobi fruit and juice
                    idea built around a simple thought:
                    fresh things should feel easy to enjoy.
                    We're starting with a focused menu and
                    a pre-order model, preparing in small
                    batches as orders are confirmed.
                </p>

                <p>
                    Our menu, delivery zones and schedule
                    may change with seasonal availability.
                    We'll always confirm the details
                    before you pay.
                </p>

                <a
                    className="text-link"
                    href="#contact"
                >
                    Say hello <span>→</span>
                </a>

            </div>

        </section>
    );
}

export default About;