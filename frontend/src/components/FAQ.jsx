const questions = [
    {
        question: "Do I need to order in advance?",
        answer:
            "Yes. Orders must be placed at least two calendar days before delivery. Your booking is confirmed after we review your order."
    },
    {
        question: "Where do you deliver?",
        answer:
            "Delivery availability depends on your location. We will confirm whether your area is served when reviewing your order."
    },
    {
        question: "How do I pay?",
        answer:
            "We will confirm payment instructions directly with you after reviewing your order. Automated online payments are not currently available."
    },
    {
        question: "Can the menu change?",
        answer:
            "Yes. Fruit selection depends on seasonal supply. We will confirm any unavailable items before finalising your order."
    },
    {
        question: "Can I cancel my order?",
        answer:
            "You can cancel a pending order through your account. For confirmed orders, please contact us directly."
    },
    {
        question: "Can I order juice for meetings and events?",
        answer:
            "Yes. You can submit pre-orders for meetings, celebrations and other events, subject to availability."
    }
];


function FAQ() {

    return (

        <section className="faq-section section">

            <div className="section-heading">

                <div>

                    <p className="eyebrow">
                        GOOD TO KNOW
                    </p>

                    <h2>
                        A few <em>fresh answers.</em>
                    </h2>

                </div>

                <p className="section-intro">
                    Not sure how it works? Here are a few
                    helpful details before you order.
                </p>

            </div>


            <div className="faq-list">

                {questions.map(item => (

                    <details key={item.question}>

                        <summary>

                            {item.question}

                            <span aria-hidden="true">+</span>

                        </summary>

                        <p>{item.answer}</p>

                    </details>

                ))}

            </div>

        </section>
    );
}

export default FAQ;