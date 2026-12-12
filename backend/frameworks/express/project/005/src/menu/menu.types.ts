export type Dish = {
  id: string;
  name: string;
  priceNaira: number;
  available: boolean;
};

export type NewDish = { name: string; priceNaira: number };
export type DishChanges = Partial<Omit<Dish, "id">>;
