import { apiRequest } from "./api";


export function submitFeedback(feedbackData, token) {

    return apiRequest("/feedback/", {

        method: "POST",

        body: feedbackData,

        token
    });
}


export function getCustomerFeedback(token) {

    return apiRequest("/feedback/", {
        token
    });
}