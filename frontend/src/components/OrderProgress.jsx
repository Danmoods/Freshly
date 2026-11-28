const stages = [

    {
        id: "pending",
        label: "Received"
    },

    {
        id: "confirmed",
        label: "Confirmed"
    },

    {
        id: "preparing",
        label: "Preparing"
    },

    {
        id: "out_for_delivery",
        label: "On the way"
    },

    {
        id: "delivered",
        label: "Delivered"
    }

];


function OrderProgress({ status }) {

    if (status === "cancelled" || status === "rejected") {

        return (

            <div className="order-progress-notice">

                {status === "cancelled"
                    ? "This order has been cancelled."
                    : "This booking was not accepted."}

            </div>
        );
    }


    const currentIndex = stages.findIndex(
        stage => stage.id === status
    );


    return (

        <ol
            className="order-progress"
            aria-label="Order delivery progress"
        >

            {stages.map((stage, index) => (

                <li
                    key={stage.id}

                    className={`progress-step ${
                        index < currentIndex
                            ? "completed"
                            : index === currentIndex
                                ? "current"
                                : ""
                    }`}

                    aria-current={
                        index === currentIndex
                            ? "step"
                            : undefined
                    }
                >

                    <span className="progress-circle">

                        {index < currentIndex ||
                         status === "delivered"
                            ? "✓"
                            : index + 1}

                    </span>

                    <span className="progress-label">

                        {stage.label}

                    </span>

                </li>

            ))}

        </ol>
    );
}

export default OrderProgress;