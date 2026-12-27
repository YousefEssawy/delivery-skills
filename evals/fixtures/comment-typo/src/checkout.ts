import { cartTotal } from "./cart";
export const amountDue = (items: { price: number; quantity: number }[], fee: number) => cartTotal(items) + fee;
