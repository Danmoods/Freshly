import { STATUS_LABELS } from "../utils/orderUtils";


function OrderStatus({ status }) {

    return (

        <span className={`order-status status-${status}`}>

            <span
                className="status-dot"
                aria-hidden="true"
            />

            {STATUS_LABELS[status] || "Unknown"}

        </span>
    );
}

export default OrderStatus;