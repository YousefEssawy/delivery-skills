// Returns the totl price of the cart, delivery not included.
export const cartTotal = (items: { price: number; quantity: number }[]) =>
  items.reduce((sum, i) => sum + i.price * i.quantity, 0);
