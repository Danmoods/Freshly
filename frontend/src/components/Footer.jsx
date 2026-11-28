const year = new Date().getFullYear();

function Footer() {

    

    return (

        <footer className="site-footer">

            <div className="footer-top">

                <a className="brand brand-light" href="#home">

                    <span className="brand-mark">f.</span>

                    <span>
                        FRESHLY
                        <small>GOOD THINGS GROW FRESH</small>
                    </span>

                </a>

                <p>
                    Good things grow fresh.<br />
                    One little order at a time.
                </p>

                <div className="footer-links">

                    <a href="#shop">Shop</a>
                    <a href="#how-it-works">How it works</a>
                    <a href="#about">Our story</a>
                    <a href="#contact">Contact ↗</a>

                </div>

            </div>

            <div className="footer-bottom">

                <span>
                    © {year} FRESHLY. A fresh start in Nairobi.
                </span>

                <span>
                    Availability and delivery are subject
                    to confirmation.
                </span>

            </div>

        </footer>
    );
}

export default Footer;