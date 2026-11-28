export const ACTIVE_STATUSES = [
    "pending",
    "confirmed",
    "preparing",
    "out_for_delivery"
];


export const STATUS_LABELS = {
    pending: "Pending",
    confirmed: "Confirmed",
    preparing: "Preparing",
    out_for_delivery: "Out for delivery",
    delivered: "Delivered",
    cancelled: "Cancelled",
    rejected: "Rejected"
};


export function formatCurrency(amount) {

    return new Intl.NumberFormat("en-KE", {
        style: "currency",
        currency: "KES"
    }).format(Number(amount));
}


export function formatDate(value) {

    if (!value) {
        return "Not specified";
    }

    const parsedDate = new Date(`${value}T00:00:00Z`);

    if (Number.isNaN(parsedDate.getTime())) {
        return "Invalid date";
    }

    return new Intl.DateTimeFormat("en-KE", {
        day: "numeric",
        month: "long",
        year: "numeric",
        timeZone: "UTC"
    }).format(parsedDate);
}


export function formatTime(value) {

    if (!value) {
        return "Not specified";
    }

    const [hours, minutes] = value.split(":");

    const hour = Number(hours);

    const period = hour >= 12 ? "PM" : "AM";

    const displayHour = hour % 12 || 12;

    return `${displayHour}:${minutes} ${period}`;
}