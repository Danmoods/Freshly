import Navbar from "../components/Navbar";

import Hero from "../components/Hero";

import TrustStrip from "../components/TrustStrip";

import ProductCatalogue from "../components/ProductCatalogue";

import CartDrawer from "../components/CartDrawer";

import { useCart } from "../context/useCart";

import ComboBanner from "../components/ComboBanner";
import HowItWorks from "../components/HowItWorks";
import About from "../components/About";
import FAQ from "../components/FAQ";
import Contact from "../components/Contact";
import Footer from "../components/Footer";


function Home() {

    const {
        cartCount,
        openCart,
        addToCart
    } = useCart();


    return (

        <>

            <Navbar
                cartCount={cartCount}
                onOpenCart={openCart}
            />


            <main>

                <Hero />

                <TrustStrip />

                <ProductCatalogue
                    onAddToCart={addToCart}
                />
                <ComboBanner />
                <HowItWorks />
                <About />
                <FAQ />
                <Contact />

            </main>
            <Footer />

            <CartDrawer />

        </>
    );
}

export default Home;