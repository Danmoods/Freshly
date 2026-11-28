const steps = [
    {
        number: "01",
        icon: "⌕",
        title: "Pick your fresh",
        description:
            "Explore our menu and add your favourite fruit, juice or combo to your bag."
    },
    {
        number: "02",
        icon: "↗",
        title: "Schedule your order",
        description:
            "Log in, enter your event details and schedule delivery at least two days in advance."
    },
    {
        number: "03",
        icon: "✳",
        title: "We confirm",
        description:
            "We review your order and confirm availability, delivery and payment details."
    }
];


function HowItWorks() {

    return (

        <section
            className="section process-section"
            id="how-it-works"
        >

            <div className="section-heading">

                <div>

                    <p className="eyebrow">
                        EASY AS ONE, TWO, THREE
                    </p>

                    <h2>
                        Freshness,<br />
                        <em>without fuss.</em>
                    </h2>

                </div>

                <p className="section-intro">
                    We're starting small on purpose.
                    It helps us plan better and keep waste down.
                </p>

            </div>


            <div className="steps">

                {steps.map(step => (

                    <article
                        className="step"
                        key={step.number}
                    >

                        <span className="step-number">
                            {step.number}
                        </span>

                        <div
                            className="step-icon"
                            aria-hidden="true"
                        >
                            {step.icon}
                        </div>

                        <h3>{step.title}</h3>

                        <p>{step.description}</p>

                    </article>

                ))}

            </div>

        </section>
    );
}

export default HowItWorks;