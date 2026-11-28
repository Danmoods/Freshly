function Contact() {

    let whatsappNumber =
        (import.meta.env.VITE_WHATSAPP_NUMBER || "")
            .trim()
            .replace(/[\s-]/g, "")
            .replace(/^\+/, "");


    // Convert Kenyan local numbers to international format

    if (/^0[17]\d{8}$/.test(whatsappNumber)) {

        whatsappNumber = "254" + whatsappNumber.slice(1);

    }


    // Validate the international number

    const hasWhatsApp =
        /^254[17]\d{8}$/.test(whatsappNumber);

    const message = encodeURIComponent(
        "Hello FRESHLY! I would like to make an enquiry."
    );

    return (

        <section className="contact-cta" id="contact">

            <div>

                <p className="eyebrow">
                    LET'S MAKE IT FRESH
                </p>

                <h2>
                    Have a question?<br />
                    <em>We're here to help.</em>
                </h2>

            </div>

            {hasWhatsApp ? (

                <a
                    className="button button-cream"
                    href={`https://wa.me/${whatsappNumber}?text=${message}`}
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    Chat with us on WhatsApp <span>↗</span>
                </a>

            ) : (

                <button
                    className="button button-cream"
                    disabled
                >
                    Contact details coming soon
                </button>

            )}

        </section>
    );
}

export default Contact;